# The Doorbell's Ears - Team 4, EdgeX

ESP32-S3 audio streaming, persistent storage, on-board log-mel features, loss accounting and laptop/board comparison for AI255TBD Edge AI Module 2.

## Submission update - 30 November 2026

The instructor now requires **a GitHub repository, one PDF, and a continuous 5-8 minute Google Drive demo video**. A ZIP and an in-person live run are no longer the submission format. Deadline: Monday, 30 November 2026. The supplied announcement did not specify a time of day.

- **Repository:** https://github.com/YashP001/EdgeAI-Module2
- **PDF to upload:** [team_04_module2_report.pdf](team_04_module2_report.pdf) - 22 pages, about 5.83 MB; all five mission records with all eight headings, one-page commitment memo, data card, LLM log and team reflection.
- **Recording guide:** [VIDEO_SUBMISSION_PLAN.md](VIDEO_SUBMISSION_PLAN.md).
- **Form numbers:** [SUBMISSION_NUMBERS.md](SUBMISSION_NUMBERS.md), based on the verified earlier baseline. Use the new video run's values if they differ.
- **Video/Drive link:** **not recorded or supplied yet**. The actual unplug/replug video timestamp and signed-out playback verification are pending. Earlier experiment logs and power-cycle evidence are not a video.
- **Submit/edit the form using a college Google account:** https://forms.gle/UTSCCgQUQ5FMHdqT6 . Submit once per team; edit an existing response instead of sending a duplicate.

Current video/form readiness is tracked in [results/new_submission_status.json](results/new_submission_status.json). Older technical/ZIP audits describe the earlier completed experiment package, not completion of the new video requirement. No Google Form has been submitted by this preparation.

## Team and responsibilities

| Member | Team-supplied responsibility |
|---|---|
| Priyanshi Gupta | Board setup, Arduino/USB configuration and communication measurements |
| Swayam Goyal | Audio representation, streaming and persistent storage |
| Yash Bhalotia | Board/Python features, coding and timing comparisons |
| Yash Purwar | Loss validation, labelled dataset, model comparison and reporting |

See [TEAM_REFLECTION.md](TEAM_REFLECTION.md) and [LLM_LOG.md](LLM_LOG.md) for the team's supplied reflection and explicit AI-assistance disclosure. All four members must appear and explain a part in the new continuous video.

## Measured design

| Item | Verified baseline |
|---|---|
| Team data | All 144 Team 4 clips, 24 per class; protected generator and speech pool unchanged |
| Connection | COM/UART, 921600 baud; real-time speed=1 |
| Audio | Filtered 16 kHz, int16, scale S=1 |
| Storage | PSRAM during capture; verified SAVE to LittleFS flash |
| Recording | 2304000 samples, 4608000 bytes |
| Memory | PSRAM 8388608 bytes; filesystem 10420224 bytes |
| Features | 480-sample Hann window (30 ms), hop 320 (20 ms), FFT 512, 40 HTK log-mel bands, no MFCCs |
| Board computation | Average 1628 us; maximum 1805 us per frame in the selected full UART capture |
| Protocol frames received | 7201: 7200 data packets plus END |
| Feature frames | 7199; zero reported clean-run gaps, bad CRCs, duplicates or UART errors |
| Labels | 1176 valid frames/class; all 143 clip-straddling rows retained with label/clip_id=-1 |
| Laptop/board mean absolute difference | 0.004700 dB versus original filtered float32 input |
| Same-quantised worst difference | 0.000117131, below the required 0.05 tolerance |
| Recording CRC32 | 56ea531e hexadecimal |

Every received feature row is retained. Ambiguous boundary rows are flagged, and excluded only from per-clip classifier aggregates to avoid mixing train/test clips. The selected root [dataset.npz](dataset.npz) is identical to the complete baseline capture under results/datasets/baseline_20261120_011855/. Source audio clips are never removed.

Native USB short raw/bounded dump failures remain documented. UART passed exact readback of the complete 144-second saved recording, a physical power-cycle test, and the 258-second maximum-PSRAM recording. The next whole-second allocations were refused (SRAM 8 seconds; PSRAM 259). The original DFT took about 1.86 seconds/frame; the portable FFT takes about 1.63 milliseconds on this board. These are measurements, not universal hardware guarantees.

