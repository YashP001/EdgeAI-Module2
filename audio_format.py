"""Assignment quantisation formula; little-endian wire data and inverse scaling."""
import numpy as np


def quantise(x, bits=16, scale=1.0):
    x = np.asarray(x)
    if bits not in (8, 16) or not np.isfinite(scale) or scale <= 0 or not np.isfinite(x).all():
        raise ValueError('Use finite samples, bits=8 or 16, and a positive finite scale')
    maximum = 2 ** (bits - 1) - 1
    return np.clip(np.rint(x / scale * maximum), -maximum - 1, maximum).astype('<i2' if bits == 16 else 'i1')


def pack(x, fmt='i16', scale=1.0):
    if fmt == 'f32':
        x = np.asarray(x, dtype='<f4')
        if not np.isfinite(x).all():
            raise ValueError('Samples must be finite')
        return x.tobytes()
    if fmt not in ('i16', 'i8'):
        raise ValueError('fmt must be f32, i16 or i8')
    return quantise(x, 16 if fmt == 'i16' else 8, scale).tobytes()


def unpack(payload, fmt='i16', scale=1.0):
    if fmt == 'f32':
        return np.frombuffer(payload, '<f4').copy()
    if fmt not in ('i16', 'i8') or not np.isfinite(scale) or scale <= 0:
        raise ValueError('Use i16/i8 and a positive finite scale')
    q = np.frombuffer(payload, '<i2' if fmt == 'i16' else 'i1').astype(np.float64)
    return q * scale / (32767 if fmt == 'i16' else 127)


def sqnr(x, reconstructed):
    x = np.asarray(x, dtype=np.float64)
    noise = np.mean((x - reconstructed) ** 2)
    return float(10 * np.log10(np.mean(x ** 2) / noise)) if noise else float('inf')
