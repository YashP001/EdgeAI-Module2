# The Doorbell's Ears

**AI255TBD Edge AI - Assignment 2 | Team 4, EdgeX**

This is our work on sending audio from a laptop to an ESP32-S3, saving it on the board, and calculating log-mel features as the audio arrives. We then send the features back to Python and compare them with a NumPy implementation.

We used all 144 clips assigned to Team 4: 24 each for `on`, `off`, `stop`, `go`, other words and silence. The original audio generator and speech pool are unchanged.

[Report](team_04_module2_report.pdf) · [Data card](data_card.md)

## Our final setup

We chose **filtered 16 kHz audio, int16 samples and a fixed scale of S=1**. Audio goes through the board's COM/UART port at 921600 baud, at real-time speed. The board stores the recording in PSRAM, then `SAVE` writes it to LittleFS flash.

For features, we use a 480-sample Hann window, a 320-sample hop, a 512-point FFT and 40 HTK mel bands. That means a 30 ms window and a new frame every 20 ms. The baseline uses log-mel features, without MFCCs.

These are the results from our selected full UART run:

| Measurement | Result |
|---|---:|
| Clips / samples received | 144 / 2,304,000 |
| Audio payload | 4,608,000 bytes |
| Protocol frames received | 7,201: 7,200 data packets + END |
| Feature frames returned | 7,199 |
| Bad CRCs / gaps / duplicates / UART errors | 0 / 0 / 0 / 0 |
| Average / maximum feature computation | 1.628 ms / 1.805 ms per frame |
| Enabled PSRAM | 8,388,608 bytes |
| Filesystem size | 10,420,224 bytes |
| Mean difference from original float32 laptop features | 0.004700 dB |
| Worst difference with the same quantised input | 0.000117131, below the 0.05 tolerance |

After SAVE, we unplugged the board, reconnected it and compared the flash dump with what Python had sent. All 4,608,000 bytes matched, with CRC32 `56ea531e`. The PSRAM recording was gone after power was disconnected, as expected. The evidence is in [results/final_power_cycle.json](results/final_power_cycle.json).

## What took some fixing

The starter's DFT took about **1.86 seconds per frame**, which was far too slow for a 20 ms hop. Replacing the transform with a portable radix-2 FFT brought the full feature calculation down to roughly **1.63 milliseconds**. We compared the board and NumPy using the same quantised samples to separate implementation error from changes caused by the audio format.

The two USB ports behaved differently on our setup. Native USB passed paced feature tests, but larger audio readbacks were unreliable. We kept those failures in the results and selected UART, where the complete recording passed byte-for-byte readback. Short UART tests passed at 2x real time. At a requested 4x, all the data arrived, but the transfer was late; we count that as a timing failure, not packet loss.

The memory settings also mattered. Our board has 16 MB flash and 8 MB OPI PSRAM. An upload using a 4 MB flash configuration failed with the custom partition layout. After correcting it, the full recording fitted in both PSRAM and flash. Our whole-second capacity tests fitted seven seconds in SRAM and 258 seconds in PSRAM; the next whole-second allocation was refused in each case.

Filtering made a clear difference too. A background whine around 6,636.5 Hz appeared near 1,363.5 Hz when sampled at 8 kHz without filtering. Filtering before downsampling reduced the measured alias peak by about 50 dB. The spectra and SQNR plots are in [results/mission2/](results/mission2/).

## Dataset and loss checks

[dataset.npz](dataset.npz) contains all **7,199 returned feature rows**. We kept the 143 windows that cross clip boundaries and marked them with `label=-1`, `clip_id=-1` and `valid_label=False`. Each class has 1,176 frames that fall entirely within a clip. Boundary rows are left out only when calculating per-clip classifier statistics, to avoid mixing training and test clips.

We also streamed all 144 clips with packets **10, 11 and 200** deliberately skipped. The board reported those exact missing packet numbers. That removed 960 samples and affected five feature windows, leaving 7,194 windows. Later frames kept their original sample positions, so the gaps did not shift the remaining labels.

The selected capture is in [baseline_20261120_011855](results/datasets/baseline_20261120_011855/). [data_card.md](data_card.md) explains the fields, labels and limitations.

## Laptop vs board

For the nearest-centroid comparison, we used 96 training clips and 48 test clips. Standardisation was fitted on the laptop training clips only. Both tests used the same held-out clip IDs.

| Setting | Laptop correct | Board correct |
|---|---:|---:|
| Filtered 16 kHz, int16, S=1 | 29/48 | 29/48 |
| Filtered 16 kHz, int8, S=1 | 29/48 | 28/48 |
| Filtered 16 kHz, int8, S=0.5 | 29/48 | 31/48 |
| Filtered 8 kHz laptop vs unfiltered 8 kHz board | 26/48 | 10/48 |

Int8 with the smaller scale scored slightly higher on this test set, but it also clipped some samples and changed the features more. We kept int16 because its precision and headroom were affordable within the measured memory and link budgets. These results use synthetic speech in one simulated room, so they do not establish accuracy on a real doorbell.

