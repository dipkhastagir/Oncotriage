<p align="center">
  <img src="assets/banner.png" alt="oncotriage banner" width="100%">
</p>

<h1 align="center">oncotriage</h1>
<p align="center"><b>Leakage-safe machine learning for cancer triage, with a distribution-shift stress test and cost-sensitive decision analysis.</b></p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white">
  <img alt="OpenCV" src="https://img.shields.io/badge/OpenCV-image%20features-5C3EE8?logo=opencv&logoColor=white">
  <img alt="Notebooks" src="https://img.shields.io/badge/notebooks-2-F37626?logo=jupyter&logoColor=white">
  <img alt="Data" src="https://img.shields.io/badge/data-100%25%20synthetic-c1121f">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-2a9d8f">
</p>

> **Important.** Every image and table in this repository is **synthetic**. No real patient data is used, and nothing here may be used for clinical decisions. The results describe methodological behaviour, not diagnostic performance.

## Why this project

Medical-AI papers often report impressive accuracy that collapses under scrutiny because of data leakage, optimistic validation, or no test of robustness. **oncotriage** is a compact, fully reproducible reference workflow that gets those details right:

- **No leakage by design.** Split first, scale inside pipelines, tune on training data only, touch the test set once.
- **Real image processing.** Nuclear morphology is measured from pixels with OpenCV, not read from the generator.
- **Statistical rigour.** Cross-validation, paired bootstrap confidence intervals, exact McNemar tests with Bonferroni correction.
- **Decision value.** A cost-sensitive threshold turns predictions into a triage policy.
- **Robustness.** A frozen model is stress-tested on mild, moderate and severe distribution shift.

## Headline results

### 50,000-image benchmark (held-out test set, 10,000 images)

| Model | Accuracy | ROC AUC | Sensitivity | Specificity | F1 |
|---|---|---|---|---|---|
| Logistic Regression | 90.5% | 0.971 | 90.6% | 90.5% | 0.906 |
| Random Forest | 92.0% | 0.981 | 92.6% | 91.5% | 0.921 |
| Gradient Boosting | 92.5% | 0.983 | 93.2% | 91.9% | 0.927 |
| Neural Network | 91.7% | 0.978 | 91.7% | 91.7% | 0.918 |

Selected model: **Gradient Boosting** (chosen by cross-validated AUC on the training partition only). Test accuracy 95% CI [0.9201, 0.9302], ROC AUC 95% CI [0.9812, 0.9847].

<p align="center"><img src="results/50k/figures/fig04_roc_curves.png" width="46%"> <img src="results/50k/figures/fig05_confusion_matrix.png" width="36%"></p>

**Where the signal comes from** (cross-validated ROC AUC by feature family):

| Feature set | Features | ROC AUC |
|---|---|---|
| Clinical | 4 | 0.840 |
| Recorded morphology | 6 | 0.966 |
| Image-derived | 20 | 0.952 |
| Combined | 30 | 0.983 |

**Cost-sensitive triage.** When a missed malignancy costs 10x a false alarm, tuning the threshold on training data cuts expected cost by **55.5%** on the test set, at sensitivity 99.2%.

### 1,000-image distribution-shift stress test

A model trained on the base set is frozen and scored on increasingly shifted datasets (stain colour, noise, nucleus scale, blur, borderline share and class prevalence).

| Evaluation set | Samples | Accuracy | ROC AUC | ROC AUC 95% CI |
|---|---|---|---|---|
| Base hold-out | 200 | 91.5% | 0.982 | [0.9667, 0.9938] |
| Mild | 1,000 | 91.2% | 0.975 | [0.9675, 0.9822] |
| Moderate | 1,000 | 88.6% | 0.958 | [0.9470, 0.9685] |
| Severe | 1,000 | 82.9% | 0.919 | [0.9015, 0.9355] |

<p align="center"><img src="results/1k/figures/fig09_distribution_shift.png" width="92%"></p>

Performance degrades gradually rather than collapsing. Mild shift is statistically indistinguishable from base; moderate and severe shifts cause significant AUC drops (see `results/1k/tables/table12_shift_degradation.csv`). The base hold-out has only 200 images, so intervals are wide and small differences should not be over-interpreted.

