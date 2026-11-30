# Team 4 — EdgeX: measured progress

Assignment 2 is separate from Assignment 1. Work is in this directory. Original instructor instructions remain in README.md. Original firmware/host-link backups are in reference/. Never edit team_audio.py or speech_pool.npz; all 144 Team 4 clips remain available and all returned dataset rows are retained.

## What has actual evidence

- Mission 1: both-port receive-only measurements and all required format/baud/packet-size groups. Native USB burst losses are retained as failures, distinct from loss-free paced runs. See results/mission1/MISSION1_WORKING_RECORD.md.
- Mission 2: quantisation/SQNR, alias/filter spectra, memory/SAVE and corrected 16 MiB configuration measured. Earlier native USB maximum dumps failed; the later UART test passed exact full readback of seven SRAM seconds and 258 PSRAM seconds, with next-second allocation refusal. The 144-second physical-cycle check already passed earlier; the final-firmware physical recheck is awaiting the team. See results/mission2/MISSION2_WORKING_RECORD.md.
- Mission 3: original DFT and FFT measured on both ports; default/alternate-window/MFCC FFT trials passed tolerance and frame counts. Native USB short sweep passed up to 8x without features and 4x with; UART 921600 passed 2x with and without features. At requested 4x UART retained the data but was late: timing failure is not called data loss. USB sweep predates later TX-buffer changes; final UART measurements use the final firmware.
- Mission 4: full final UART clean capture passed with 7199 frames and 143 ambiguous rows preserved. Full deliberate-loss capture independently reported packets 10,11,200, exactly 960 missing samples and five missing windows (7194 received), with correct later positions. Both-port speed results and short leading/trailing gap tests are retained.
- Mission 5: all four full board captures and comparisons completed. Correct predictions (laptop/board): baseline 29/29, int8 S1 29/28, int8 S0.5 29/31, unfiltered 8 kHz versus filtered 8 kHz reference 26/10, each out of 48. Train-only scaler/centroids, split IDs, per-class/per-band errors, predictions and heatmaps are saved.

## Main files

- `audio_format.py`: quantise, pack, unpack and SQNR.
- `mission2_analysis.py`, `memory_capacity.py`, `storage_check.py`: quality, capacity and persistence experiments.
- `features_reference.py`: exact NumPy recipe.
- `feature_trial.py`, `rate_sweep.py`: measured board timing and finite-grid speed checks.
- `capture_dataset.py`: actual board datasets, error checks, loss-safe labels; no returned row is deleted.
- `domain_shift.py`: aligned differences, heatmaps and leakage-free nearest-centroid evaluation.
- `data_card.md`: clean baseline dataset provenance and row policy.
- `mission2_report.py`, `mission3_report.py`, `dataset_reports.py`: regenerate working records from actual artifacts.
- `check_saved_flash.py`: verify the persistent recording after firmware changes without claiming another physical cycle.

Run Python commands with `.\.venv\Scripts\python.exe` from this directory. Keep Serial Monitor closed during serial experiments. Native USB is COM5; UART was COM6, but re-enumerate after reconnecting.

## Final firmware details

ESP32S3 Dev Module; Hardware CDC and JTAG; USB CDC On Boot enabled; OPI PSRAM; 16MB (128Mb) flash; Custom partitions.csv. Two 3 MiB app slots and a 10420224-byte LittleFS data partition. SAVE checks file length and CRC after closing/reopening. SAVE is not atomic against power loss during the write.

Additional protocol fields `spp` and `total` preserve the original timeline. Downward `L` messages identify missing packet ranges. `READ where offset length` limits raw readback to 4096 bytes with a block CRC; Board.dump also verifies whole-recording CRC. The old raw DUMP remains accessible using `dump(where, chunked=False)` for diagnosis. Native USB bounded readback produced short replies and remains unresolved; UART passed exact full readback (4608000 bytes in about 59.9 seconds), including the maximum 258-second PSRAM test. Native TX queue is configured to 8192 bytes with a 2000 ms write timeout, but those changes did not establish reliable native readback. Failed native diagnostics remain preserved. No incomplete dump is treated as a pass.

## Submission still requires

All UART workflow measurements completed successfully: results/uart_workflow_20261120_010713/workflow.json. Team supplied roles, predictions and joint reflection, recorded in TEAM_REFLECTION.md. The final physical power-cycle check passed: RAM recording absent, all 4608000 flash bytes identical (results/final_power_cycle.json). The 22-page report includes all five eight-heading records, the one-page memo, data card, reflection and LLM log. All final PDF pages were rendered and visually inspected; bounds, headings and one-page memo checks passed. Package generation checks these results and audits ZIP integrity and required contents. No automatic upload/submission to the teacher is performed.