The heatmaps, per-band and per-class differences, split IDs and confusion matrices are in [results/mission5/](results/mission5/).

## Running the project

Open the sketch in [doorbell_board_starter/](doorbell_board_starter/), keeping `features.h` and `partitions.csv` beside the `.ino` file. Our Arduino Tools settings were:

- **Board:** ESP32S3 Dev Module
- **USB Mode:** Hardware CDC and JTAG
- **USB CDC On Boot:** Enabled
- **PSRAM:** OPI PSRAM
- **Flash Size:** 16MB (128Mb)
- **Partition Scheme:** Custom

Set up Python and check the connection:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe board_link.py ports
.\.venv\Scripts\python.exe board_link.py --port COM6 ping
.\.venv\Scripts\python.exe board_link.py --port COM6 info
```

`COM6` was our UART port. Replace it if your laptop assigns a different number, and close Arduino Serial Monitor before running Python. Keep `speech_pool.npz` in the same folder as `team_audio.py`.

During the 30 November rehearsal, SAVE timed out after a clean capture. We changed the Python client to wait for flash saving without changing the active serial-port settings. A fresh 144-clip test then saved all 4,608,000 bytes with CRC `56ea531e`; SAVE took about 37 seconds. Wait for the SAVE response before unplugging. The fix needs no firmware upload.

For a clean capture and SAVE:

```powershell
.\.venv\Scripts\python.exe capture_dataset.py --port COM6 --interface uart --tag clean_practice --store psram --save --show-summary
```

For the deliberate-loss experiment:

```powershell
.\.venv\Scripts\python.exe capture_dataset.py --port COM6 --interface uart --tag loss_practice --skip 10 11 200 --show-summary
```

## Submission and video

The updated submission is a **GitHub link, one PDF and a continuous 5-8 minute Google Drive video**, due Monday, 30 November 2026. The earlier ZIP and live-run instructions have been replaced.

Our [22-page report](team_04_module2_report.pdf) includes Missions 1-5 with the eight required headings, the commitment memo, data card, LLM log and team reflection. **The video link and actual unplug/replug timestamp still need to be added.** Earlier experiment logs do not replace the recording.

Start your screen/camera recording first, then run:

```powershell
.\.venv\Scripts\python.exe recording_demo.py --plan-only
.\.venv\Scripts\python.exe recording_demo.py --port COM6
```

The first command prints the plan. The second guides the board run: INFO, all 144 clips, the actual summary, SAVE, manual unplug/replug, flash dump and CRC comparison, then opening the new dataset. It saves the run's numbers but does not record the screen or camera. Rehearse it before the final take.

The live terminal uses short stage labels rather than presenter instructions. Enter advances `SESSION READY`, `STREAM READY`, `SAVE READY` and `POWER CYCLE READY`. At `RECONNECT READY`, first complete the physical unplug, five-second power-off and reconnect, then press Enter. Accept the displayed UART port or enter its new name. `SESSION COMPLETE` waits while the team explains the dataset. The speaking order is kept in the team's separate recording guide, with Priyanshi closing the demonstration.

Our speaking plan and earlier form values are in a separate PDF shared with the team. After recording, read the unplug/replug timestamp from the finished video. Set the Drive link to **Anyone with the link - Viewer** and check that it plays in a signed-out private window. Use the new run's form values from `results/video_demo_runs/TIMESTAMP/run.json` if they differ from the earlier measurements.

Submit through the [Google Form](https://forms.gle/UTSCCgQUQ5FMHdqT6) using a college Google account. Submit once per team, or edit the existing response. The form has not been submitted through this project setup.

## Team

| Member | Main responsibility |
|---|---|
| Priyanshi Gupta | Board setup, communication and transfer-rate measurements |
| Swayam Goyal | Audio streaming, sampling choices and storage |
| Yash Bhalotia | Board/Python features, implementation and timing |
| Yash Purwar | Loss checks, dataset, classifier comparison and reporting |

Our reflection is in [TEAM_REFLECTION.md](TEAM_REFLECTION.md). We used LLM assistance for code, debugging, analysis and documentation; the details and forecasts are kept in [LLM_LOG.md](LLM_LOG.md).

## Finding your way around the code

- `capture_dataset.py` and `board_link.py`: streaming, counters, labels and flash checks.
- `audio_format.py`: quantisation, packing, unpacking and SQNR.
- `features_reference.py` and `doorbell_board_starter/features.h`: Python reference and board features.
- `mission2_analysis.py`: sampling, aliasing and quantisation experiments.
- `domain_shift.py`: feature differences and classifier comparison.
- `recording_demo.py`: guided console flow for the video.
- `results/`: measurements, plots, failed trials and later checks.
- `reference/`: original starter code and comparison versions.
- `INSTRUCTOR_README.md`: the unchanged original handout; its submission instructions are superseded by the 30 November update.

The older diagnostic scripts and ZIP builder are kept with the project history, but they are not the current submission route. Assignment 1 is maintained separately.
