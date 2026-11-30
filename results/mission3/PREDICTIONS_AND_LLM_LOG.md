# Mission 3 predictions and LLM assistance

Saved before the first board feature timing trial. These are the assistant's predictions, not invented student predictions. Team members must add their own expectations and reflections.

Question: How long might a 512-point FFT take on an ESP32-S3 at 240 MHz?

LLM answer: A suitably optimised FFT can be well below one millisecond. Espressif's current benchmark lists 44594 cycles for its S3 optimised 512-point complex radix-2 float FFT, about 186 microseconds at 240 MHz. That is a library FFT benchmark, not the complete feature pipeline or a guarantee for our code. A portable implementation may be slower. Prediction for our planned portable radix-2 FFT plus 40-band features: 0.3-3 milliseconds per frame. Measure instead of assuming.

Source checked before measurement: [Espressif DSP benchmarks](https://docs.espressif.com/projects/esp-dsp/en/latest/esp32/esp-dsp-benchmarks.html). Cycle conversion: cycles / 240 gives microseconds.

The starter's DFT has 257 bins times 512 input points, calling both sinf and cosf per point: 263168 transcendental calls per frame. Prediction: it may exceed a 20 ms hop budget and cause lag or receive-buffer loss. Portable radix-2 has nine stages with 256 butterflies each (2304 butterflies), and should be much faster with precomputed twiddles. The actual time, worst numeric difference and receive counts must be recorded before claiming success.

Predicted complete-frame counts: 10 s at 16 kHz, win 480, hop 320 gives 499; win 400/hop 160 gives 998. At 40 values the wire feature frame is 181 bytes including header, metadata and CRC, or about 9050 bytes/s with 20 ms hop and 18100 bytes/s with 10 ms hop. Thirteen MFCC values give 73 bytes/frame, about 7300 bytes/s at 10 ms hop. Finite ten-second sessions have one or two fewer frames than the asymptotic rate.

AI assistance: NumPy recipe implementation, experiment harness and explanations. No ESP-DSP library timing is presented as a measurement of this board. No fabricated student roles or predictions.

## Mission 3 prediction correction and first measured result

The initial operation-count forecast used 512 nonzero input samples, but the actual starter loop runs over win=480. Its count is 257*480*2 = 246720 sinf/cosf calls per default frame, not 263168. The board measured a median of 1855593.5 microseconds per frame, far slower than the tentative expectation; the ten-second host trial returned only 16 of 499 feature frames and no final summary before timeout. Preserve this failed result; it is not evidence of loss-free accuracy.

The portable radix-2 version subsequently returned all 499 default frames without transport loss, averaging 1624 microseconds, max 2574, and max same-input NumPy difference 0.0001002. Alternate 400/160 log-mel and 13-MFCC trials also returned all 998 expected frames with no transport errors, and worst difference below 0.000147. Full corpus and second-port checks remain separate work.
