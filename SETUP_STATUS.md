# Assignment 2 - Team 4, EdgeX

Working directory: `E:\Edgeainew\Assignment2\edge_ai_assignment2`.

This project is separate from Assignment 1 (`E:\Edgeainew\EdgeAI`). No Assignment 1 code, model, dataset or GitHub repository was changed during this setup. No GitHub repository has been created or assigned for Assignment 2.

## Setup completed

- Extracted `../edge_ai_assignment2.zip` and read its README and starter files.
- Confirmed Team 4 - EdgeX in this assignment's TEAMS.csv.
- Confirmed 144 one-second clips: 24 each of on, off, stop, go, _unknown and _silence.
- Generated `team_04_preview.wav` using the supplied command. The actual script writes two clips per class, for 12 examples in total, with gaps.
- Kept every instructor-provided file byte-for-byte unchanged, including team_audio.py and speech_pool.npz. Evidence: starter_integrity.json.
- Created a project-local Python environment using existing NumPy/Matplotlib installations and adding pyserial. Use the environment's Python for board commands.
- Detected an installed Espressif Arduino board package version 3.3.5. Actual board selection and Tools settings have not been verified or changed.

## Hardware status

After the team connected the board, COM5 appeared as USB Serial Device. COM3 and COM4 remain Bluetooth links. A starter-protocol PING on COM5 at 921600 baud with a 3-second timeout received no reply. This does not establish whether the cause is missing firmware, USB configuration or another connection setting. The next setup step is to upload the supplied starter sketch using the instructor's board and USB CDC settings, then repeat PING and INFO. No firmware has been uploaded by the assistant and no throughput, feature or storage measurements have been recorded.

Connect the ESP32-S3 using data-capable cables for its USB and COM/UART ports. Close Arduino Serial Monitor before Python opens a serial port. Then identify the actual board ports:

```powershell
.\.venv\Scripts\python.exe board_link.py ports
.\.venv\Scripts\python.exe board_link.py --port COM_NN info
```

Replace COM_NN with a verified board port, not a Bluetooth port. The info command requires the starter sketch to have been uploaded first.

The instructor's initial Arduino settings are ESP32S3 Dev Module and USB CDC On Boot Enabled. Start with those settings, then measure and document the flash/PSRAM/partition choices required by Mission 2. Do not claim memory capacity from settings alone: inspect board info and test it.

To regenerate the preview:

```powershell
.\.venv\Scripts\python.exe team_audio.py 4
```

The original README is the assignment specification. The setup has not completed any of the five missions. Work still required includes quantisation and packing, the NumPy feature reference, SAVE implementation, feature optimisation, throughput and storage experiments, power-cycle CRC proof, loss-safe sample indexing and labelling, the captured board-feature dataset, domain-shift comparisons and classifier, and the PDF mission records/data card/commitment memo/LLM log/team reflection.

Final deliverable: a ZIP containing `team_04_module2/`, as described in the instructor README. Deadline: Monday, 30 November 2026. All board results must be genuine measurements; laptop-only checks must be labelled accordingly.

## First firmware upload and follow-up check

The team supplied a successful Arduino upload log: ESP32-S3 revision v0.2, 240 MHz, embedded 8 MB PSRAM, USB-Serial/JTAG. Sketch size was 396287 bytes and static globals 39560 bytes. All upload hashes verified and esptool reset the board. These upload figures do not establish usable PSRAM or LittleFS capacity.

The subsequent Python PING and INFO attempts could not open COM5: Windows returned PermissionError 13, Access is denied. This is a port-access failure, not a firmware response timeout. The next action is to close Arduino Serial Monitor/Serial Plotter or any other serial application, then retry PING and INFO. No throughput or storage measurements have been made yet.

## Communication established after closing Serial Monitor

COM5 PING returned PONG. INFO: CPU 240 MHz; free internal heap 259804 bytes; largest internal block 208884 bytes; detected flash chip 16777216 bytes (16 MiB); LittleFS total 1441792 bytes, used 8192 bytes; PSRAM size/free/largest all zero. Raw evidence is setup_board_check.json.

Closing Serial Monitor resolved the Windows Access is denied failure. The upload log reported physical 8 MB PSRAM, but the running firmware currently reports zero available PSRAM. PSRAM and filesystem configuration must be addressed and measured in Mission 2. Initial communication is verified; USB-versus-UART throughput is not yet measured. Next, connect the board's COM/UART port as well, using a second data-capable cable, and identify both interfaces.

