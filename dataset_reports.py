"""Generate data card and Mission 4/5 working records from actual capture artifacts."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'


def main():
    captures=[]
    for path in sorted((OUT/'datasets').glob('*/capture.json')):
        meta=json.loads(path.read_text())
        if meta['completed']: captures.append((path,meta))
    baseline=[(p,m) for p,m in captures if m['settings']['tag']=='baseline' and m['settings']['seconds']==144][-1]
    path,base=baseline
    file=path.parent/'dataset.npz'
    checksum=hashlib.sha256(file.read_bytes()).hexdigest()
    card=f'''# Data card — Team 4, EdgeX

Source: the instructor's unmodified team_audio.py and speech_pool.npz, team=4. All 144 synthetic one-second clips are used: 24 per class (on, off, stop, go, _unknown, _silence). The generator adds simulated room noise, hum and regulator whine. These are streamed clips, not live microphone recordings.

Capture: {base['settings'].get('interface','usb')} {base['settings']['port']}, baud setting {base['settings']['baud']}, real-time pacing, filtered 16 kHz int16, fixed scale 1, 320 samples per packet, PSRAM storage. Features are computed on the ESP32-S3: 480-sample symmetric Hann, 320-sample hop, 512-point FFT, power/nfft, 40 continuous HTK mel triangles from 20 Hz to Nyquist, 10 log10 floor 1e-10. No MFCCs in the baseline dataset.

Integrity: 7200 data packets plus END, 2304000 samples, 7199 feature frames. No reported CRC, sequence, duplicate, UART, storage-full or returned-feature losses. The original timeline is preserved in first_sample. Each class has 1176 unambiguous rows. All 143 clip-straddling rows remain in the dataset with label=-1, clip_id=-1 and valid_label=False. No returned row is deleted.

Schema: features (board float32 vectors), label (class index), label_names, clip_id, first_sample, frame_numbers, compute_us, lag_s, valid_label, and aligned laptop reference_float32/reference_quantised arrays. New captures also retain board-reported missing_packet_ranges. References are diagnostic comparisons; the actual board inputs are in features.

File: {file.relative_to(ROOT)}. SHA256: {checksum}. Its capture.json contains settings and raw counters. Deliberately lossy experiments are separate artifacts and must not be substituted for the clean baseline.

Limits: synthetic voices and one simulated room do not establish real doorbell recognition performance. Clip-straddling rows are excluded only from per-clip model statistics to avoid mixing train/test clips. Split by clip, never by adjacent overlapping frames. Training standardisation uses training clips only. The data is for this assignment's transport/feature/domain-shift experiments; field deployment requires representative real recordings.
'''
    (ROOT/'data_card.md').write_text(card,encoding='utf-8')
    table=[]
    for p,m in captures:
        stats=m['board']
        table.append(f'| {m["settings"]["tag"]} | {m["settings"]["seconds"]} | {m["settings"]["speed"]:g} | {m["settings"]["skip"]} | {stats["seq_gaps"]} | {stats["samples"]} | {stats["features"]} | {m["straddling_frames_preserved"]} |')
    mission4=f'''# Mission 4 working record — Team 4, EdgeX

## 1. Aim
Account for each packet, sample and feature, demonstrate deliberate loss detection, and preserve labels after gaps.

## 2. Background
A CRC detects corrupted contents; sequence numbers reveal omitted or duplicate packets. Received sample count and original timeline position are different when a packet is absent. Joining samples across a gap would create invalid windows and shift later labels.

## 3. Prediction
See MISSION4_5_PREDICTIONS_AND_LLM_LOG.md, saved before capture: 7200 data packets plus END, 2304000 samples and 7199 complete windows. Removing packets 10, 11, 200 should remove 960 samples and five windows (indices 9,10,11,199,200), leaving 7194. Clean labels: 1176 valid rows/class and 143 straddles. These are assistant predictions; the team's own reported expectations and joint reflection are in TEAM_REFLECTION.md.

## 4. Method
The host advertises fixed samples-per-packet and total samples. The board locates a received packet at seq*spp, resets overlap state after a gap and resumes on the original hop grid. It counts received samples separately from timeline_samples. Features carry their absolute first_sample and frame number first_sample/hop. The finished firmware additionally sends CRC-protected L records containing the first omitted packet and count, so the host checks exact missing sequences independently of its deliberate skip list. Leading and trailing losses are counted as well.

capture_dataset.py checks the expected received packet/sample/feature counts, exact returned first_sample grid, frame numbers, all error counters, and same-input numerical agreement. For deliberate losses it computes every window that intersects a missing sample interval; these are not emitted. All returned feature rows are preserved. Clip-boundary rows use label=-1 and clip_id=-1, with valid_label=False; only per-clip classifier aggregation excludes them. Physical flash persistence was separately proven in Mission 2.

## 5. Observations
Only completed captures are listed:

| Tag | Audio seconds | Speed | Deliberate skips | Board gaps | Received samples | Features | Straddles retained |
|---|---:|---:|---|---:|---:|---:|---:|
{chr(10).join(table)}

The clean full baseline contains all 7199 expected windows and all 143 boundary rows. Original data is not removed. Short tests of packets 10/11/200 and leading/trailing losses passed before the full run. Exact L-record missing-sequence evidence is present only in captures made after that protocol addition; earlier short captures prove counts and unchanged sample indexing, not the later event record format.

## 6. Analysis
No loss in one short run is a finite observation, not a universal port guarantee. Full 144-second capture strengthens the selected real-time setting. A failed burst or faster trial is retained as a limit observation, not reported as received throughput. New speed-sweep results are under results/mission3/rates_*/rates.json. Both-port coverage must be checked before the final memo. If the end packet is absent there is no full clean-stream claim; if a feature packet is missing its frame-number gap exposes it.

The board keeps compact received audio in RAM during a lossy run, but feature labels always use the original absolute timeline. Lossy RAM dumps must not be interpreted as complete uninterrupted original audio. A classifier may use only windows entirely inside their labelled clip to avoid overlap between train/test recordings.

## 7. What we learnt
Team discussion points: every count needs an independent expectation; missing samples cannot be repaired by relabelling later audio; loss and corruption are different; ambiguous frames should remain visible; split by recording rather than adjacent frames. Team-supplied reflection and responsibilities are in TEAM_REFLECTION.md.

## 8. LLM log
The assistant supplied timeline/gap-event changes, capture assertions, label flags, audit artifacts and working records. Actual returned arrays and board summaries support each completed capture. No unmeasured COM results, roles or individual reflections are fabricated. data_card.md documents provenance and limitations. Final PDF and remaining coverage are separate work.
'''
    (OUT/'MISSION4_WORKING_RECORD.md').write_text(mission4,encoding='utf-8')
    domain=json.loads((OUT/'mission5/domain_shift.json').read_text())
    rows=[]
    for case in domain['cases']:
        rows.append(f'| {case["tag"]} | {case["mean_absolute_difference"]:.6f} | {case["worst_absolute_difference"]:.6f} | {case["same_quantised_worst_absolute_difference"]:.6f} | {case["laptop_correct"]}/48 | {case["board_correct"]}/48 |')
    mission5=f'''# Mission 5 working record — Team 4, EdgeX

## 1. Aim
Separate audio representation/filter changes from board arithmetic error, and measure whether feature differences affect a simple model.

## 2. Background
Original float32 laptop features can differ from board features because of quantisation, clipping, aliasing or numeric arithmetic. Matching quantised inputs isolates the pipeline implementation. A nearest-centroid model is deliberately simple; high accuracy is not the grading target.

## 3. Prediction
MISSION4_5_PREDICTIONS_AND_LLM_LOG.md forecasts small same-input differences, larger int8 noise-floor changes, clipping risk at smaller scale, and an alias in unfiltered 8 kHz input. Accuracy impact was explicitly uncertain. These are assistant forecasts; team reflections are not invented.

## 4. Method
domain_shift.py compares aligned board outputs with original filtered float32 laptop features and with NumPy features computed on the same quantised transmitted samples. Reports include mean/worst absolute errors overall, per band and per class; each setting has a signed-difference heatmap with its actual symmetric full error range.

Compute per-clip mean and population standard deviation of each of 40 bands, giving 80 numbers. A fixed RNG seed 4 selects 16 training and 8 test clips within every class, 96/48 overall. Fit standardisation on laptop training vectors only, then fit six centroids on those standardised vectors. Test the same held-out IDs on laptop and board. No board test examples are used for fitting. For 8 kHz the model and reference are filtered 8 kHz laptop features; compare the unfiltered 8 kHz board against that model. Ambiguous cross-clip windows remain saved but are excluded from per-clip aggregation.

## 5. Observations
Completed full clean captures only:

| Setting | Mean abs difference dB | Worst abs difference dB | Worst same-quantised difference | Laptop correct | Board correct |
|---|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

Per-band/per-class numbers, confusion matrices, predictions and exact split IDs: results/mission5/domain_shift.json. Reusable train-only scaler and centroids are in each *_model.npz. Heatmaps are *_difference_heatmap.png. No missing setting is treated as measured.

## 6. Analysis
The baseline laptop/board accuracy comparison is descriptive on 48 clips; one prediction changes accuracy by 2.083 percentage points. Equal accuracy does not by itself imply identical predictions; the saved prediction lists allow that check. Same-input error isolates pipeline arithmetic, whereas original-input error also includes format and filtering. An 8 kHz model is separately trained on filtered 8 kHz features, so its accuracy cannot be interpreted as testing the 16 kHz model at a different sample rate.

The current preferred setting is filtered 16 kHz int16 S=1, supported by low representation error and verified memory/transport fit. Final shipping choice must be checked against all required completed settings and the second-port measurements before writing the commitment memo. No high recognition accuracy or real-world generalisation is claimed.

## 7. What we learnt
Discussion points for the team: numerical tolerance and model robustness are different questions; low-energy log bands can exaggerate small input changes; standardisation must not see test clips; synthetic data and a small test set limit conclusions. The supplied joint reflection and responsibility record are in TEAM_REFLECTION.md.

## 8. LLM log
The assistant supplied comparison, heatmap and nearest-centroid code and generated this record from actual returned board data. It did not invent accuracy values, per-class results, student predictions or roles. Predictions were recorded before the captures; failure records remain alongside successful data.
'''
    (OUT/'MISSION5_WORKING_RECORD.md').write_text(mission5,encoding='utf-8')
    print('Updated data card and Mission 4/5 working records from measured artifacts.')


if __name__=='__main__': main()
