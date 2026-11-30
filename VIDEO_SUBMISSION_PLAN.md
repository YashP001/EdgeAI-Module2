# Assignment 2 video submission - 30 November 2026 update

Submit a GitHub repository link, one PDF, and a Google Drive video link. The original ZIP and live demonstration are superseded. Do not submit a ZIP through the new form.

## Recording requirements

Record a fresh 5-8 minute continuous take. Do not splice together the earlier experiments or use previous logs as though they are a live run. Show the physical board, terminal and the unplug/replug on camera. Every member must appear and explain one part. A webcam/phone view alongside screen capture works; if members join remotely, include their video tiles and speech in the same continuous recording.

The existing 22-page PDF contains the five mission records with eight headings each, commitment memo, LLM log, data card and team reflection. Earlier experiments remain valid historical evidence, but they do not replace the new video.

## Prepare before recording

1. Use the finished firmware already tested on ESP32-S3 N16R8. If uploading again, use OPI PSRAM, 16MB flash, Custom partitions.csv, Hardware CDC and JTAG, and CDC On Boot enabled. Do not use the default 4MB flash profile.
2. Connect only the board's COM/UART port using the known-working data cable. Close Arduino Serial Monitor. The measured port was COM6; enumerate it again.
3. Put the board/LED and terminal where the recording can see them. Set up the four speakers before pressing Record. Use college-approved recording software already available to your team; this script does not record the screen or camera.
4. Rehearse once, then record a new uninterrupted take. Hardware faults must be fixed before restarting the entire final take; do not edit out the failed portion and join clips.

```powershell
.\.venv\Scripts\python.exe board_link.py ports
.\.venv\Scripts\python.exe recording_demo.py --plan-only
.\.venv\Scripts\python.exe recording_demo.py --port COM6
```

The plan-only command is explicitly not a hardware measurement. The live command prints INFO, streams all 144 clips at speed=1, prints the actual summary before SAVE, pauses for the storage explanation, saves, prompts for physical power disconnection, verifies the flash dump against the sent bytes and actually opens the newly captured dataset. It does not create a video or verify that the four members appeared. Its new console flow has syntax/plan checks; use a practice hardware run before the final recording.

## Suggested continuous timeline (aim for about 6 minutes)

| Approximate video time | Speaker | What to show and explain |
|---|---|---|
| 00:00-00:35 | Priyanshi Gupta | Introduce all four members on camera. Show board connected and INFO: PSRAM 8388608 bytes, filesystem 10420224 bytes. Explain UART 921600 and the connection problems measured earlier. |
| 00:35-02:59 | Swayam Goyal, then Yash Bhalotia | Start all 144 clips, speed=1 (real time), 16 kHz filtered int16 S=1, store=psram. During the 144-second stream explain 4608000-byte recording, fixed scale and sampling/filter trade-offs; then explain Hann/FFT/40 log-mel features and the 20 ms frame budget. |
| 02:59-03:30 | Yash Bhalotia, then Swayam Goyal | Show actual board counters and actual average/max compute time. Expect 7201 protocol frames including END, 7199 feature windows and zero errors. Press Enter to SAVE after the summary; explain RAM versus flash. SAVE duration varies. |
| About 03:30-04:00 | Swayam Goyal | Keep camera on the board. Physically unplug ALL power, show LED off, wait five seconds, reconnect only COM/UART. Announce the event. Do not use this suggested time in the form: use the actual footage timestamp. |
| About 04:00-05:05 | Swayam Goyal, then Yash Purwar | Show INFO after reconnect: RAM recording absent. Show dump("flash"), sent-versus-flash CRC 56ea531e and exact match of all 4608000 bytes. UART readback previously took about 60 seconds. |
| About 05:05-06:15 | Yash Purwar | Open the ACTUAL dataset file printed by the script. Show shape (7199,40), 1176 valid frames per class and 143 ambiguous rows retained. Explain zero loss, sequence/CRC checks and how deliberate skips 10,11,200 were detected in the separate experiment. Briefly compare laptop/board numbers and close. |

These times are a speaking plan, not evidence that a video exists. A slower SAVE or additional explanation can move the unplug time. Keep the finished recording between 5 and 8 minutes without cuts or speed-up edits.

## After recording

1. Watch the finished video and confirm all seven required steps are visible, all four members appear/speak, and it is one continuous 5-8 minute take.
2. Read the actual unplug and reconnect times from the video player. Script console offsets are approximate and do not know the true recording start time.
3. The new run saves actual counts/timings/differences under results/video_demo_runs/TIMESTAMP/run.json. Use its form_numbers for the form. Do not silently substitute earlier timing measurements if the video shows different values. Commit the new capture and run evidence to the repository.
4. Upload to Google Drive, set General access to Anyone with the link, role Viewer, copy the link, then test playback in an incognito/private window while signed out. No Drive sharing or playback has yet been performed by this preparation.
5. Sign in to the form with your college Google account. Submit once per team; if a response already exists, edit it rather than submit again. The deadline is Monday, 30 November 2026; no time of day was specified in the supplied announcement.

Form: https://forms.gle/UTSCCgQUQ5FMHdqT6

## Remaining human evidence

The video file, Drive URL, signed-out playback check, college-account submission and actual unplug/replug video timestamp remain pending until the team records and shares the take. Earlier physical power-cycle JSON proves that an earlier test passed; it is not a newly recorded video.
