"""Reproducible Team 4 sampling and quantisation measurements; never edits audio."""
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from audio_format import pack, unpack, sqnr
from mission1 import pack_audio
from team_audio import clip_list, get_clip

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results/mission2'


def spectrum(x, fs):
    # Coherent-gain-normalised, one-sided amplitude spectrum (dBFS).
    window = np.hanning(len(x))
    amplitude = 2 * np.abs(np.fft.rfft(x * window)) / window.sum()
    amplitude[0] /= 2
    amplitude[-1] /= 2
    return np.fft.rfftfreq(len(x), 1 / fs), 20 * np.log10(np.maximum(amplitude, 1e-12))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    integrity = json.loads((ROOT / 'starter_integrity.json').read_text())
    for name in ('team_audio.py', 'speech_pool.npz'):
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == integrity[name]['sha256']
    rows = []
    for fs in (8000, 16000):
        for clip_id, label in clip_list(4):
            x = get_clip(4, clip_id, fs, antialias=True)
            for fmt, scale in [('i16', 1.0), ('i8', 1.0), ('i8', .5), ('i8', .25)]:
                data = pack(x, fmt, scale)
                # Independent previous packer must agree on every byte.
                assert data == pack_audio(x, fmt, scale)
                recovered = unpack(data, fmt, scale)
                maximum = 32767 if fmt == 'i16' else 127
                unbounded = np.rint(x.astype(np.float64) / scale * maximum)
                clipped = (unbounded < -maximum - 1) | (unbounded > maximum)
                rows.append(dict(fs=fs, clip_id=clip_id, label=label, fmt=fmt, scale=scale,
                                 sqnr_db=sqnr(x, recovered), clipped_samples=int(clipped.sum()),
                                 sample_count=len(x), peak=float(np.max(np.abs(x))), bytes=len(data)))
    with (OUT / 'quantisation.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)

    specs = {}
    for name, fs, aa in [('48k reference', 48000, False), ('8k unfiltered', 8000, False), ('8k filtered', 8000, True)]:
        specs[name] = spectrum(get_clip(4, 120, fs, antialias=aa), fs)
    f48, d48 = specs['48k reference']
    candidates = np.where((f48 >= 5000) & (f48 <= 8000))[0]
    peak = candidates[np.argmax(d48[candidates])]
    delta = .5 * (d48[peak-1] - d48[peak+1]) / (d48[peak-1] - 2*d48[peak] + d48[peak+1])
    true_hz = float(f48[peak] + delta * (f48[1] - f48[0]))
    alias = abs(true_hz - round(true_hz/8000)*8000)
    f8, d8 = specs['8k unfiltered']; _, filtered = specs['8k filtered']
    near = np.where(abs(f8 - alias) < 3)[0]
    alias_bin = near[np.argmax(d8[near])]
    alias_result = dict(silence_clip_id=120, source_peak_hz=true_hz,
                        expected_alias_hz=alias, measured_alias_bin_hz=float(f8[alias_bin]),
                        unfiltered_peak_dbfs=float(d8[alias_bin]), filtered_same_bin_dbfs=float(filtered[alias_bin]),
                        attenuation_db=float(d8[alias_bin]-filtered[alias_bin]),
                        estimator='1 Hz FFT bins; quadratic interpolation of log magnitude at 48 kHz')
    fig, axes = plt.subplots(3, 1, figsize=(11, 9), constrained_layout=True)
    for ax, (name, (freq, db)) in zip(axes, specs.items()):
        ax.plot(freq, db, lw=.7); ax.set(title=name, xlabel='Frequency (Hz)', ylabel='Amplitude (dBFS)', ylim=(-110, 0))
        ax.grid(alpha=.25)
        target = true_hz if name.startswith('48') else alias
        ax.axvline(target, color='tab:red', ls='--', label=f'{target:.1f} Hz'); ax.legend()
    fig.suptitle('Team 4 silence clip 120: source whine and alias')
    fig.savefig(OUT / 'aliasing_spectra.png', dpi=160); plt.close(fig)

    groups = []
    for fs in (8000, 16000):
        for label in ('on', '_silence', 'all'):
            for fmt, scale in [('i16', 1.), ('i8', 1.), ('i8', .5), ('i8', .25)]:
                part = [r for r in rows if r['fs']==fs and (label=='all' or r['label']==label) and r['fmt']==fmt and r['scale']==scale]
                values = [r['sqnr_db'] for r in part]
                groups.append(dict(fs=fs, label=label, fmt=fmt, scale=scale, clips=len(part),
                                   mean_sqnr_db=float(np.mean(values)), min_sqnr_db=float(min(values)),
                                   max_sqnr_db=float(max(values)), clipped_samples=sum(r['clipped_samples'] for r in part)))
    fig, ax = plt.subplots(figsize=(10, 5), constrained_layout=True)
    selected = [r for r in rows if r['fs']==16000 and r['clip_id'] in (0, 120)]
    for label, offset, color in [('on', -.2, 'tab:blue'), ('_silence', .2, 'tab:orange')]:
        part = [r for r in selected if r['label']==label]
        ax.bar(np.arange(4)+offset, [r['sqnr_db'] for r in part], width=.4, label=f'{label} clip {part[0]["clip_id"]}', color=color)
    ax.set(xticks=np.arange(4), xticklabels=['int16 S=1', 'int8 S=1', 'int8 S=0.5', 'int8 S=0.25'],
           ylabel='SQNR (dB)', title='Team 4 quantisation at 16 kHz (filtered)')
    ax.legend(); ax.grid(axis='y', alpha=.25)
    fig.savefig(OUT / 'quantisation_sqnr.png', dpi=160); plt.close(fig)
    result = dict(team=4, clips=144, rows=len(rows), protected_audio_unchanged=True,
                  packer_byte_agreement=True, aliasing=alias_result, grouped_sqnr=groups,
                  representative_clips=[r for r in rows if r['fs']==16000 and r['clip_id'] in (0,120)],
                  mission2_choice=dict(fs=16000, fmt='i16', scale=1., antialias=True,
                                       reason='Retains speech bandwidth, avoids aliasing, gives fine quantisation without clipping; full 144 seconds fits measured PSRAM and flash. Mission 5 still evaluates model impact.'))
    (OUT / 'sampling_quantisation.json').write_text(json.dumps(result, indent=2))
    print(json.dumps({'aliasing':alias_result, 'examples':result['representative_clips'], 'rows':len(rows)}, indent=2))


if __name__ == '__main__':
    main()
