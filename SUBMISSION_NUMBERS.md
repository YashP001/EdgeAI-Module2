# Assignment 2 form values - previously verified baseline

These are actual 20 November measurements. After recording, use the actual values in results/video_demo_runs/TIMESTAMP/run.json if the recording's measurements differ. No new video or timestamp is claimed here.

| Field | Value |
|---|---|
| Team | 4 - EdgeX |
| Sampling rate | 16000 Hz |
| Anti-alias filter | On, before downsampling |
| Format and scale | int16, S=1 |
| Port and baud | COM/UART, 921600 baud |
| Streaming speed | 1x, real time |
| Storage | PSRAM during capture; SAVE to LittleFS flash |
| Enabled PSRAM | 8388608 bytes |
| Filesystem size | 10420224 bytes |
| Audio payload | 4608000 bytes, 2304000 samples, all 144 clips |
| Window | 480 samples = 30 ms, symmetric Hann |
| Hop | 320 samples = 20 ms |
| FFT | 512 |
| Mel bands | 40 HTK bands, 20 Hz to Nyquist; 10 log10 power, floor 1e-10 |
| MFCCs | None (0) |
| Compute per frame | Average 1628 microseconds (1.628 ms); max 1805 microseconds (1.805 ms) |
| Received protocol frames | 7201 = 7200 data packets + END |
| Feature frames | 7199 |
| Bad CRC / sequence gaps / duplicates / UART errors | 0 / 0 / 0 / 0 in clean capture |
| Valid frames per class | 1176 for each of six classes |
| Ambiguous boundary rows retained | 143, label=-1 and clip_id=-1 |
| Mean board vs original float32 laptop difference | 0.004700 dB |
| Worst board vs original float32 laptop difference | 0.125456 dB |
| Mean same-quantised-input difference | 0.00000232421 |
| Worst same-quantised-input difference | 0.000117131 (below 0.05) |
| Sent/flash CRC32 | 56ea531e (hex), 1458197278 (decimal) |
| Clean baseline classifier | 29/48 laptop and 29/48 board, 60.42% each |
| Unplug/replug timestamp in video | PENDING: record video, then read the actual timestamp |
| Drive video link | PENDING: upload and verify signed-out playback |

Sources: results/datasets/baseline_20261120_011855/capture.json; results/mission5/domain_shift.json; results/final_power_cycle.json. That power-cycle result is historical evidence, not the new video.

If the form asks for "frames received", distinguish protocol frames (7201 including END) from feature frames (7199). Use the field's exact wording rather than interchange the numbers.
