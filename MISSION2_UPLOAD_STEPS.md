# Mission 2 - memory and SAVE firmware upload

The updated firmware is uploaded and responding. Measured memory: 8388608 PSRAM bytes and 10420224 filesystem bytes. A 144-second, 16 kHz int16 recording requires 4608000 bytes and fits both. The earlier default filesystem had only 1441792 bytes.

## Prepared changes

- `doorbell_board_starter/partitions.csv`: NVS/OTA metadata, two 3 MiB application slots and a 10420224-byte data partition labelled `spiffs`. The Arduino LittleFS library uses that label by default; the filesystem stored there is LittleFS.
- `cmdSave()` in the sketch: checks for mounted filesystem and nonempty RAM recording; writes the recording in chunks; closes and reopens the file; verifies length and CRC; reports OK only after verification.
- Original sketch and slow feature implementation preserved in `reference/` and in the original ZIP. Feature maths, wire format, team_audio.py and speech_pool.npz were not changed.

The layout's data partition ends at 0x1000000, exactly 16 MiB. Its actual usable LittleFS size must be checked with INFO after upload. The recording format is a test candidate; final sampling/format/scale choices still require the Mission 2 quality experiments and Mission 5 comparison.

## Arduino IDE steps

1. Reopen the updated `doorbell_board_starter/doorbell_board_starter.ino` from this project folder so the edited SAVE function and adjacent partitions.csv are used.
2. Board: ESP32S3 Dev Module.
3. USB Mode: Hardware CDC and JTAG.
4. USB CDC On Boot: Enabled.
5. PSRAM: OPI PSRAM.
6. Flash Size: 16MB (128Mb).
7. Partition Scheme: Custom. The provided partitions.csv is in the sketch directory; do not choose a FATFS layout for this LittleFS recording.
8. Select the verified native USB port (currently COM5) and upload.
9. Close Serial Monitor and report that the memory/SAVE upload finished.

Leave Erase All Flash Before Sketch Upload at its default Disabled. This new partition layout changes the filesystem location; the starter's existing LittleFS.begin(true) initialises it if it is not already mountable. Old and new filesystem contents should not be assumed interchangeable. Assignment audio has now been saved and read back successfully.

## What will be verified next

PING, INFO, a three-second PSRAM stream, sample/packet counts, CRCs, SAVE and exact flash readback have passed on hardware. Evidence: results/mission2/storage_20261120_000114/manifest.json. The full 144-clip test also passed, followed by the team's physical unplug/replug and successful verification: all 4608000 flash bytes matched the original recording (CRC 56ea531e), while the RAM recording was cleared. Evidence: results/mission2/storage_20261120_000313/manifest.json. Sampling/quantisation and capacity experiments remain separate Mission 2 work.

## Upload failure found and fixed

The first manual memory upload boot-looped: the ROM reported that partition 3 exceeded a 0x400000-byte flash configuration. The physical chip is 16 MiB, but that upload used a 4 MiB boot configuration. The prepared 16 MiB bootloader was inspected and the complete correct build uploaded with Arduino CLI, with verification. PING and INFO then passed. Keep Flash Size set to 16MB (128Mb) for future uploads; the partition CSV alone does not set the bootloader flash size. Raw evidence: results/mission2/post_upload_serial_diagnostic.json, upload_16m_profile.log and verified_memory_16m_profile.json.
