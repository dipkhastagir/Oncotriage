# Methodology

## Feature families
- **Clinical:** age, sex, smoking status, family history.
- **Recorded morphology:** nucleus count, mean radius, radius spread, irregularity, darkness, mean intensity.
- **Image-derived:** 20 descriptors measured from pixels with OpenCV (Otsu segmentation of nuclei, blob area statistics, solidity, circularity, aspect ratio, nuclear contrast, channel statistics, edge density, grayscale entropy).
- **Combined:** all 30 features.

## Leakage prevention
1. Stratified 80/20 split before any fitting.
2. Label-derived and post-hoc columns excluded from all feature sets (asserted in code).
3. Scaling inside pipelines, refit on every training fold.
4. Tuning with randomized search on the training partition only.
5. The operating threshold is chosen from out-of-fold training predictions.
6. A single-feature AUC audit rejects any feature that separates classes alone.
7. External datasets are scored by the frozen model and checked for exact duplicate images against the training pool.

## Models
Logistic regression, random forest, histogram gradient boosting and a multilayer perceptron. Logistic regression and gradient boosting are tuned; the others use fixed settings. The preferred model is the one with the highest cross-validated ROC AUC.

## Evaluation
Accuracy, balanced accuracy, precision, sensitivity, specificity, F1, MCC, ROC AUC and Brier score. Uncertainty comes from 1,000-resample paired bootstrap intervals. Model differences use exact McNemar tests with Bonferroni correction and paired bootstrap AUC differences.

## Cost-sensitive triage
A missed malignancy costs `c` times a false alarm, for `c` in {1, 2, 5, 10, 20}. The threshold minimising expected cost on out-of-fold training predictions is applied once to the test set.

## Distribution-shift stress test
The frozen base model is scored on mild, moderate and severe datasets. Degradation relative to the base hold-out is summarised with bootstrap intervals, and calibration is inspected under shift.

## Error analysis
Accuracy is reported separately for typical and borderline cases and sensitivity by tumor stage. These flags are used only after prediction, never as inputs.
