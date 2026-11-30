# Mission 2: physical power-cycle demonstration

Wait until the capture command reports `CAPTURE_SAVE_PASS`. Do not disconnect during recording, SAVE or readback.

1. Close Arduino Serial Monitor.
2. Unplug **every** USB cable powering the board. Confirm its power LED goes off.
3. Wait five seconds, then connect only the native USB cable used for COM5. The power LED should come back on.
4. Tell the assistant the unplug/replug is complete. If doing this yourself, find the latest successful full-recording manifest under `results/mission2/storage_*/manifest.json`.
5. Run the following with that manifest's actual path, from this project directory:

```powershell
.\.venv\Scripts\python.exe storage_check.py verify --manifest results/mission2/storage_TIMESTAMP/manifest.json --port COM5 --confirm-power-cycle
```

Use `--confirm-power-cycle` only after a real power disconnection. If Windows assigns a different COM number, use that port instead.

A successful check reports `POWER_CYCLE_PASS`: the board's RAM recording is empty, but its flash recording has the expected length and CRC and matches every byte sent from the laptop. The manifest records the actual post-reconnection results. A reset or a successful SAVE alone is not evidence of unplug/replug persistence.

The full test uses all 144 Team 4 clips, 16 kHz int16 with scale 1, 320 samples per packet and real-time pacing. It tests audio storage with feature extraction disabled. Feature correctness, feature timing and the labelled feature dataset are separate mission work.