## Both USB interfaces verified

After the second cable was connected, COM6 appeared as USB-Enhanced-SERIAL CH343. COM5 is the native USB interface; COM6 is the COM/UART bridge interface. Both returned PONG and consistent INFO at host baud 921600. Raw evidence: setup_two_port_check.json. Both were closed after the checks. Bluetooth COM3/COM4 were not probed.

Mission 1 can now start with feat=False and store="none". Throughput has not yet been measured. At 16000 samples/s, the calculated audio payload rates are 64000 B/s for float32, 32000 B/s for int16 and 16000 B/s for int8. An 8N1 UART at 115200 baud has an ideal ceiling of 11520 bytes/s before this assignment's packet overhead; these are calculations, not observed board results.

## Mission 1 first receive-only check

Created mission1.py and recorded calculated requirements and LLM forecasts in results/mission1/PREDICTIONS_AND_LLM_LOG.md before streaming measurements. Both ports remained detected, but COM6 stopped answering PING during this session. It also returned no reply at 115200, 921600 and 2000000 baud with DTR/RTS inactive; evidence is connection_diagnostics.json. The earlier two-port PONG check remains a historical successful observation, not a guarantee of current UART operation. No UART throughput result is claimed.

COM5 successfully received a 0.25-second Team 4 int16 recording: 4000 samples, 8000 payload bytes, 13 data packets plus END. The board reported 14 valid protocol frames, zero gaps/CRC/length/duplicate/UART errors, no storage and no feature frames. Raw evidence: results/mission1/usb_smoke.json. The 37 ms receive interval is a short smoke test, not a stable capacity estimate. Host write timing was 19.15 ms versus 81.89 ms for the complete transaction; buffering and setup make those rates differ.

Next hardware action: press RST once with both cables connected and Serial Monitor closed, then recheck the UART connection before comparing both ports. No firmware changes or flash writes were made during these tests. The benchmark can run one interface independently with --interface usb or --interface uart.

## After the team's manual reset

COM5 still returned PONG and INFO. COM6 initially produced a Windows device-configuration error (Win32 error 31); Device Manager subsequently reported the CH343 device healthy (ConfigManagerErrorCode 0). Its installed WCH driver reports version 2.1.2025.7. Fresh serial handles with DTR/RTS inactive could configure COM6 at 115200, 921600 and 2000000 baud, but no PONG was received at any of those rates. The configuration error was transient; the outstanding issue is no UART reply. Evidence: after_reset_check.json and uart_after_reset_diagnostics.json.

No UART throughput test was started. Next physical troubleshooting step: reconnect only the COM/UART cable, preferably to another laptop USB socket, while leaving the native USB cable connected and Serial Monitor closed. Re-enumerate ports afterwards because the COM number may change.

## UART recovered and benchmarked

After the team's later reconnection, only CH343 COM6 and Bluetooth ports appeared; native USB COM5 was absent. COM6 returned PONG and INFO, then passed a zero-loss 8000-byte smoke test. All 84 UART Mission 1 trials completed with expected sample counts and zero reported loss/errors: 27 throughput trials (3 baud rates x 3 formats x 3 repeats), 45 real-time trials (3 rates x 5 audio settings x 3 repeats), and 12 packet-size trials (4 sizes x 3 repeats at 2000000 baud).

At 115200 baud, only 8 kHz int8 met the declared short-run real-time criterion. At 921600 and 2000000 baud, all five requested audio combinations met it. UART baud was restored to 921600 and the port was closed. No board firmware or flash data was changed. The exact reason for the previous intermittent UART failures has not been established.

Raw data: results/mission1/all_20261119_231936/. Combined tables and graphs: results/mission1/summary.csv, summary.json, throughput_vs_baud.png, packet_size_comparison.png and MISSION1_WORKING_RECORD.md. Earlier native USB burst tests were lossy, while its five short real-time tests were loss-free; these remain separately labelled. The outstanding hardware comparison for Mission 1 is the four USB packet sizes. Connect only the board's native USB port next, then re-enumerate and test it before measuring.

## Native USB packet-size measurements completed

