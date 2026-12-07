# Data Card: Oncotriage Synthetic Histopathology

## Summary
Procedurally generated 64x64 RGB images that imitate stained tissue under a microscope (purple nuclei on a pink background), paired with tabular nuclear and patient descriptors. The data contains no real patient information.

## Files
| Path | Content |
|---|---|
| `data/oncotriage_50k/` | 50,000 images and `labels.csv` (created by `scripts/generate_dataset.py`) |
| `data/oncotriage_1k/<scenario>/` | 1,000 images and `labels.csv` for `base`, `mild`, `moderate`, `severe` |

## Columns
| Column | Description |
|---|---|
| `image_id`, `filename` | Row index and image file name (`img_{id:05d}.png`) |
| `diagnosis`, `label` | `benign`/`malignant` and its 0/1 encoding |
| `tumor_stage` | 0 for benign, 1 to 4 for malignant |
| `nucleus_count` | Number of nuclei drawn |
| `mean_nucleus_radius_px`, `nucleus_radius_std` | Radius statistics of drawn nuclei |
| `irregularity_score`, `nuclear_darkness` | Shape irregularity and staining darkness parameters |
| `mean_pixel_intensity` | Mean grayscale value of the saved image |
| `patient_age`, `sex`, `smoker`, `family_history` | Synthetic clinical covariates correlated with the label |
| `borderline_case` | 1 if the sample deliberately shows the opposite class morphology |

`label`, `diagnosis`, `tumor_stage` and `borderline_case` are never used as model inputs.

## Scenarios
| Scenario | Borderline share | P(malignant) | Colour shift | Noise sd | Radius scale | Extra blur |
|---|---|---|---|---|---|---|
| base | 0.15 | 0.50 | 0 | 7 | 1.0 | 0 |
| mild | 0.20 | 0.50 | +/-10 | 10 | 1.0 | 0 |
| moderate | 0.30 | 0.40 | +/-20 | 14 | 0.9 | 0 |
| severe | 0.40 | 0.30 | +/-30 | 18 | 0.8 | 1.5 |

The magnitudes are illustrative assumptions for a stress test, not measurements of real scanners or laboratories.

## Intended use
Teaching, methodology research, and testing leakage-safe evaluation workflows.

## Out-of-scope use
Clinical decision-making, diagnostic claims, or any statement about real-world cancer detection performance.

## Provenance
The 50,000-image set is produced by `scripts/generate_dataset.py`. The shipped 1,000-image sets were produced by a separate implementation of the same specification (see `docs/SHIFT_DATASET_PROMPT.md`), so they act as an independent replication.
