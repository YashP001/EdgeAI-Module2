# LLM assistance log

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

## 30 November recording rehearsal: SAVE timeout

The team shared a real failure after all 7199 expected feature frames arrived with zero returned CRC errors: SAVE received no reply. A subsequent port read failed with Windows access denied; after a physical reconnect COM6 responded again. The assistant found that SAVE changed `serial.timeout` immediately before sending its command. As with our earlier bounded-read fix, this unnecessarily reapplied Windows serial device settings. This is a suspected trigger rather than a proven driver-level diagnosis.

The assistant changed SAVE to keep the existing port settings and wait across multiple reads for one complete reply, with a 120-second deadline. It sends SAVE only once and still rejects errors; no timeout is treated as a successful write. Three transport regression tests cover delayed/partial replies, explicit board errors and a missing reply. The failed capture artifacts are retained. A failed recording does not satisfy the continuous-video requirement.

The full 144-clip hardware retest passed at speed=1: 7201 protocol frames, 7199 feature frames, zero reported CRC/sequence/UART errors, and all 143 ambiguous rows preserved. SAVE wrote 4608000 bytes in 36.563 seconds with CRC `56ea531e`, followed by a matching flash CRC check. Evidence: `results/datasets/save_fix_check_20261130_154524/capture.json`. No firmware re-upload was needed. This retest was not a recorded continuous demo or a new physical power-cycle test.
