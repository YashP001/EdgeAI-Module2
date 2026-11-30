# Team 4 demonstration and oral-check guide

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
