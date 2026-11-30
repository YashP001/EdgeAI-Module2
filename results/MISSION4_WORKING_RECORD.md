# Mission 4 working record — Team 4, EdgeX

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
| 8k_unfiltered | 144 | 2 | [] | 0 | 1152000 | 7199 | 143 |
| baseline | 144 | 1 | [] | 0 | 2304000 | 7199 | 143 |
| baseline | 144 | 1 | [] | 0 | 2304000 | 7199 | 143 |
| full_deliberate_loss | 144 | 1 | [10, 11, 200] | 3 | 2303040 | 7194 | 142 |
| int8_scale1 | 144 | 2 | [] | 0 | 2304000 | 7199 | 143 |
| int8_scale_half | 144 | 2 | [] | 0 | 2304000 | 7199 | 143 |
| loss_edges | 6 | 1 | [0, 299] | 2 | 95360 | 297 | 5 |
| loss_smoke | 6 | 1 | [10, 11, 200] | 3 | 95040 | 294 | 4 |
| uart_gap_smoke | 6 | 1 | [10, 11, 200] | 3 | 95040 | 294 | 4 |

The clean full baseline contains all 7199 expected windows and all 143 boundary rows. Original data is not removed. Short tests of packets 10/11/200 and leading/trailing losses passed before the full run. Exact L-record missing-sequence evidence is present only in captures made after that protocol addition; earlier short captures prove counts and unchanged sample indexing, not the later event record format.

## 6. Analysis
No loss in one short run is a finite observation, not a universal port guarantee. Full 144-second capture strengthens the selected real-time setting. A failed burst or faster trial is retained as a limit observation, not reported as received throughput. New speed-sweep results are under results/mission3/rates_*/rates.json. Both-port measurements and their finite-trial limits are recorded in Mission 3. If the end packet is absent there is no full clean-stream claim; if a feature packet is missing its frame-number gap exposes it.

The board keeps compact received audio in RAM during a lossy run, but feature labels always use the original absolute timeline. Lossy RAM dumps must not be interpreted as complete uninterrupted original audio. A classifier may use only windows entirely inside their labelled clip to avoid overlap between train/test recordings.

## 7. What we learnt
Team discussion points: every count needs an independent expectation; missing samples cannot be repaired by relabelling later audio; loss and corruption are different; ambiguous frames should remain visible; split by recording rather than adjacent frames. Team-supplied reflection and responsibilities are in TEAM_REFLECTION.md.

## 8. LLM log
The assistant supplied timeline/gap-event changes, capture assertions, label flags, audit artifacts and working records. Actual returned arrays and board summaries support each completed capture. No unmeasured COM results, roles or individual reflections are fabricated. data_card.md documents provenance and limitations. Final PDF and remaining coverage are separate work.
