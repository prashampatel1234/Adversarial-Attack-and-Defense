# Robustness of Unsupervised PE Malware Detectors to Adversarial Attacks

Seven detectors trained on benign Windows PE files are tested against four adversarial attacks, using 15 numeric PE features from 216,352 files. The main result is a 7 x 4 matrix of attack success rates (ASR).

| Contributor | Roll No. | GitHub |
| :--- | :---: | :--- |
| **Pal Patel** | `23BIT066` | [@pal-k-patel](https://github.com/pal-k-patel) |
| **Prasham Patel** | `23BIT082` | [@prashampatel1234](https://github.com/prashampatel1234) |

Repository: [prashampatel1234/Adversarial-Attack-and-Defense](https://github.com/prashampatel1234/Adversarial-Attack-and-Defense)

## Main result

ASR (%): the share of malware detected before the attack that is labelled benign after it. Lower is better for the detector.

| Model | FGSM | PGD | MalGAN | C&W | Mean |
|---|---|---|---|---|---|
| One-Class SVM | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| HBOS | 0.00 | 0.00 | 0.04 | 0.04 | 0.02 |
| Autoencoder | 0.25 | 0.25 | 0.33 | 0.21 | 0.26 |
| Isolation Forest | 0.56 | 0.56 | 0.64 | 1.58 | 0.84 |
| LOF | 0.20 | 0.20 | 0.12 | 4.90 | 1.36 |
| Fuzzy Logic | 1.27 | 1.27 | 2.03 | 13.72 | 4.57 |
| Deep SVDD | 5.62 | 4.69 | 5.41 | 7.75 | 5.87 |

![ASR heatmap](results/plots/04_final_robustness_heatmap.png)

How to read it:

- FGSM, PGD and MalGAN may change each scaled feature by at most 0.15. C&W has no fixed limit and uses larger changes, so its column is not directly comparable.
- At epsilon 0.15 the first three attacks evade even their own surrogate only about 3% of the time. Low ASR here does not prove a detector is robust.
- Only 9 of the 28 pairs beat random noise of the same size after correcting for multiple tests. Without repeated samples, only 3 of 28 do.
- The C&W column uses seed 42, which gave the highest value of five seeds for Fuzzy Logic and LOF. The five-seed means are 10.73% for Fuzzy Logic (4.83-13.72%) and 2.34% for LOF (0.16-4.90%).
- The order of the table describes transferred attacks only. It is not a ranking of overall robustness, as the next table shows.

### Attacking the detectors directly

The attacks above never look at the detector. These two tests do. Both use the 1,646 targets left after removing repeats and samples also found in validation malware.

| Model | Best transfer attack | Best direct attack | All features set to benign median | Only `Characteristics` set |
|---|---|---|---|---|
| Change allowed | 0.15 | 0.15 | no limit | no limit |
| One-Class SVM | 0.00 | 0.00 | 99.62 | 95.24 |
| LOF | 0.24 | 1.71 | 60.00 | 1.71 |
| Fuzzy Logic | 2.36 | 6.87 | 100.00 | 17.12 |
| HBOS | 0.06 | 7.67 | 99.35 | 7.05 |
| Isolation Forest | 0.58 | 9.13 | 99.36 | 14.28 |
| Deep SVDD | 2.61 | 10.82 | 95.67 | 4.40 |
| Autoencoder | 0.44 | 33.69 | 98.75 | 60.14 |

- HBOS and the Autoencoder look strong against transferred attacks but not against direct ones.
- **One-Class SVM is not robust in general.** No attack limited to 0.15 evaded it, probably because of its very small `gamma`, caused by extreme `ImageBase` values. Changing one feature, `Characteristics`, to the benign median evades it 95% of the time (90% with repeats kept). That change is large: about 37 scaled units, or roughly 240 times the 0.15 limit.
- `Characteristics` is a set of flags, and the benign median (8450) includes the DLL flag. A real program changed this way may not run. This was not tested.

[`paper_changes.md`](paper_changes.md) has all extra tables, the old and new results, and the limits of these findings.

## Run it

Use Python 3.14.6 (the tested version).

```bash
pip install -r requirements.txt
python run_all.py        # every table and figure
python run_direct.py     # only the unique-sample tables, direct attacks and gamma test
python -m pytest         # tests
```

`run_all.py` now also attacks all seven detectors directly, which adds several minutes. It stops with an error if a dataset count or a clean metric differs from the expected value. `main.ipynb` runs the same code step by step and produces the same tables.

## Data

| File | Rows | Content |
| :--- | ---: | :--- |
| `legitimate_features.csv` | 75,503 | Benign files |
| `non_legitimate_features.csv` | 140,849 | Malware files |
| `selected_features.csv` | 216,352 | Both combined, not used by the code |

Dataset source: TODO: author to confirm.

85 feature patterns occur in both classes. The 116 benign rows with those patterns are dropped in memory, leaving 75,387.

| Split | Files | Used for |
| :--- | ---: | :--- |
| Train | 60,309 benign | Detectors and RobustScaler |
| Validation | 21,624 (7,459 benign, 14,165 malware) | Thresholds, surrogate and MalGAN generator |
| Test | 21,624 (7,619 benign, 14,005 malware) | Results. Attacks use the first 2,500 malware files |

## Detectors

Thresholds maximise F1 on the labelled validation set.

| Detector | Settings | Score |
| :--- | :--- | :--- |
| Isolation Forest | 100 trees | Negative decision function |
| One-Class SVM | RBF, nu 0.05, gamma "scale", 10,000 training samples | Negative decision function |
| LOF | 20 neighbours, 10,000 training samples | Local outlier factor |
| HBOS | 20 bins per feature | Sum of negative log densities |
| Fuzzy Logic | Gaussian membership, width IQR/1.349 | 1 - mean membership |
| Autoencoder | 15-32-8-32-15 | Reconstruction error |
| Deep SVDD (simplified) | 15-32-8-8, fixed centre 0.1 | Squared distance to the centre |

Clean test results:

| Model | Threshold | Accuracy | Recall | Precision | F1 | AUC |
|---|---|---|---|---|---|---|
| One-Class SVM | -0.0265 | 0.8891 | 0.9589 | 0.8805 | 0.9180 | 0.8636 |
| Fuzzy Logic | 0.3679 | 0.8578 | 0.9404 | 0.8545 | 0.8954 | 0.8905 |
| HBOS | 9.2875 | 0.8458 | 0.9251 | 0.8500 | 0.8860 | 0.9166 |
| Autoencoder | 1.4378 | 0.8171 | 0.9708 | 0.7931 | 0.8730 | 0.6916 |
| Isolation Forest | -0.0521 | 0.8006 | 0.9274 | 0.7976 | 0.8576 | 0.8186 |
| LOF | 0.9999 | 0.7184 | 0.9916 | 0.6993 | 0.8202 | 0.7563 |
| Deep SVDD | 0.0004 | 0.6950 | 0.9572 | 0.6910 | 0.8026 | 0.6880 |

Labelling every file as malware gives F1 0.7862.

## Attacks

All attacks are built on a surrogate network (15-32-16-1) and then tested on the detectors.

| Attack | Method |
| :--- | :--- |
| FGSM | One signed gradient step, epsilon 0.15 |
| PGD | Random start, 10 steps of 0.03, epsilon 0.15 |
| C&W | L2 optimisation with a search over c, no fixed epsilon |
| MalGAN | Generator network adapted to continuous features, epsilon 0.15 |

Every attacked sample is checked in raw feature values: `SizeOfOptionalHeader`, `Subsystem` and `SectionsNb` never change, nothing is negative, entropies stay in [0, 8], and minimum, mean and maximum entropies stay in order. These are feature values only. No modified PE file is built or run.

## Files

```text
config.py            all settings
data.py              loading, cleaning, splitting, scaling
models/              base class and the 7 detectors
attacks/             constraints, surrogate, the 4 attacks, noise controls, old versions
experiments.py       main matrix and extra experiments
plots.py             figures
run_all.py           runs everything
tests/               pytest tests
main.ipynb           the same run as a notebook
paper_changes.md     what to change in the paper
results/             main tables; extra/ has the other tables, plots/ the figures
saved_attacks/       attacked samples (.npz)
saved_models/        trained detectors (.joblib)
build_ppt.py         slide builder; reads the result tables from results/
```