## Repository layout

```
oncotriage/
├── notebooks/
│   ├── 01_oncotriage_benchmark_50k.ipynb            # full pipeline on 50,000 images
│   └── 02_oncotriage_distribution_shift_1k.ipynb    # pipeline + shift stress test on 1,000-image sets
├── scripts/
│   └── generate_dataset.py                          # reproducible synthetic data generator
├── data/
│   ├── oncotriage_50k/                              # 50,000 images + labels.csv
│   └── oncotriage_1k/                               # base, mild, moderate, severe
├── results/
│   ├── 50k/{figures,tables}/                        # 300 dpi figures and CSV tables
│   └── 1k/{figures,tables}/
├── docs/                                            # data card, methodology, dataset provenance
├── tests/                                           # generator tests
├── assets/banner.png
├── requirements.txt
└── LICENSE
```

## Quick start

```bash
git clone https://github.com/<your-username>/oncotriage.git
cd oncotriage
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

**Shift stress test (1,000-image sets are already included):**

```bash
cd notebooks
jupyter lab 02_oncotriage_distribution_shift_1k.ipynb
```

**50,000-image benchmark.** The images ship with the repository in `data/oncotriage_50k/`, so the notebook runs immediately. To regenerate them identically (about two minutes):

```bash
python scripts/generate_dataset.py --n 50000 --out data/oncotriage_50k
cd notebooks
jupyter lab 01_oncotriage_benchmark_50k.ipynb
```

The generator is deterministic: the same arguments always produce byte-identical images. It can also produce the shift scenarios yourself:

```bash
python scripts/generate_dataset.py --scenario all --n 1000 --out data/my_shift_sets
```

Run the tests with `pip install -r requirements-dev.txt && pytest`.

## Datasets

| Dataset | Size | Where | Purpose |
|---|---|---|---|
| `oncotriage_50k` | 50,000 images, 64x64 RGB | `data/oncotriage_50k` | main benchmark |
| `oncotriage_1k/base` | 1,000 images | `data/oncotriage_1k/base` | training and hold-out for the stress test |
| `oncotriage_1k/{mild,moderate,severe}` | 1,000 images each | `data/oncotriage_1k/` | shifted evaluation sets |

Each folder has an `images/` directory and a `labels.csv` with 16 columns (diagnosis, stage, nuclear descriptors, patient covariates and a `borderline_case` flag). See [`docs/DATA_CARD.md`](docs/DATA_CARD.md).

The shipped 1,000-image sets were produced by a **separate implementation** of the same written specification, which makes the stress test an independent replication rather than a re-run of the same code. Provenance is documented in [`docs/SHIFT_DATASET_PROMPT.md`](docs/SHIFT_DATASET_PROMPT.md).

## Leakage controls

1. A stratified train/test split is created before any modelling and never changed.
2. `label`, `diagnosis`, `tumor_stage`, `borderline_case`, `image_id` and `filename` are excluded from every feature set; the code asserts this.
3. Scaling and other preprocessing live inside scikit-learn pipelines fitted on training folds only.
4. Hyperparameters and the operating threshold are chosen from training data and out-of-fold predictions only.
5. A single-feature AUC audit confirms no feature separates the classes on its own.
6. The shifted datasets are never used for fitting, scaling or thresholds, and an MD5 audit finds no duplicate images between them and the training pool.

Details are in [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).

## Limitations

- The data is synthetic and deliberately simple; high accuracy here does not transfer to real histopathology.
- About 15% of base samples are built to show borderline morphology, so accuracy on those cases is far lower.
- The shift magnitudes are illustrative assumptions, not measurements of real laboratories.
- Real-world validation needs patient-level splits on real datasets such as BreakHis or PatchCamelyon.

## Citation

If this repository helps your work, please cite it using [`CITATION.cff`](CITATION.cff) (GitHub shows a "Cite this repository" button).

## License

Code and synthetic data are released under the [MIT License](LICENSE).