After the team connected the known-working cable to the board's USB port and pressed reset, native COM5 reappeared and returned PONG/INFO. COM/UART was absent during these measurements. Recorded 12 native USB speed=0 packet-size trials: 8, 64, 320 and 1024 samples per int16 packet, three repetitions each, with 3 seconds of Team 4 audio. All 12 burst trials lost some data; none is claimed as a sustainable zero-loss capacity. Earlier five USB speed=1 tests were zero-loss. Raw data: results/mission1/packets_20261119_233047/.

All six hardware-coverage groups for Mission 1 are now measured. The combined working record follows the required eight headings and includes predictions, methodology, actual counts, real-time table, loss cautions, feature-return calculations, and plots. It remains a working Markdown record; the final PDF and genuine student role/reflection entries are still pending. No original starter files, firmware, flash settings or existing recording data were changed. Serial handles were closed after measurements.

Next mission: sampling, quantisation and storage. The last INFO still reports zero enabled PSRAM and only 1441792 filesystem bytes. Those measured configuration limits must be addressed before committing to a 144-second recording format and testing SAVE/power-cycle persistence. SAVE is still the original unimplemented starter TODO.

## OPI PSRAM verified; next SAVE/flash build prepared

After the team's OPI PSRAM upload, native COM5 returned PONG. INFO reported 8388608 PSRAM bytes, 8350496 free and 8257524 in the largest block; filesystem remained 1441792 bytes. Raw evidence is results/mission2/psram_check_*.json.

Prepared cmdSave() with chunked writes and file length/CRC readback verification, plus a sketch-local custom partitions.csv for 16 MiB flash: two 3 MiB app slots and a 10420224-byte data partition with the label expected by LittleFS. Original sketch/feature files are backed up under reference/. The supplied audio generator, speech pool, board_link.py and feature maths remain unchanged.

Compiled successfully with Arduino CLI 1.5.1 / ESP32 package 3.3.5, Hardware CDC and JTAG, CDC On Boot enabled, OPI PSRAM, 16 MiB flash and Custom partition scheme. The compiler reported 402207 program bytes and 40048 static-global bytes; the generated binary was independently checked to fit the actual 3 MiB app slot. An inherited volatile-increment deprecation warning is nonfatal. The build's partition CSV matches the prepared layout and fits exactly within 16 MiB.

These new SAVE/partition changes have NOT been uploaded or hardware-tested. Next manual step is the upload described in MISSION2_UPLOAD_STEPS.md, then INFO and a short storage/SAVE/CRC check. Full-recording persistence and physical power-cycle proof remain pending.

## Memory firmware uploaded; short SAVE check passed

The first manual memory upload failed to boot because its flash configuration was 4 MiB while the prepared partitions require 16 MiB. ROM output identified the partition overflow; the physical chip was already verified as 16 MiB. Uploaded the prepared, inspected 16 MiB build with Arduino CLI and verification. Native COM5 then answered PONG and reported 8388608 PSRAM bytes and 10420224 filesystem bytes. Preserve the 16MB Flash Size setting on subsequent uploads.

The three-second storage test passed: 48000 samples, 96000 int16 payload bytes, 150 data packets plus END, zero reported errors, exact PSRAM and flash byte equality, and matching CRC bb698688. SAVE took 252820 microseconds. This proves the short SAVE path; it does not prove survival of a physical power cycle. Evidence: results/mission2/storage_20261120_000114/manifest.json. A full 144-second storage test is now being run; physical power-cycle proof remains pending.

## Full 144-clip recording saved and read back

All 144 Team 4 clips were streamed at 16 kHz int16, scale 1, real-time pacing and 320 samples per packet, with feature extraction disabled. The capture/save/readback checks passed for 2304000 samples and 4608000 bytes. Both PSRAM and flash dumps matched every original host byte; CRC 56ea531e. Packet/sample counts and all asserted error counters passed. Raw evidence: results/mission2/storage_20261120_000313/manifest.json and sent_audio.bin. The serial handle is closed. Physical unplug/replug proof is still pending; do not mark persistence verified until the team disconnects every power source, reconnects and the verify command passes.

## Full recording survived the team's physical power cycle

