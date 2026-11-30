"""Summarise measured feature trials; explicitly retain pending port coverage."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results/mission3'


def main():
    rows=[]
    for path in sorted(OUT.glob('*/trial.json')):
        trial=json.loads(path.read_text())
        if trial['settings']['seconds']!=10: continue
        summary=trial['board'] or {}
        rows.append(f'| {trial["settings"]["tag"]} | {len(trial.get("compute_us_percentiles",[])) and trial["compute_us_percentiles"][1]} | {summary.get("avg_us","no summary")} | {summary.get("max_us","no summary")} | {trial["expected_features"]-trial["lost_features"]}/{trial["expected_features"]} | {trial["zero_transport_loss"]} | {trial.get("max_abs_difference","n/a")} |')
    table='\n'.join(rows)
    tags={json.loads(p.read_text())['settings']['tag'] for p in OUT.glob('*/trial.json')}
    missing_trials=sorted({'starter_usb','starter_uart','fft_usb','fft_uart'}-tags)
    rates=[]
    for path in sorted(OUT.glob('rates_*/rates.json')):
        result=json.loads(path.read_text())
        if result['complete']:
            rates.append(f'- {result["settings"]["interface"]}, baud {result["settings"]["baud"]}: {result["fastest_tested_zero_loss"]}. Evidence: {path.relative_to(ROOT)}. Short finite grid only.')
    measured_interfaces={json.loads(p.read_text())['settings']['interface'] for p in OUT.glob('rates_*/rates.json') if json.loads(p.read_text()).get('complete')}
    pending=[]
    if missing_trials: pending.append('Feature trial tags not yet measured: '+', '.join(missing_trials))
    if measured_interfaces!={'usb','uart'}: pending.append('Both-port speed coverage remains incomplete')
    coverage='; '.join(pending) if pending else 'Both starter/FFT port comparisons and both finite-grid speed sweeps have measured artifacts. USB sweep predates the later transmit-queue change; UART is measured on the final firmware. These finite trials do not establish a universal maximum.'
    text=f'''# Mission 3 working record — Team 4, EdgeX

## 1. Aim
Compute the exact specified features on the board, validate against NumPy, and fit the processing into the frame-arrival budget.

## 2. Background
Frame whole windows; apply the symmetric Hann window; zero-pad; compute FFT magnitude squared divided by nfft; sum continuous HTK mel triangles from 20 Hz to Nyquist; apply 10 log10 with a 1e-10 floor; optionally apply the orthonormal DCT-II. No centring, reflection padding, Slaney normalisation or magnitude-only spectrum is used. A default window is 480 samples, hop 320, nfft 512, mels 40, fs 16000.

## 3. Prediction
PREDICTIONS_AND_LLM_LOG.md was saved before board feature measurements. The cited Espressif library benchmark suggested a standalone optimised FFT around 186 microseconds at 240 MHz, explicitly not a full-pipeline promise. Our portable FFT plus features forecast was 0.3–3 ms/frame. The starter was expected to risk the 20 ms budget; it was much slower than expected. The initial trigonometric call estimate was corrected transparently: the starter uses 480 nonzero samples, giving 246720 sinf/cosf calls per default frame. The team's reported expectations, roles and reflection are in TEAM_REFLECTION.md.

## 4. Method
features_reference.py follows the handout recipe in float64. feature_trial.py sends quantised Team 4 audio and aligns received windows by first_sample. It preserves failed trials and raw arrays. The initial native USB starter trial uses the original feature header hash. Next, only the transform was replaced with a portable iterative radix-2 FFT with bit reversal and precomputed twiddles; the window, mel/log and DCT definitions remain unchanged. Native C++ checks covered all 144 clips and three configurations before board upload. Six class examples are plotted in six_class_logmel.png.

Board compute_us times the entire compute() call, including window, FFT, power, mel, log and optional DCT; it excludes packet receipt and feature transmission. lag_s includes scheduling, packet availability, transport and host buffering. Thus compute_us is not an end-to-end latency claim.

## 5. Observations
Ten-second trials recorded so far:

| Trial | Median compute us | Board average us | Board maximum us | Received/expected frames | Zero transport loss | Max same-input difference |
|---|---:|---:|---:|---:|---|---:|
{table}

The default starter native USB trial returned only 16 of 499 frames and no final summary before the host timeout; it is a failed trial, not complete receiver accounting. Its median compute time was about 1.856 seconds and latency grew to about 29.6 seconds. Numeric error on this incomplete run is not a loss-free whole-stream accuracy claim. The FFT native USB trial returned all 499 expected frames, averaging 1624 microseconds and max 2574; max same-input difference was about 0.0001002. Alternate 400/160 and 13-MFCC trials returned all 998 frames, with worst differences below 0.000147. Refer to the raw JSON for complete lag percentiles.

Native arithmetic validation across all 144 clips: 7199 windows for 480/320, 14398 for 400/160, and 14398 MFCC vectors. Worst errors were 0.0000635, 0.0000829 and 0.0000388 respectively. Native Windows timing is not used as board timing.

40 log-mel values: 160 feature-value bytes plus 8 metadata and 13 framing/CRC bytes = 181 bytes/frame. Asymptotic rates: 9050 bytes/s at 20 ms hop; 18100 at 10 ms hop. Thirteen MFCCs: 52+8+13=73 bytes/frame, 7300 bytes/s at 10 ms hop. Finite ten-second rates are 9031.9, 18063.8 and 7285.4 bytes/s respectively.

Measured speed sweeps completed so far:

{chr(10).join(rates) if rates else 'Speed sweeps are pending; no maximum speed is claimed yet.'}

## 6. Analysis
The default 20 ms compute budget is met by the measured FFT maximum of 2.574 ms. Average compute uses about 8.12% of that budget, but transport and scheduling also require time. The 10 ms-hop alternatives also fit their compute budgets. The original DFT's very large trigonometric workload explains its severe backlog; radix-2 reduces the transform to 2304 butterflies with precomputed twiddles. The approximately 1140-fold observed median compute improvement is an empirical comparison of these implementations, not a general FFT-versus-DFT hardware ratio.

The 0.05 tolerance is checked using the same quantised samples so format error is not mistaken for transform error. Mission 5 separately compares against original float32 audio. MFCC values are DCT coefficients of dB log-mels; their numeric errors are coefficient units rather than a direct physical dB power ratio.

## 7. What we learnt
Discussion points for the team: mathematically correct code can be unusably slow; theoretical complexity and library benchmarks are predictions, not measurements; precision must be checked after optimisation; compute and end-to-end latency have different budgets. Personal reflections and role assignments must be written by the actual team.

## 8. LLM log
The assistant supplied the NumPy implementation, radix-2 candidate, arithmetic checks, trial harness and explanations. The exact primary benchmark source is linked in PREDICTIONS_AND_LLM_LOG.md. The original header is preserved under reference/features_original.h. No missing second-port results have been invented.

Coverage: {coverage} Final PDF generation uses this working record as a source.
'''
    (OUT/'MISSION3_WORKING_RECORD.md').write_text(text,encoding='utf-8')
    print('Mission 3 working record updated; pending coverage explicitly listed.')


if __name__=='__main__': main()
