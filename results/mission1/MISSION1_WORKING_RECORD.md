# Mission 1 working record - Team 4, EdgeX

This record uses measured board results. Coverage is listed explicitly, and failed trials remain visible.

## 1. Aim

Measure application-level receive throughput on native USB and the COM/UART bridge, the effect of number format and packet size, and whether each requested audio setting can keep up with real time.

## 2. Background

Audio payload rate is sample rate times bytes per sample. UART 8N1 uses 10 wire bits per byte. At 115200/921600/2000000 baud, ideal one-direction wire ceilings are 11520/92160/200000 B/s before protocol overhead. Every data packet and END adds 13 bytes. Native USB is a separate CDC-ACM interface; the UART baud is not its USB bus speed. The starter parses packets, checks CRCs and processes samples, so these are application throughput tests rather than a raw USB hardware benchmark.

## 3. Prediction

Predictions and the consulted Espressif source were recorded before streaming in [PREDICTIONS_AND_LLM_LOG.md](PREDICTIONS_AND_LLM_LOG.md). They are LLM forecasts and calculated bounds; student predictions and role assignments must be recorded by the team, not invented afterwards.

## 4. Method

Used only Team 4 audio, filtered before downsampling, with scale 1.0. Used the original board sketch and board_link.py, feat=False and store="none". Host benchmark: ../../mission1.py. Throughput uses speed=0, real-time checks use speed=1, and packet-size checks fix the selected baud at 2000000 with int16 samples. Each completed run saves its environment, raw JSONL and measurements CSV. The table records the actual number of trials.

The preferred rate here is received payload bytes divided by total transaction time. The board also reports its receive interval in integer milliseconds. Host send_seconds is retained separately because serial write can finish before the receiver has accepted all the data. Total transaction time includes STREAM setup and the board-summary wait.

Zero loss requires the expected sample count, expected data packets plus END in frames_ok, end completion, and zero CRC/sequence/duplicate/length/UART errors. A real-time test passes only if zero loss holds and total time is at most audio_duration*1.05+0.15 seconds. Short trials are not a guarantee that the full 144-second dataset will be loss-free.

## 5. Observations

