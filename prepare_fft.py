"""Prepare a portable radix-2 candidate without changing the board header yet."""
from pathlib import Path

ROOT=Path(__file__).resolve().parent
text=(ROOT/'reference/features_original.h').read_text()
text=text.replace('// features.h -- the board\'s feature pipeline (Module 2 starter)',
                  '// features.h -- Team 4 portable radix-2 feature pipeline')
start=text.index('// It is CORRECT but written the slow')
end=text.index('#pragma once',start)
text=text[:start]+'''// Team 4 replaces only the transform algorithm with a radix-2 FFT.
// Precomputed sine/cosine twiddles remove trigonometry from the frame loop.
// Window, normalisation, mel triangles, log floor and DCT recipe are unchanged.
'''+text[end:]
text=text.replace('melv = alloc(c.mels);','melv = alloc(c.mels);\n    twre = alloc(c.nfft / 2); twim = alloc(c.nfft / 2);')
text=text.replace('if (!window || !re || !im || !pw || !melw || !melv ||',
                  'if (!window || !re || !im || !pw || !melw || !melv || !twre || !twim ||')
text=text.replace('    // HTK mel filterbank', '''    for (int k = 0; k < c.nfft / 2; ++k) {
      double angle = -2.0 * M_PI * k / c.nfft;
      twre[k] = (float)cos(angle); twim[k] = (float)sin(angle);
    }
    // HTK mel filterbank''')
text=text.replace('    dft();','    fft();')
text=text.replace('&melw, &melv, &dct}', '&melw, &melv, &dct, &twre, &twim}')
text=text.replace('*melv = nullptr, *dct = nullptr;', '*melv = nullptr, *dct = nullptr, *twre = nullptr, *twim = nullptr;')
start=text.index('  // The discrete Fourier transform, straight from the formula:')
text=text[:start]+'''  // Iterative decimation-in-time FFT: bit reversal, then butterfly stages.
  void fft() {
    const int count = c.nfft;
    for (int i = 1, j = 0; i < count; ++i) {
      int bit = count >> 1;
      for (; j & bit; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) {
        float value = re[i]; re[i] = re[j]; re[j] = value;
        value = im[i]; im[i] = im[j]; im[j] = value;
      }
    }
    for (int length = 2; length <= count; length <<= 1) {
      int half = length >> 1, step = count / length;
      for (int base = 0; base < count; base += length) {
        for (int j = 0; j < half; ++j) {
          int a = base + j, b = a + half, tw = j * step;
          float tr = twre[tw] * re[b] - twim[tw] * im[b];
          float ti = twre[tw] * im[b] + twim[tw] * re[b];
          float ar = re[a], ai = im[a];
          re[a] = ar + tr; im[a] = ai + ti;
          re[b] = ar - tr; im[b] = ai - ti;
        }
      }
    }
  }
};
'''
(ROOT/'reference/features_fft_candidate.h').write_text(text)
print('Prepared candidate; active board header remains unchanged.')
