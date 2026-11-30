# Predictions before Mission 4/5 board capture

Team 4; assistant forecasts, not fabricated student guesses. Capture settings: 16 kHz, 30 ms window (480), 20 ms hop/packet (320), nfft 512, 40 log-mel values.

- All 144 seconds: 2304000 samples, 4608000 int16 bytes, 7200 data packets plus END, 7199 complete feature windows.
- Skipping packets 10, 11 and 200 removes 960 samples and should produce exactly three sequence gaps. Suppressing windows that overlap missing samples should remove feature indices 9, 10, 11, 199 and 200, leaving 7194 windows. Later indices must stay on the original sample timeline.
- Without loss, 49 windows stay wholly inside each one-second clip: 7056 label-valid rows, 1176 per class. The other 143 rows straddle clip boundaries; keep them with label=-1 and clip_id=-1, not silently discarded. Exclude those rows only when calculating per-clip classifier vectors to avoid mixing train/test clips.
- Same-quantised board/NumPy disagreement should remain below 0.05; original-float versus int16 differences may be larger in quiet bands. Int8 should increase the noise floor and change low-energy bands most. Smaller int8 scale should reduce quiet-signal error but may clip speech. Unfiltered 8 kHz should show an alias near 1363 Hz relative to filtered laptop features.
- Recognition impact is uncertain; no target accuracy is promised. Train/test split: fixed seeded permutation within each class, 16 training clips and 8 test clips per class (96/48 overall). Standardisation and centroid fitting use laptop training clips only. Evaluate the same held-out IDs on laptop and board, using per-band mean and population standard deviation from valid in-clip windows. At 8 kHz train on filtered 8 kHz laptop features, then test the unfiltered board features against that model.

AI assistance supplies the loss-safe indexing patch, capture/audit code, NumPy comparisons and classifier implementation. Real measured counts, errors, timing and accuracy must come from board artifacts. No roles or student reflections are invented.
