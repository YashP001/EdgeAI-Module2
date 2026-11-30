# One-page commitment memo to the client

Team 4 - EdgeX | The Doorbell's Ears | 20 November 2026

We select filtered 16 kHz, int16, fixed scale S=1. The scale is chosen before hearing a clip from the supplied [-1,1] input contract, not from future peaks. This keeps bandwidth below the 8 kHz Nyquist limit and preserves headroom. At 8 kHz without filtering the measured 6636.5 Hz whine aliases to 1363.5 Hz; filtering reduced its observed bin by 50.1 dB.

| Commitment | Measured configuration or budget |
|---|---|
| Port and pacing | COM/UART, 921600 baud, speed=1. The tested speed grid passed 2x in all three four-second trials with features on/off; 4x was loss-free but late. This is 100% tested speed headroom, not a continuous maximum guarantee. |
| Input rate | 32000 audio payload bytes/s; about 32650 bytes/s with 13-byte packet overhead at 50 packets/s, below the 92160-byte/s UART wire ceiling. |
| Recording | All 144 clips: 2304000 samples, 4608000 bytes, first in PSRAM, then verified SAVE to LittleFS. SRAM is too small for the corpus. |
| Memory and Tools | ESP32S3 Dev Module; Hardware CDC and JTAG; CDC On Boot enabled; OPI PSRAM; 16MB flash; Custom partitions.csv. PSRAM 8388608 bytes; LittleFS 10420224, usage 4628480 and room 5791744 bytes after the verified recording. |
| Features and compute | Symmetric Hann 480 samples, hop 320, FFT 512, 40 HTK log-mel bands. Full selected run: average 1.628 ms, max 1.805 ms against a 20 ms hop budget. About 9050 bytes/s returned including metadata/framing/CRC. |

The clean capture returned all 7199 windows with zero reported packet/CRC/duplicate/UART/storage errors. All 143 cross-clip rows are retained and marked ambiguous; 1176 valid rows/class remain for clip-level comparison. Intentional omission of packets 10,11,200 was identified independently by board gap events and removed exactly five affected windows without shifting later labels. Final post-power-cycle readback status: PASS - flash retained every byte and RAM was empty.

Mean board-versus-original-float difference is 0.004700 dB; worst same-quantised error is 0.000117, below 0.05. Held-out results: 8k_unfiltered: 26/48 laptop, 10/48 board; baseline: 29/48 laptop, 29/48 board; int8_scale1: 29/48 laptop, 28/48 board; int8_scale_half: 29/48 laptop, 31/48 board. Int8 S=0.5 improved this small test score but had 2225 clipped samples across the corpus and much larger feature error. We retain int16 because fidelity/headroom cost is affordable; we do not treat a two-clip score change as evidence of broader superiority.

The most likely practical failure is USB cable/driver/port behaviour: native USB readback was intermittent, and one reconnection gave Windows error 43. We choose the UART path that passed full byte readback, keep Serial Monitor closed, and reject mismatched counts/CRCs. SAVE is verified after completion but is not atomic if power fails while writing. Accuracy on synthetic voices is not a field-performance guarantee.
