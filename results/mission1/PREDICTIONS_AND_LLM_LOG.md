# Mission 1: predictions recorded before streaming measurements

Team: 4 - EdgeX. These are LLM predictions and calculated bounds, not student observations or hardware measurements. The team should add its own predictions and role assignments before running its experiments.

## Calculated requirements

At 16 kHz: float32 = 64000 payload B/s, int16 = 32000 payload B/s, int8 = 16000 payload B/s.
At 8 kHz: int16 = 16000 payload B/s, int8 = 8000 payload B/s.
8N1 UART ceilings before protocol overhead: 115200 baud = 11520 wire B/s; 921600 baud = 92160 wire B/s; 2000000 baud = 200000 wire B/s.
Each audio packet adds 13 bytes. With 320 samples/packet, predicted UART payload ceilings are baud/10 * (320 * bytes_per_sample)/(320 * bytes_per_sample + 13). The final END packet adds another 13 bytes per stream.

## Testable numerical forecasts

- UART payload throughput: approximately 85-98 percent of the calculated packet-adjusted ceiling for 320-sample packets. Host scheduling and the starter receiver can reduce it further.
- Native USB payload throughput: provisional guess 100000-500000 B/s with 320-sample packets. This is a software/driver guess, not a hardware specification or guaranteed rate.
- Changing the host's selected baud on native USB should not produce the proportional throughput changes expected on the COM/UART bridge.
- At 115200 UART, none of the 16 kHz formats nor 8 kHz int16 will sustain real time; 8 kHz int8 may do so. At the two higher UART rates, all five requested combinations should fit the wire budget, subject to actual loss/receiver measurements.
- Eight-sample packets will be less efficient than larger packets: for int16 the payload fractions are 16/29, 128/141, 640/653 and 2048/2061 for packet sizes 8, 64, 320 and 1024. Larger packets should improve throughput, but may increase latency and buffering demands.

## Feature return rate (calculation, not yet enabled or measured)

A feature frame has 13 wire header/CRC bytes, 8 bytes for first_sample and compute_us, and 4 bytes per output value.
40 log-mel values at a 20 ms hop: approximately 50 * (13+8+160) = 9050 wire B/s (8000 B/s feature values only).
40 log-mel values at a 10 ms hop: approximately 18100 wire B/s.
13 MFCCs at a 10 ms hop: approximately 100 * (13+8+52) = 7300 wire B/s (5200 B/s feature values only).
Whole-frame edge effects affect finite recordings. UART transmit and receive are separate directions; do not simply add both rates and compare that sum with a one-direction capacity.

## Source and prediction context

The instructor README specifies 8N1 UART accounting and the wire format. The starter source implements the baud change only on Serial0 (UART). Espressif documents the native USB Serial/JTAG CDC-ACM connection and contrasts its buffering with an external USB-UART bridge:
https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/usb-serial-jtag-console.html

Actual throughput depends on this board, firmware, driver, cable and host. The measurements, rather than the forecasts, determine the result.
