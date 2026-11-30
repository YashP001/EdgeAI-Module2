"""Build Mission 2's eight-heading working record from measured artifacts."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results/mission2'


def main():
    quality=json.loads((OUT/'sampling_quantisation.json').read_text())
    memory=json.loads(sorted(OUT.glob('capacity_*/capacity.json'))[-1].read_text())
    storage=json.loads((OUT/'storage_20261120_000313/manifest.json').read_text())
    assert all(c.get('recording_crc_verified',c.get('verified',False)) for c in memory['captures'].values()) and len(memory['captures'])==2
    assert storage['power_cycle_verified']
    alias=quality['aliasing']
    examples=quality['representative_clips']
    if memory.get('completed'):
        capacity_result=(f"Latest complete capacity test passed through {memory.get('port','the recorded port')}: "
                         f"{memory['whole_second_allocation_limits']['sram']} seconds SRAM and "
                         f"{memory['whole_second_allocation_limits']['psram']} seconds PSRAM were fully recorded, CRC checked and read back byte for byte. "
                         "The next whole-second allocation for each memory was refused. Earlier native USB raw and bounded dumps failed and remain in the evidence. "
                         "The working readback uses UART and bounded ranges with block and whole-recording CRCs. "
                         "Pacing and actual wall times are recorded per capture; logical audio duration is independent of transfer speed.")
    else:
        capacity_result=(f"SRAM: {memory['whole_second_allocation_limits']['sram']} seconds accepted and read back; next second refused. "
                         f"PSRAM: {memory['whole_second_allocation_limits']['psram']} seconds accepted and CRC verified, next second refused, "
                         "but native USB raw dump failed (8047693/8256000 bytes initially; 8252922/8256000 on retest). "
                         "Exact maximum-PSRAM readback is not verified in this artifact. "
                         "Reopening the port found no RAM recording; that alone does not distinguish an earlier reset from port-control reset. "
                         "The complete 144-second recording has independent successful byte readback and physical-cycle proof.")
    table='\n'.join(f'| {r["label"]} | {r["fmt"]} | {r["scale"]:g} | {r["sqnr_db"]:.3f} | {r["clipped_samples"]} |' for r in examples)
    text=f'''# Mission 2 working record — Team 4, EdgeX

## 1. Aim
Choose an audio representation and prove that the complete recording can be received, held in memory, saved and recovered after loss of power.

## 2. Background
The Nyquist limit at 8 kHz is 4 kHz. Frequencies above it fold into the sampled band unless removed before downsampling. Quantisation rounds x/S times Q, clips to the signed integer range, and reconstructs q*S/Q. SQNR is 10 log10(mean(x²)/mean((x-xhat)²)); it measures quantisation error relative to the original clip, including its background noise, not speech recognition quality.

## 3. Prediction
See PREDICTIONS_AND_LLM_LOG.md, recorded before the experiments. These were assistant forecasts: an 8 MiB PSRAM, insufficient default filesystem, a 600–2400 Hz alias, filter suppression of at least 20 dB, substantially better int16 SQNR, an approximately 6 dB improvement when halving an unclipped int8 scale, and volatile RAM versus persistent flash. Team-reported expectations, roles and joint reflection are separately recorded in TEAM_REFLECTION.md.

## 4. Method
Use only unmodified Team 4 audio. audio_format.py implements quantise/pack/unpack. mission2_analysis.py checks all 144 clips at filtered 8/16 kHz in int16 S=1 and int8 S=1, 0.5 and 0.25, giving 1152 rows; its packed bytes agree with the previous independent packer. Silence clip 120 is transformed using a Hann window and coherent-gain-normalised one-sided amplitude spectra. The source peak is estimated by interpolation of 1 Hz FFT bins.

memory_capacity.py binary-searches whole-second allocations at 16 kHz int16 with the standard feature buffers configured but feature computation disabled, repeats accepted/refused boundary requests, then streams complete boundary recordings at speed=1. Requests beyond the 144-second corpus repeat the same team's clips explicitly for memory stress testing. This is whole-second capacity in the measured firmware/heap state, not an exact byte maximum or a guarantee under another configuration. Every full recording is checked for packet/sample counts and CRC. Raw dumps are separately checked for exact equality and failures are retained. It never calls SAVE.

storage_check.py received all 144 clips, checked RAM, saved to LittleFS, verified flash, and—after the team physically unplugged/replugged the board—checked flash again and confirmed RAM was empty.

## 5. Observations
Silence's source peak: {alias['source_peak_hz']:.3f} Hz. Predicted alias |8000 − f|: {alias['expected_alias_hz']:.3f} Hz; measured 8 kHz peak bin: {alias['measured_alias_bin_hz']:g} Hz. The unfiltered peak was {alias['unfiltered_peak_dbfs']:.3f} dBFS; the same bin after filtering was {alias['filtered_same_bin_dbfs']:.3f} dBFS, a {alias['attenuation_db']:.3f} dB reduction. This bin comparison includes the residual noise floor, not a pure filter transfer-function measurement.

Representative measurements at filtered 16 kHz (word clip 0 and silence clip 120):

| Class | Format | Scale | SQNR dB | Clipped samples |
|---|---|---:|---:|---:|
{table}

All-clip results and clipping counts: quantisation.csv; aggregate ranges: sampling_quantisation.json. Reducing the scale can help quiet clips while clipping louder speech; the example word's S=0.25 has 476 clipped samples.

{capacity_result} Post-capacity flash CRC and byte readback are separately recorded in post_capacity_flash_check.json; that check is not itself another physical power cycle.

Actual enabled PSRAM is 8388608 bytes. The custom LittleFS partition reports 10420224 bytes; the full 144-second payload occupies 4608000 bytes (2304000 samples), with filesystem usage 4628480 bytes after SAVE. Free filesystem space then is 5791744 bytes. SAVE took {storage['save_response']['us']/1e6:.6f} s. Full streaming took {storage['stream_wall_seconds']:.6f} s. All 7200 data packets plus END were valid, all error counters zero. CRC before and after the physical power cycle: {storage['crc_hex']}. Flash retained every byte; RAM recording length after power cycle was zero.

Tools: ESP32S3 Dev Module, Hardware CDC and JTAG, USB CDC On Boot enabled, OPI PSRAM, Flash Size 16MB (128Mb), Custom partition scheme using sketch-local partitions.csv, native USB COM5. Arduino ESP32 package 3.3.5. Two 3 MiB application slots plus a 10420224-byte LittleFS data partition end exactly at 16 MiB. See MISSION2_UPLOAD_STEPS.md and compile/upload evidence.

What broke: the first manual memory upload had a 4 MiB flash boot configuration and boot-looped with an explicit partition-overflow error. Uploading the verified 16 MiB build fixed it. Repeated failed allocation paths in the starter leaked temporary frame buffers; these paths now release them before returning. A one-sample allocation probe was intermittently incomplete, so the later probes use paced 0.25-second Team 4 audio and preserve failed outcomes. Long raw PSRAM readback remained incomplete despite cooperative yielding and a larger Windows receive queue. The maximum allocation and successful full recording CRC are distinct from that failed raw readback. Early capacity trials used the starter feature buffers; the later retest used the FFT firmware with computation disabled, giving the same whole-second limits. Compile/upload logs and allocation trials document these changes.

## 6. Analysis
Choose filtered 16 kHz, int16, scale 1 for the subsequent missions. It retains frequencies below 8 kHz and avoids the tested aliasing at 8 kHz. It uses 32000 payload bytes/s, twice int8 bandwidth, but avoids the tested coarse quantisation and small-scale clipping and fits the measured memories. Scale 1 is fixed before receiving audio and follows the generator's [-1,1] contract; no future-clip peak is used to choose it. Mission 5 must still test recognition impact before the final shipping commitment.

Filtering must happen before decimation because the sampled alias is already inside the speech band; filtering afterwards cannot distinguish it from legitimate content there. Both 8 kHz and 16 kHz need a front-end anti-alias filter; the 6.6 kHz whine lies below 16 kHz's Nyquist limit and remains there legitimately.

The observed SRAM limit differs from the 6–7 second forecast only within its stated range; PSRAM comfortably holds the complete corpus. Flash partition capacity, PSRAM capacity and physical flash chip size are separate quantities. Successful SAVE and exact readback alone do not prove power persistence; the physical-cycle check provides that evidence. SAVE is verified after completion, but direct writes are not atomic if power fails during SAVE.

## 7. What we learnt
Discussion points supported by the experiments: aliasing depends on sampling rate; smaller quantisation scale trades resolution for clipping risk; contiguous memory and firmware overhead limit allocations; flash and PSRAM have different persistence; Tools settings must match the physical module. The team's supplied joint reflection and responsibility record are in TEAM_REFLECTION.md; these discussion points are not invented individual quotations.

## 8. LLM log
The assistant supplied NumPy quantisation/spectral analysis, experiment harnesses, the SAVE implementation, allocation-error cleanup, partition layout and working record. It diagnosed the measured boot error and ran compile/upload and board checks. The team changed physical cables/settings and reported the power cycle. PREDICTIONS_AND_LLM_LOG.md distinguishes forecasts from measurements. No hardware result, student role or personal reflection has been invented.

Evidence: sampling_quantisation.json, quantisation.csv, aliasing_spectra.png, quantisation_sqnr.png, {memory_path()}, storage_20261120_000313/manifest.json, upload_allocation_cleanup.log and MISSION2_UPLOAD_STEPS.md. This working record still needs integration into the final PDF.
'''
    (OUT/'MISSION2_WORKING_RECORD.md').write_text(text, encoding='utf-8')
    print('Mission 2 working record generated from measured artifacts, preserving failure history.')


def memory_path():
    return str(sorted(OUT.glob('capacity_*/capacity.json'))[-1].relative_to(OUT))


if __name__=='__main__':
    main()
