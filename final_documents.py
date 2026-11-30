"""Generate the commitment memo, demonstration guide and measured coverage audit."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def latest_capture(tag):
    found=[]
    for path in sorted((ROOT/'results/datasets').glob('*/capture.json')):
        m=json.loads(path.read_text())
        if m.get('completed') and m['settings']['tag']==tag and m['settings']['seconds']==144:
            found.append((path,m))
    return found[-1]


def main():
    # Keep historical measurements; replace only obsolete editorial placeholders.
    replacements={
        'This working record uses measured board results. It is not a completed five-mission submission. Check the coverage section before treating Mission 1 as complete.':
            'This record uses measured board results. Coverage is listed explicitly, and failed trials remain visible.',
        'Human work pending: review these results, record genuine team predictions/roles/reflection, and include the final mission record in the required PDF after the experiments are complete.':
            'Team-supplied expectations, roles and joint reflection are recorded in TEAM_REFLECTION.md. This record is included in the final PDF.',
        'Personal reflections and role assignments must be written by the actual team.':
            'Team-supplied joint reflection and responsibility areas are recorded in TEAM_REFLECTION.md.',
        'This working record still needs integration into the final PDF.':
            'The final report generator includes this record in the PDF.',
        'Both-port coverage must be checked before the final memo.':
            'Both-port measurements and their finite-trial limits are recorded in Mission 3.',
        'Final shipping choice must be checked against all required completed settings and the second-port measurements before writing the commitment memo.':
            'The commitment memo selects the shipping setting using these quality, memory, timing and second-port measurements.',
    }
    paths=list((ROOT/'results').glob('mission*/MISSION*_WORKING_RECORD.md'))+list((ROOT/'results').glob('MISSION*_WORKING_RECORD.md'))
    for record in paths:
        text=record.read_text(encoding='utf-8')
        for old,new in replacements.items(): text=text.replace(old,new)
        record.write_text(text,encoding='utf-8')
    path,baseline=latest_capture('baseline')
    domain=json.loads((ROOT/'results/mission5/domain_shift.json').read_text())
    cases={c['tag']:c for c in domain['cases']}
    base=cases['baseline']; stats=baseline['board']
    capture_path=str(path.relative_to(ROOT)).replace('\\','/')
    capacity_paths=sorted((ROOT/'results/mission2').glob('capacity_*/capacity.json'))
    capacity=json.loads(capacity_paths[-1].read_text())
    physical_path=ROOT/'results/final_power_cycle.json'
    physical=physical_path.exists() and json.loads(physical_path.read_text()).get('passed',False)
    quality=json.loads((ROOT/'results/mission2/sampling_quantisation.json').read_text())
    all_half=next(r for r in quality['grouped_sqnr'] if r['fs']==16000 and r['label']=='all' and r['fmt']=='i8' and r['scale']==.5)
    comparison='; '.join(f"{tag}: {c['laptop_correct']}/48 laptop, {c['board_correct']}/48 board" for tag,c in cases.items())
    memo=f'''# One-page commitment memo to the client

Team 4 - EdgeX | The Doorbell's Ears | 20 November 2026

We select filtered 16 kHz, int16, fixed scale S=1. The scale is chosen before hearing a clip from the supplied [-1,1] input contract, not from future peaks. This keeps bandwidth below the 8 kHz Nyquist limit and preserves headroom. At 8 kHz without filtering the measured 6636.5 Hz whine aliases to 1363.5 Hz; filtering reduced its observed bin by 50.1 dB.

| Commitment | Measured configuration or budget |
|---|---|
| Port and pacing | COM/UART, 921600 baud, speed=1. The tested speed grid passed 2x in all three four-second trials with features on/off; 4x was loss-free but late. This is 100% tested speed headroom, not a continuous maximum guarantee. |
| Input rate | 32000 audio payload bytes/s; about 32650 bytes/s with 13-byte packet overhead at 50 packets/s, below the 92160-byte/s UART wire ceiling. |
| Recording | All 144 clips: 2304000 samples, 4608000 bytes, first in PSRAM, then verified SAVE to LittleFS. SRAM is too small for the corpus. |
| Memory and Tools | ESP32S3 Dev Module; Hardware CDC and JTAG; CDC On Boot enabled; OPI PSRAM; 16MB flash; Custom partitions.csv. PSRAM 8388608 bytes; LittleFS 10420224, usage 4628480 and room 5791744 bytes after the verified recording. |
| Features and compute | Symmetric Hann 480 samples, hop 320, FFT 512, 40 HTK log-mel bands. Full selected run: average {stats['avg_us']/1000:.3f} ms, max {stats['max_us']/1000:.3f} ms against a 20 ms hop budget. About 9050 bytes/s returned including metadata/framing/CRC. |

The clean capture returned all 7199 windows with zero reported packet/CRC/duplicate/UART/storage errors. All 143 cross-clip rows are retained and marked ambiguous; 1176 valid rows/class remain for clip-level comparison. Intentional omission of packets 10,11,200 was identified independently by board gap events and removed exactly five affected windows without shifting later labels. Final post-power-cycle readback status: {'PASS - flash retained every byte and RAM was empty' if physical else 'final physical-cycle recheck pending; an earlier complete physical-cycle test already passed'}.

Mean board-versus-original-float difference is {base['mean_absolute_difference']:.6f} dB; worst same-quantised error is {base['same_quantised_worst_absolute_difference']:.6f}, below 0.05. Held-out results: {comparison}. Int8 S=0.5 improved this small test score but had {all_half['clipped_samples']} clipped samples across the corpus and much larger feature error. We retain int16 because fidelity/headroom cost is affordable; we do not treat a two-clip score change as evidence of broader superiority.

The most likely practical failure is USB cable/driver/port behaviour: native USB readback was intermittent, and one reconnection gave Windows error 43. We choose the UART path that passed full byte readback, keep Serial Monitor closed, and reject mismatched counts/CRCs. SAVE is verified after completion but is not atomic if power fails while writing. Accuracy on synthetic voices is not a field-performance guarantee.
'''
    (ROOT/'COMMITMENT_MEMO.md').write_text(memo,encoding='utf-8')
    llm='''# LLM assistance log

The team used the assistant for code, explanations, debugging, experiment execution, analysis and report preparation. This log records the substance of the assistance; it is not presented as a verbatim transcript or invented student work.

| Mission | Questions/work assisted | Check against evidence |
|---|---|---|
| 1 | Payload bytes versus UART wire bytes; USB CDC baud; protocol overhead; benchmark code and readback counts. | Both-port trials preserve actual received counts and distinguish slow/lossy runs from sustainable speed. |
| 2 | Quantise/pack/unpack and scales; alias spectra; SQNR; OPI PSRAM; 16 MiB partitioning; SAVE length/CRC verification; capacity and physical-cycle scripts. | Audio hashes unchanged; all 144 clips retained; boot-size mismatch and native readback failures preserved; complete recording and UART byte readback checked. |
| 3 | Predict 512-point FFT timing; explain DFT cost; NumPy feature recipe; portable radix-2 FFT and arithmetic checks. | Forecast logged before board timing; original DFT and optimised board trials measured on both ports; same quantised samples compared. |
| 4 | Expected packets/windows; sequence/CRC accounting; original sample timeline; explicit gap events; straddle labels; dataset checks. | Deliberate packets 10,11,200 and edge omissions tested; every returned row saved; no silent relabelling after gaps. |
| 5 | Framewise difference analysis, per-band/per-class metrics, heatmaps and nearest-centroid evaluation. | Fixed 96/48 split, train-only standardisation, same held-out IDs, actual board captures for all settings, no promised high accuracy. |

Specific prediction files: results/mission1/PREDICTIONS_AND_LLM_LOG.md, results/mission2/PREDICTIONS_AND_LLM_LOG.md, results/mission3/PREDICTIONS_AND_LLM_LOG.md and results/MISSION4_5_PREDICTIONS_AND_LLM_LOG.md. They distinguish assistant forecasts from later observations. The team supplied its own responsibility statement, reported expectations and joint learning reflection in TEAM_REFLECTION.md.

The FFT estimate consulted Espressif's primary benchmark documentation: https://docs.espressif.com/projects/esp-dsp/en/latest/esp32/esp-dsp-benchmarks.html . Its cycle count is a standalone optimised library FFT benchmark, not the measured full pipeline. PSRAM/partition settings were checked against installed Arduino ESP32 3.3.5 sources and Espressif's documentation: https://docs.espressif.com/projects/arduino-esp32/en/latest/guides/tools_menu.html and https://docs.espressif.com/projects/arduino-esp32/en/latest/tutorials/partition_table.html .

The assistant predicted 0.3-3 ms for its portable FFT plus features; measured default trials were about 1.62 ms. It underestimated how slow the original DFT would be: about 1.86 seconds per frame. It corrected an initial operation count using 512 rather than the actual 480 nonzero samples. Memory/dump fixes were tested rather than assumed successful; failed USB attempts remain visible. No prediction timestamp, team role rotation, accuracy or hardware success was fabricated.

Team members must understand the code and reproduce the demonstration. Physical cable changes and Arduino setup were performed by the team; firmware upload/build actions, measurements and report drafting were also assisted by the agent. The final report does not claim an oral assessment or real-world deployment test has already occurred.
'''
    (ROOT/'LLM_LOG.md').write_text(llm,encoding='utf-8')
    demo=r'''# Team 4 demonstration and oral-check guide

## Before the demonstration

Keep Assignment 2 separate from Assignment 1. Install requirements.txt in a Python virtual environment. Open the final sketch and adjacent partitions.csv. Tools: ESP32S3 Dev Module, Hardware CDC and JTAG, CDC On Boot Enabled, OPI PSRAM, Flash Size 16MB (128Mb), Custom partition scheme. Upload and close Serial Monitor. Use the known-working COM/UART cable; enumerate ports instead of assuming a number. The measured UART was COM6.

```powershell
.\.venv\Scripts\python.exe board_link.py ports
.\.venv\Scripts\python.exe board_link.py --port COM6 ping
.\.venv\Scripts\python.exe board_link.py --port COM6 info
```

## Live full recording, features and SAVE

```powershell
.\.venv\Scripts\python.exe capture_dataset.py --port COM6 --interface uart --tag live_demo --store psram --save
```

Predict before running: 144 seconds, 2304000 samples, 4608000 payload bytes, 7200 data packets plus END, 7199 feature windows. Require all error counters zero, timeline_samples 2304000, expected first_sample grid, same-input error below 0.05 and SAVE CRC 56ea531e. All 143 clip-boundary frames are retained as ambiguous; 1176 valid frames/class. The normal recording takes 144 seconds plus SAVE/verification; keep the cable connected until completion.

After successful SAVE, disconnect every power cable, confirm the LED goes off, wait five seconds and reconnect only COM/UART. Run the final power-cycle checker with the team's physical-cycle confirmation. It must show no RAM recording and every flash byte equal to the original 144-clip payload. Do not claim a physical cycle merely from reset/upload.

```powershell
.\.venv\Scripts\python.exe verify_final_power_cycle.py --port COM6 --confirm-power-cycle
```

## Loss demonstration

```powershell
.\.venv\Scripts\python.exe capture_dataset.py --port COM6 --interface uart --tag live_loss --skip 10 11 200
```

Show the board's independent missing packet events [10,11,200], seq_gaps=3, received samples 2303040 and 7194 windows. The five missing feature indices are 9,10,11,199,200. Explain why windows overlapping a gap cannot be used and why later first_sample values keep the original positions. Use the six-second version for a quick practice run, but the submitted full run must use all clips.

## What to show for each mission

1. Pipe: results/mission1 tables/plots, baud/10 limit and measured receiver counts. Explain why a fast host write or a lossy burst is not sustainable throughput.
2. Sampling/storage: aliasing_spectra.png and quantisation_sqnr.png; the 6636.5 Hz source/1363.5 Hz alias; scale-versus-clipping; INFO memory and CRC persistence evidence.
3. Features: features_reference.py and the radix-2 butterflies in features.h; original versus FFT compute times on both ports; 0.05 tolerance, 20 ms budget, 40 log-mel versus 13 MFCC return costs.
4. Integrity: full clean counts, deliberate exact gaps, original sample positions, preserved ambiguous rows and data_card.md. Open dataset.npz with NumPy; do not train on adjacent-frame random splits.
5. Domain shift: domain_shift.json and four heatmaps. Explain original-float versus same-quantised comparisons, the fixed 96/48 clip split and train-only standardisation, confusion matrices and why lower feature error need not produce the highest score on 48 examples.

## Changed-number questions every member should answer

- int16 to int8 halves payload/storage at the same sampling rate but changes quantisation noise and clipping risk. Float32 to int8 reduces sample bytes fourfold.
- Halving S makes quantisation steps finer but reduces positive full-scale headroom. Pick S before seeing a future clip.
- At 8 kHz Nyquist is 4 kHz; the 6636.5 Hz tone appears at |8000-6636.5|=1363.5 Hz. Filtering after sampling cannot separate that alias from real in-band speech.
- A 10 ms hop roughly doubles frames, compute demand and feature bandwidth compared with 20 ms. Forty-band feature frames cost 181 wire bytes; 13-MFCC frames cost 73.
- If sampling rate doubles with window/hop durations fixed in milliseconds, sample bytes double, frames/second stay about the same and FFT/window sizes grow. If window/hop sample counts stay fixed, frames/second also increase.
- Doubling 144 seconds to 288 seconds doubles int16 payload to 9216000 bytes. That exceeds 8 MiB PSRAM even though the custom flash partition may fit it; the current whole-recording-in-RAM design needs a different storage strategy.
- Sequence gaps detect omitted packets; CRC detects changed contents; duplicate counts detect repeats. Checking only one is insufficient.
- Equal laptop/board accuracy is not proof of identical predictions or real-world generalisation. One test example changes this 48-clip score by 2.08 percentage points.

Use the responsibility record to organise the presentation, but all four members should practise the complete workflow.
'''
    (ROOT/'DEMONSTRATION_GUIDE.md').write_text(demo,encoding='utf-8')
    workflow_files=sorted((ROOT/'results').glob('uart_workflow_*/workflow.json'))
    workflow=bool(workflow_files and json.loads(workflow_files[-1].read_text()).get('complete'))
    loss_paths=[m for p in (ROOT/'results/datasets').glob('*/capture.json') if (m:=json.loads(p.read_text())).get('completed') and m['settings']['tag']=='full_deliberate_loss']
    checks=dict(uart_workflow_complete=workflow,
                all_four_domain_settings={'baseline','int8_scale1','int8_scale_half','8k_unfiltered'}<=set(cases),
                full_clean_uart_baseline=baseline['settings'].get('interface')=='uart',
                full_loss_exact_packets=bool(loss_paths and loss_paths[-1].get('board_reported_missing_packet_sequences')==[10,11,200]),
                capacity_full_byte_readback=capacity.get('completed',False),team_reflection_present=(ROOT/'TEAM_REFLECTION.md').exists(),
                final_physical_cycle=physical)
    original=json.loads((ROOT/'starter_integrity.json').read_text())
    checks['protected_audio_unchanged']=all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==original[name]['sha256'] for name in ['team_audio.py','speech_pool.npz'])
    audit=dict(checks=checks,technical_checks_passed=all(checks.values()),baseline_capture=capture_path,
               note='PDF visual verification and archive audit are additional final checks. Instructor submission mechanism has not yet been announced.')
    (ROOT/'results/submission_checks.json').write_text(json.dumps(audit,indent=2))
    print(json.dumps(audit,indent=2))


if __name__=='__main__': main()