| Phase | Interface | Baud setting | Audio | Packet samples | Trials | Zero loss | Real-time passes | Median total seconds | Median received payload B/s |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| packets | UART | 2000000 | 16000 Hz i16 | 8 | 3 | 3/3 | n/a | 0.929 | 103385 |
| packets | UART | 2000000 | 16000 Hz i16 | 64 | 3 | 3/3 | n/a | 0.628 | 152845 |
| packets | UART | 2000000 | 16000 Hz i16 | 320 | 3 | 3/3 | n/a | 0.551 | 174225 |
| packets | UART | 2000000 | 16000 Hz i16 | 1024 | 3 | 3/3 | n/a | 0.536 | 179229 |
| packets | USB | 2000000 | 16000 Hz i16 | 8 | 3 | 0/3 | n/a | 3.673 | 10828 |
| packets | USB | 2000000 | 16000 Hz i16 | 64 | 3 | 0/3 | n/a | 3.439 | 17874 |
| packets | USB | 2000000 | 16000 Hz i16 | 320 | 3 | 0/3 | n/a | 3.352 | 12240 |
| packets | USB | 2000000 | 16000 Hz i16 | 1024 | 3 | 0/3 | n/a | 0.338 | 112117 |
| realtime | UART | 115200 | 8000 Hz i16 | 320 | 3 | 3/3 | 0 | 4.351 | 11032 |
| realtime | UART | 115200 | 8000 Hz i8 | 320 | 3 | 3/3 | 3 | 3.104 | 7732 |
| realtime | UART | 115200 | 16000 Hz f32 | 320 | 3 | 3/3 | 0 | 16.868 | 11382 |
| realtime | UART | 115200 | 16000 Hz i16 | 320 | 3 | 3/3 | 0 | 8.567 | 11206 |
| realtime | UART | 115200 | 16000 Hz i8 | 320 | 3 | 3/3 | 0 | 4.414 | 10875 |
| realtime | UART | 921600 | 8000 Hz i16 | 320 | 3 | 3/3 | 3 | 3.055 | 15711 |
| realtime | UART | 921600 | 8000 Hz i8 | 320 | 3 | 3/3 | 3 | 3.052 | 7864 |
| realtime | UART | 921600 | 16000 Hz f32 | 320 | 3 | 3/3 | 3 | 3.063 | 62677 |
| realtime | UART | 921600 | 16000 Hz i16 | 320 | 3 | 3/3 | 3 | 3.054 | 31429 |
| realtime | UART | 921600 | 16000 Hz i8 | 320 | 3 | 3/3 | 3 | 3.051 | 15732 |
| realtime | UART | 2000000 | 8000 Hz i16 | 320 | 3 | 3/3 | 3 | 3.050 | 15736 |
| realtime | UART | 2000000 | 8000 Hz i8 | 320 | 3 | 3/3 | 3 | 3.047 | 7877 |
| realtime | UART | 2000000 | 16000 Hz f32 | 320 | 3 | 3/3 | 3 | 3.051 | 62921 |
| realtime | UART | 2000000 | 16000 Hz i16 | 320 | 3 | 3/3 | 3 | 3.049 | 31490 |
| realtime | UART | 2000000 | 16000 Hz i8 | 320 | 3 | 3/3 | 3 | 3.047 | 15754 |
| realtime | USB | 921600 | 8000 Hz i16 | 320 | 1 | 1/1 | 1 | 3.045 | 15763 |
| realtime | USB | 921600 | 8000 Hz i8 | 320 | 1 | 1/1 | 1 | 3.045 | 7883 |
| realtime | USB | 921600 | 16000 Hz f32 | 320 | 1 | 1/1 | 1 | 3.049 | 62964 |
| realtime | USB | 921600 | 16000 Hz i16 | 320 | 1 | 1/1 | 1 | 3.046 | 31520 |
| realtime | USB | 921600 | 16000 Hz i8 | 320 | 1 | 1/1 | 1 | 3.043 | 15772 |
| throughput | UART | 115200 | 16000 Hz f32 | 320 | 3 | 3/3 | n/a | 16.849 | 11395 |
| throughput | UART | 115200 | 16000 Hz i16 | 320 | 3 | 3/3 | n/a | 8.548 | 11231 |
| throughput | UART | 115200 | 16000 Hz i8 | 320 | 3 | 3/3 | n/a | 4.400 | 10908 |
| throughput | UART | 921600 | 16000 Hz f32 | 320 | 3 | 3/3 | n/a | 2.147 | 89445 |
| throughput | UART | 921600 | 16000 Hz i16 | 320 | 3 | 3/3 | n/a | 1.110 | 86506 |
| throughput | UART | 921600 | 16000 Hz i8 | 320 | 3 | 3/3 | n/a | 0.588 | 81575 |
| throughput | UART | 2000000 | 16000 Hz f32 | 320 | 3 | 3/3 | n/a | 1.032 | 186123 |
| throughput | UART | 2000000 | 16000 Hz i16 | 320 | 3 | 3/3 | n/a | 0.557 | 172468 |
| throughput | UART | 2000000 | 16000 Hz i8 | 320 | 3 | 3/3 | n/a | 0.305 | 157204 |
| throughput | USB | 115200 | 16000 Hz f32 | 320 | 3 | 0/3 | n/a | 0.493 | 72643 |
| throughput | USB | 115200 | 16000 Hz i16 | 320 | 3 | 0/3 | n/a | 3.355 | 13164 |
| throughput | USB | 115200 | 16000 Hz i8 | 320 | 3 | 1/3 | n/a | 0.268 | 166910 |
| throughput | USB | 921600 | 16000 Hz f32 | 320 | 3 | 0/3 | n/a | 3.495 | 10622 |
| throughput | USB | 921600 | 16000 Hz i16 | 320 | 3 | 0/3 | n/a | 3.344 | 12440 |
| throughput | USB | 921600 | 16000 Hz i8 | 320 | 3 | 0/3 | n/a | 3.255 | 13545 |
| throughput | USB | 2000000 | 16000 Hz f32 | 320 | 3 | 0/3 | n/a | 0.510 | 73093 |
| throughput | USB | 2000000 | 16000 Hz i16 | 320 | 3 | 0/3 | n/a | 3.366 | 13118 |
| throughput | USB | 2000000 | 16000 Hz i8 | 320 | 3 | 1/3 | n/a | 3.248 | 12980 |

