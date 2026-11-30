# Mission 2 - pre-experiment calculations and LLM forecasts

Team 4, EdgeX. These are assistant calculations/forecasts recorded before the sampling, SQNR, storage-limit and flash persistence experiments. Student predictions and role assignments must be genuine team entries.

## Calculated recording sizes

144 one-second clips at 16000 Hz contain 2304000 samples. Float32 requires 9216000 bytes, int16 4608000 bytes, and int8 2304000 bytes. At 8000 Hz, int16 requires 2304000 bytes and int8 1152000 bytes. These sizes exclude packet headers because the board stores only sample payloads.

## Forecasts to test

- Enabling OPI PSRAM should expose about 8 MiB. This forecast was checked first: INFO reported 8388608 bytes, with 8350496 free, after the team's OPI upload.
- A 144-second 16 kHz int16 recording should fit in PSRAM, but not the currently reported 1441792-byte filesystem. It should fit after the prepared 16 MiB custom layout provides a 10420224-byte LittleFS partition (usable capacity will be measured).
- Internal SRAM will hold roughly 6-7 seconds of 16 kHz int16 once receive and processing buffers are allocated. The exact limit depends on free contiguous memory and must be measured.
- For a tone in the generator's 5600-7400 Hz whine range, direct 8 kHz sampling should place its alias between 600 and 2400 Hz. The actual team tone will be estimated from spectra. Filtering before downsampling should suppress that alias; provisional guess: at least 20 dB peak reduction, subject to noise and filter-edge effects.
- Int16 scale 1 should give substantially higher SQNR than int8 scale 1. Provisional ranges: word 75-90 dB versus 25-45 dB; silence 60-75 dB versus 10-25 dB. These guesses are not measurements.
- Reducing the int8 scale from 1 to 0.5 should improve unclipped quiet-signal SQNR by roughly 6 dB, but any clipping of loud speech can reduce its SQNR. Scale selection cannot rely on knowing a future clip's peak.
- PSRAM is volatile and should lose the stored recording after unplugging. A completed and verified LittleFS SAVE should survive unplugging; post-power-cycle dump length and CRC must prove it.

## Sources and code assistance

The assignment README supplies the quantisation and aliasing formulas. The installed Arduino ESP32 3.3.5 board definitions provide OPI PSRAM and Custom partition options. Espressif documents R8 as OPI PSRAM and supports a sketch-local partitions.csv:
- https://docs.espressif.com/projects/arduino-esp32/en/latest/guides/tools_menu.html#embedded-psram
- https://docs.espressif.com/projects/arduino-esp32/en/latest/tutorials/partition_table.html

The assistant prepared the SAVE implementation and partition layout; they require review, compilation and actual board verification. A successful compile is not proof of flash persistence, and no power-cycle test has yet been completed.
