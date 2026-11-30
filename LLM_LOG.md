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