## Set up and run

Use the finished sketch in [doorbell_board_starter/](doorbell_board_starter/) with its adjacent partitions.csv. Arduino Tools: ESP32S3 Dev Module, Hardware CDC and JTAG, USB CDC On Boot enabled, OPI PSRAM, Flash Size **16MB (128Mb)**, Partition Scheme **Custom**. An earlier 4MB boot configuration failed; do not revert to it.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe board_link.py ports
.\.venv\Scripts\python.exe board_link.py --port COM6 ping
.\.venv\Scripts\python.exe board_link.py --port COM6 info
```

Use the actual enumerated UART port. Keep Arduino Serial Monitor closed.

### Prepare the continuous recording

```powershell
.\.venv\Scripts\python.exe recording_demo.py --plan-only
.\.venv\Scripts\python.exe recording_demo.py --port COM6
```

The plan-only option does not access the board. The live script requires a real connected board and manual unplug/replug, prints actual summary counters before SAVE, verifies exact flash bytes, and opens the new dataset. It does **not** record the screen/camera, check who appeared, upload a video, or invent a timestamp. Rehearse the new console flow before recording. See the timed speaking plan for each member in [VIDEO_SUBMISSION_PLAN.md](VIDEO_SUBMISSION_PLAN.md).

### Other reproducible commands

```powershell
.\.venv\Scripts\python.exe capture_dataset.py --port COM6 --interface uart --tag clean_practice --store psram --save --show-summary
.\.venv\Scripts\python.exe capture_dataset.py --port COM6 --interface uart --tag loss_practice --skip 10 11 200 --show-summary
.\.venv\Scripts\python.exe mission2_analysis.py
.\.venv\Scripts\python.exe domain_shift.py
```

The deliberate-loss experiment expects exact missing packets 10,11,200 and 7194 valid windows, with later samples kept on the original timeline. Do not mix that dataset with the clean submission dataset. The source generator and speech_pool.npz must stay together. A fresh venv installs its own dependencies; no venv, build cache or recording is committed here.

## Evidence and code map

| Path | Contents |
|---|---|
| `recording_demo.py` | Guided actual continuous-run demo; console event markers and new-run form values |
| `capture_dataset.py` | Board streaming, strict counts/tolerance checks, labels, NPZ and SAVE verification |
| `audio_format.py` | Quantisation, packing, unpacking and SQNR |
| `board_link.py` | Serial protocol, frame/gap collection and CRC-checked bounded dump |
| `features_reference.py` | Exact NumPy reference feature recipe |
| `doorbell_board_starter/` | Finished firmware, FFT features and custom flash partition table |
| `dataset.npz`, `data_card.md` | Complete clean board dataset and provenance/row policy |
| `domain_shift.py`, `results/mission5/` | Four-setting differences, heatmaps and train-only nearest-centroid evaluation |
| `results/mission1/`, `results/mission2/`, `results/mission3/` | Measurements, plots, predictions, failures and fixes |
| `results/uart_workflow_20261120_010713/` | Completed sequential UART experiment audit |
| `results/final_power_cycle.json` | Earlier actual team-reported physical-cycle result, not a video |
| `reference/` | Preserved original firmware/host link and arithmetic-check candidate |
| `INSTRUCTOR_README.md` | Original handout unchanged; its ZIP/live-run instructions are superseded |

Classifier held-out results (laptop/board correct out of 48): baseline 29/29; int8 S1 29/28; int8 S0.5 29/31; filtered 8 kHz laptop versus unfiltered 8 kHz board 26/10. All use fixed clip-level splits and train-only standardisation. Synthetic voices in one simulated room do not establish field recognition performance.

The optional report generator needs requirements-report.txt, Windows Arial fonts and a PDF renderer for visual QA. Diagnostic/legacy scripts are retained for transparency; package_submission.py implements the old ZIP workflow and is not the current submission method. Assignment 1 is a separate repository and is not changed here.
