# Mission 5 working record — Team 4, EdgeX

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
| 8k_unfiltered | 8.019008 | 47.468806 | 0.000062 | 26/48 | 10/48 |
| baseline | 0.004700 | 0.125456 | 0.000117 | 29/48 | 29/48 |
| int8_scale1 | 1.444593 | 16.693445 | 0.000087 | 29/48 | 28/48 |
| int8_scale_half | 0.752397 | 23.852598 | 0.000086 | 29/48 | 31/48 |

Per-band/per-class numbers, confusion matrices, predictions and exact split IDs: results/mission5/domain_shift.json. Reusable train-only scaler and centroids are in each *_model.npz. Heatmaps are *_difference_heatmap.png. No missing setting is treated as measured.

## 6. Analysis
The baseline laptop/board accuracy comparison is descriptive on 48 clips; one prediction changes accuracy by 2.083 percentage points. Equal accuracy does not by itself imply identical predictions; the saved prediction lists allow that check. Same-input error isolates pipeline arithmetic, whereas original-input error also includes format and filtering. An 8 kHz model is separately trained on filtered 8 kHz features, so its accuracy cannot be interpreted as testing the 16 kHz model at a different sample rate.

The current preferred setting is filtered 16 kHz int16 S=1, supported by low representation error and verified memory/transport fit. The commitment memo selects the shipping setting using these quality, memory, timing and second-port measurements. No high recognition accuracy or real-world generalisation is claimed.

## 7. What we learnt
Discussion points for the team: numerical tolerance and model robustness are different questions; low-energy log bands can exaggerate small input changes; standardisation must not see test clips; synthetic data and a small test set limit conclusions. The supplied joint reflection and responsibility record are in TEAM_REFLECTION.md.

## 8. LLM log
The assistant supplied comparison, heatmap and nearest-centroid code and generated this record from actual returned board data. It did not invent accuracy values, per-class results, student predictions or roles. Predictions were recorded before the captures; failure records remain alongside successful data.
