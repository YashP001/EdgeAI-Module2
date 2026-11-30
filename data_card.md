# Data card — Team 4, EdgeX

Source: the instructor's unmodified team_audio.py and speech_pool.npz, team=4. All 144 synthetic one-second clips are used: 24 per class (on, off, stop, go, _unknown, _silence). The generator adds simulated room noise, hum and regulator whine. These are streamed clips, not live microphone recordings.

Capture: uart COM6, baud setting 921600, real-time pacing, filtered 16 kHz int16, fixed scale 1, 320 samples per packet, PSRAM storage. Features are computed on the ESP32-S3: 480-sample symmetric Hann, 320-sample hop, 512-point FFT, power/nfft, 40 continuous HTK mel triangles from 20 Hz to Nyquist, 10 log10 floor 1e-10. No MFCCs in the baseline dataset.

Integrity: 7200 data packets plus END, 2304000 samples, 7199 feature frames. No reported CRC, sequence, duplicate, UART, storage-full or returned-feature losses. The original timeline is preserved in first_sample. Each class has 1176 unambiguous rows. All 143 clip-straddling rows remain in the dataset with label=-1, clip_id=-1 and valid_label=False. No returned row is deleted.

Schema: features (board float32 vectors), label (class index), label_names, clip_id, first_sample, frame_numbers, compute_us, lag_s, valid_label, and aligned laptop reference_float32/reference_quantised arrays. New captures also retain board-reported missing_packet_ranges. References are diagnostic comparisons; the actual board inputs are in features.

File: results\datasets\baseline_20261120_011855\dataset.npz. SHA256: 6dc72bc8fe0e06c1e02e0e10143683855ba0ef75f1dd101ebc54f75abc01c6a2. Its capture.json contains settings and raw counters. Deliberately lossy experiments are separate artifacts and must not be substituted for the clean baseline.

Limits: synthetic voices and one simulated room do not establish real doorbell recognition performance. Clip-straddling rows are excluded only from per-clip model statistics to avoid mixing train/test clips. Split by clip, never by adjacent overlapping frames. Training standardisation uses training clips only. The data is for this assignment's transport/feature/domain-shift experiments; field deployment requires representative real recordings.