After the team reported disconnecting/reconnecting the board, storage_check.py verify passed on COM5. The flash dump retained all 4608000 original bytes with CRC 56ea531e and exact byte equality to the host recording. INFO reported no RAM recording, and the PSRAM recording CRC query returned zero bytes. The manifest now records physical_power_cycle_reported_by_team=true and power_cycle_verified=true. Evidence: results/mission2/storage_20261120_000313/manifest.json. This completes the full-recording SAVE/power-cycle persistence check, not all of Mission 2 or the complete assignment. Sampling/quantisation experiments and SRAM/PSRAM capacity measurements remain; feature extraction, labelled dataset, model comparisons and final submission artifacts also remain. Serial handle closed after verification.

## Native USB progress after continuing Mission 2–5

Sampling/quantisation analysis is complete: all 144 clips, filtered 8/16 kHz and four format/scale settings (1152 rows). Whine estimated at 6636.508 Hz; alias at 1363.492 Hz, measured bin 1363 Hz; filtering reduced that bin by 50.081 dB. Protected team_audio.py and speech_pool.npz hashes match the original. See mission2_analysis.py and results/mission2/sampling_quantisation.json.

Capacity: 7 whole seconds SRAM accepted versus 8 refused, with successful full SRAM byte readback. 258 whole seconds PSRAM accepted versus 259 refused; two complete 258-second streams had correct counts and CRC, but their raw PSRAM dumps were incomplete. The latter is NOT an exact-byte readback pass. Results/capacity directories preserve failures. Smaller one-sample probes were intermittent; later probes used paced 0.25-second Team 4 clips. New READ range protocol and larger native transmit queue have not yet established reliable full native USB audio readback. Repeated native READ failures are retained in flash_readback*.json; a final read-only diagnostic was stopped after prolonged lack of completion. No new physical-cycle success is claimed.

Mission 3 native USB: original DFT median 1855593.5 us/frame, only 16/499 frames and no summary before host timeout. Portable radix-2 FFT default: 499/499, average 1624 us, max 2574 us, max same-input error 0.0001002. Alternate 400/160 log-mel and 13 MFCC trials: 998/998, no errors, worst difference below 0.000147. Native C++/NumPy checks covered all 144 clips for all three configurations. Native short rate sweep (4-second clips, 3 repetitions) passed up to 8x without features and 4x with; next tested rates failed. These sweeps precede the later READ/TX-queue additions, so final-setting confirmation remains appropriate.

Mission 4: absolute sample positions from seq*spp, explicit total timeline, reset overlap after gaps, preserve hop grid, L events for exact missing packet ranges. Earlier short deliberate skip(10,11,200) and leading/trailing skip(0,299) checks passed counts and label positions. Full baseline results/datasets/baseline_20261120_004111 passed at real-time pace with PSRAM and SAVE: 7200 data packets plus END, 2304000 samples, 7199 frames, zero reported errors, 1176 valid frames/class, all 143 cross-clip rows retained as ambiguous. Same-input max difference 0.0001172. SAVE n=4608000, CRC 56ea531e, time 24.172989 seconds. Full intentional-loss capture with L-event evidence remains pending.

Mission 5 baseline: mean original-float-versus-board absolute difference 0.004700 dB; nearest-centroid classifier 29/48 correct on laptop and 29/48 on board. Train-only scaler and fixed 96/48 clip split, per-band/per-class differences, predictions and heatmap saved. Int8 S1, int8 smaller scale and unfiltered 8 kHz full board captures remain pending.

Current uploaded firmware: build/mission4, compile_tx_queue.log and upload_tx_queue.log; 403759 compiler-reported program bytes, 35960 static-global bytes. Includes FFT, allocation-error cleanup, SAVE, bounded READ, absolute timeline/L gap records, native TX queue 8192 and write timeout 2000 ms. All uploads retained the same verified 16 MiB/OPI/custom partition profile; flash data partition was not reflashed. Original raw DUMP remains accessible with dump(where, chunked=False). Board.dump defaults to bounded READ with chunk and full CRC; native raw readback remains unresolved. Latest source board_link.py avoids changing timeout during binary traffic.

Working records generated for Missions 2–5 and data_card.md. TEAM04_PROGRESS.md lists remaining coverage. NEXT: user reconnects only COM/UART cable (previously CH343 COM6), Serial Monitor closed; enumerate and PING; measure starter/FFT COM feature trials and speed sweep, verify saved flash through COM, finish full loss capture and Mission 5 variants, then final PDF/memo/team reflection/ZIP. No final submission-ready claim. Assignment 1 untouched.