### Real-time table

Pass means every recorded trial met the zero-loss and timing criterion above. USB has one short trial per audio setting; UART has three. These observations are not a long-recording guarantee.

| Audio setting | Payload B/s | Native USB | UART 115200 | UART 921600 | UART 2000000 |
|---|---:|---|---|---|---|
| 16000 Hz f32 | 64000 | Pass (1/1) | Fail (0/3) | Pass (3/3) | Pass (3/3) |
| 16000 Hz i16 | 32000 | Pass (1/1) | Fail (0/3) | Pass (3/3) | Pass (3/3) |
| 16000 Hz i8 | 16000 | Pass (1/1) | Fail (0/3) | Pass (3/3) | Pass (3/3) |
| 8000 Hz i16 | 16000 | Pass (1/1) | Fail (0/3) | Pass (3/3) | Pass (3/3) |
| 8000 Hz i8 | 8000 | Pass (1/1) | Pass (3/3) | Pass (3/3) | Pass (3/3) |

## 6. Analysis

Do not label a high rate from a lossy speed=0 run as sustainable capacity. Compare sample counts and CRC/sequence counts as well as timing. The native USB burst runs showed losses; their speed=1 checks should be considered separately. A UART run can receive all samples but take longer than the audio duration, which fails real time without necessarily dropping data in this file-based experiment.

For 320-sample packets, overhead is relatively smaller for float32 than int8 because the header is fixed. Smaller packets have a larger header fraction and more host writes. A larger numeric format does not inherently increase link bytes/s, but it requires more bytes/s for the same audio sampling rate.

Prediction versus observation: the 115200 UART real-time prediction was correct: only 8 kHz int8 passed. Both higher UART rates supported all five tested settings. The native USB forecast of 100000-500000 payload B/s was not established as sustainable burst capacity because most burst trials lost data. Some native USB trials waited for the three-second timeout after END was not received; the total-time rate includes that wait. The loss-free paced USB trials are stronger evidence for real-time feasibility than a high host-enqueue rate. The exact cause of the native burst losses has not been isolated; no hardware speed claim is made from those lossy trials.

Feature return rate is calculated, not measured with features enabled in this mission: default 40 values at a 20 ms hop approach 9050 wire B/s (50*(13+8+4*40)). At 10 ms hop, 40 log-mel values approach 18100 wire B/s; 13 MFCCs approach 7300 wire B/s. Finite recordings have whole-frame edge effects.

## 7. What we learnt

A visible COM port does not guarantee a responding application. Port ownership, reset/control-line state and physical connections must be checked. The initial UART PONG was followed by failed checks; reconnecting later produced a working UART while native USB was absent. This observation does not prove the cause of the earlier failures. Serial Monitor being open previously caused Access is denied; closing it fixed that earlier access issue.

The first board ROM check over UART failed to receive data. Native USB ROM access worked, and normal firmware was restored with UART DTR/RTS inactive. No firmware was erased or replaced during these diagnostics. The original starter files remain unchanged.

## 8. LLM log

The assistant helped inspect the starter, calculate rates/overhead, prepare the host benchmark and interpret actual logs. Consulted primary source: [Espressif USB Serial/JTAG documentation](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/usb-serial-jtag-console.html). Predictions are linked above. This is AI-assisted code; the team must understand it and follow the instructor's LLM-use rules. No student roles or reflections have been fabricated.

## Coverage still to verify

- [x] UART throughput, all three rates/formats
- [x] USB throughput, all three host baud settings/formats
- [x] UART real-time table, all three rates/five formats
- [x] USB real-time table, five formats
- [x] UART packet-size comparisons, four sizes
- [x] USB packet-size comparisons, four sizes

### Plots

![Received throughput versus selected baud](throughput_vs_baud.png)

![Packet-size comparison with lossy runs marked](packet_size_comparison.png)

Team-supplied expectations, roles and joint reflection are recorded in TEAM_REFLECTION.md. This record is included in the final PDF.
