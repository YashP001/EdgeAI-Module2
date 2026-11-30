"""NumPy implementation of the instructor's exact feature recipe.

The reference uses float64 arithmetic after decoding the selected wire samples.
Only complete windows are emitted; there is no centring or end padding.
"""
import numpy as np


def features(x, fs=16000, win=480, hop=320, nfft=512, mels=40, mfcc=0):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 1 or fs <= 40 or win < 2 or hop < 1 or win > nfft or nfft & (nfft-1) or not 1 <= mels <= 128 or not 0 <= mfcc <= mels:
        raise ValueError('Invalid feature settings')
    if len(x) < win:
        return np.empty((0, mfcc or mels))
    frames = np.lib.stride_tricks.sliding_window_view(x, win)[::hop]
    transformed = np.fft.rfft(frames * np.hanning(win), n=nfft, axis=1)
    power = np.abs(transformed)**2 / nfft
    mel_edges = np.linspace(2595*np.log10(1+20/700), 2595*np.log10(1+(fs/2)/700), mels+2)
    hz = 700*(10**(mel_edges/2595)-1)
    frequency = np.fft.rfftfreq(nfft, 1/fs)
    rising = (frequency[None, :] - hz[:-2, None]) / (hz[1:-1]-hz[:-2])[:, None]
    falling = (hz[2:, None]-frequency[None, :]) / (hz[2:]-hz[1:-1])[:, None]
    weights = np.maximum(0, np.minimum(rising, falling))
    logged = 10*np.log10(np.maximum(power @ weights.T, 1e-10))
    if not mfcc:
        return logged
    q = np.arange(mfcc)
    dct = np.cos(np.pi*q[:, None]*(2*np.arange(mels)[None, :]+1)/(2*mels))
    dct *= np.where(q==0, np.sqrt(1/mels), np.sqrt(2/mels))[:, None]
    return logged @ dct.T


if __name__ == '__main__':
    from pathlib import Path
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from team_audio import CLASSES, get_clip
    out = Path(__file__).resolve().parent/'results/mission3'
    out.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 3, figsize=(13, 7), constrained_layout=True)
    for c, ax in enumerate(axes.flat):
        values = features(get_clip(4, c*24, 16000, antialias=True))
        shown=ax.imshow(values.T, origin='lower', aspect='auto', extent=[0, .02*(len(values)-1)+.03, 0, 40], vmin=-100, vmax=0, cmap='magma')
        ax.set(title=f'{CLASSES[c]} (clip {c*24})', xlabel='Time (s)', ylabel='Mel band')
    fig.colorbar(shown, ax=axes, label='Log-mel power (dB)')
    fig.savefig(out/'six_class_logmel.png', dpi=160)
    print('Saved six_class_logmel.png; 49 complete frames per one-second clip.')