Final native bounded-read diagnostic completed with a timeout rather than a successful dump: at offset 262144 it returned 1024/4096 bytes. Its error/partial-data diagnostic is in post_capacity_flash_check.json. No serial diagnostic process remains active. COM/UART connection is the next required physical action.

## COM/UART reconnect did not enumerate

After the team reported COM connected, pyserial listed only Bluetooth COM3/COM4. Windows PnP reported Unknown USB Device (Device Descriptor Request Failed), status Error, ConfigManagerErrorCode 43. No CH343/ESP32 serial device was available, so no board commands, feature tests or firmware uploads were attempted. Requested physical reseating and another laptop USB socket using the known-working data cable. Await reconnection before dependent hardware work.

Independent baseline audit passed: all 7199 feature rows retained, all 143 ambiguous rows preserved with -1 labels/clip IDs, 1176 valid frames per class, exact first_sample timeline np.arange(7199)*320. Evidence: results/datasets/baseline_integrity_audit.json. Changed Python files passed syntax compilation. These checks do not complete the remaining hardware missions.

## UART workflow completed; final physical recheck requested

COM6 recovered after another laptop USB socket; CH343 PnP status OK/error code 0, PONG/INFO successful. All remaining measured steps completed in results/uart_workflow_20261120_010713/workflow.json. Final UART readback matched all 4608000 original bytes in 59.906 seconds. Original DFT and FFT were compared on COM, the final firmware restored, both UART feature variants passed, speed=2 passed three trials with/without features while speed=4 was late without losing data. Do not call that timing failure packet loss.

Full deliberate skip test reported exact missing sequences 10,11,200 through board L events, 2303040 received samples and 7194 windows, preserving labels. All three extra Mission 5 captures passed counts and tolerance. Accuracy (laptop/board correct out of 48): int16 29/29; int8 S1 29/28; int8 S0.5 29/31; 8k unfiltered versus filtered laptop 26/10. Full maximum memory recording and exact UART byte readback passed: SRAM 7 seconds, PSRAM 258; next whole seconds refused. Final 144-clip UART baseline with PSRAM, SAVE/RAM/flash CRCs passed, metadata results/datasets/baseline_20261120_011855/capture.json.

Team provided all four names/responsibilities, predicted int8 smaller payload and board/Python differences, and learned debugging/integrity/reference validation. Recorded in TEAM_REFLECTION.md without invented role rotations. LLM_LOG.md separates assistance. Report generator build_report_pdf.py uses the bundled reportlab runtime; first layouts rendered/inspected, memo verified one page, current draft 22 pages. Latest final PDF must still be rendered/verified after physical recheck.

Asked team to unplug every cable, confirm LED off, wait 5 seconds, reconnect only COM/UART and report completion. No board commands are running while waiting. After that response run verify_final_power_cycle.py --port COM6 --confirm-power-cycle; regenerate final_documents.py and build_report_pdf.py; render/inspect final pages; mark pdf_validation visually_verified only from actual inspection; run package_submission.py. Archive creation asserts physical/technical checks and PDF visual verification. Final target E:/Edgeainew/Assignment2/team_04_module2.zip, root folder team_04_module2. Assignment 1 untouched.

## Final physical proof and PDF checks passed

After the team explicitly reported all power disconnected and only COM/UART reconnected, verify_final_power_cycle.py passed on COM6. INFO/PSRAM CRC showed no RAM recording. Flash length/CRC matched and all 4608000 bytes matched the original host payload exactly. Evidence: results/final_power_cycle.json and timestamped copy. This is an actual team-reported physical cycle, not inferred from a firmware upload or serial reset.

final_documents.py now reports all technical checks true: completed UART workflow, all four domain settings, full clean UART baseline, exact missing-packet proof, maximum memory byte readback, supplied reflection, final physical cycle and protected audio hashes. The final 22-page report was regenerated, all pages rendered and visually inspected; automatic checks found no text outside margins and confirmed all eight headings for each mission, team names and a one-page memo. PDF hash is bound to the visual-verification record. See output/pdf/pdf_validation.json and layout_audit.json. Final archive packaging/audit follows; no teacher upload or Assignment 1 changes.
