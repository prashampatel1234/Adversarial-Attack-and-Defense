# Adversarial Attack — Robustness Evaluation of Unsupervised PE Malware Detectors

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Unsupervised%20ML-F7931E?logo=scikit-learn&logoColor=white)
![Domain](https://img.shields.io/badge/Domain-PE%20Malware%20%26%20Adversarial%20ML-critical)
![Models](https://img.shields.io/badge/Detectors-7%20Unsupervised-2ea44f)
![Attacks](https://img.shields.io/badge/Attacks-4%20PE--Constrained-red)

A collaborative cybersecurity and adversarial machine learning benchmark that evaluates the **robustness of 7 unsupervised anomaly-detection models** against **4 domain-constrained adversarial evasion attacks** on **216,352 Windows Portable Executable (PE)** feature vectors.

All detectors are trained **strictly on benign software** (`0`), thresholds are calibrated on a held-out validation split to maximize F1-score, and adversarial malware samples are generated via a differentiable MLP surrogate while enforcing **Windows PE structural and entropy invariants**.

---

## Collaborators & Links

| Contributor | Roll No. | GitHub |
| :--- | :---: | :--- |
| **Pal Patel** | `23BIT066` | [@pal-k-patel](https://github.com/pal-k-patel) — https://github.com/pal-k-patel |
| **Prasham Patel** | `23BIT082` | [@prashampatel1234](https://github.com/prashampatel1234) — https://github.com/prashampatel1234 |

- **Repository Link:** [prashampatel1234/Adversarial-Attack-and-Defense](https://github.com/prashampatel1234/Adversarial-Attack-and-Defense) — https://github.com/prashampatel1234/Adversarial-Attack-and-Defense
- **Interactive Notebook:** [`main.ipynb`](main.ipynb)
- **Saved Evaluation Matrices:** [`results/cross_model_evaluation_matrix.csv`](results/cross_model_evaluation_matrix.csv) · [`results/model_robustness_ranking.csv`](results/model_robustness_ranking.csv)

---

## Table of Contents

- [Collaborators & Links](#collaborators--links)
- [Key Highlights](#key-highlights)
- [Pipeline Architecture](#pipeline-architecture)
- [Dataset & PE Features](#dataset--pe-features)
- [Models & Adversarial Attacks](#models--adversarial-attacks)
- [Project Structure](#project-structure)
- [Steps to Run](#steps-to-run)
- [Results & Visualizations](#results--visualizations)
  - [Clean Baseline Evaluation (7 Models)](#clean-baseline-evaluation-7-models)
  - [Adversarial Evaluation Matrix (7 × 4)](#adversarial-evaluation-matrix-7--4)
  - [Model Robustness Ranking](#model-robustness-ranking)
  - [Attack Effectiveness Summary](#attack-effectiveness-summary)
  - [Fresh Execution Verification](#fresh-execution-verification)
- [Key Findings & Observations](#key-findings--observations)
- [Optional: Build Presentation Deck](#optional-build-presentation-deck)
- [Future Work](#future-work)

---

## Key Highlights

- **Most Robust Model:** **One-Class SVM (RBF)** — **0.00% Attack Success Rate (ASR)** across all four attacks (96.44% adversarial recall).
- **Strongest Runner-Up:** **Autoencoder** — **0.05% mean ASR** (97.63% mean adversarial recall), followed by **LOF** (**0.12% mean ASR**, **99.58% mean adversarial recall**).
- **Most Vulnerable Model:** **Deep SVDD** — **4.66% mean ASR** (92.73% mean adversarial recall).
- **Most Effective Attack:** **Carlini & Wagner (C&W)** — **1.19% mean ASR** across all seven models, followed by **MalGAN** (1.04%), **PGD** (0.93%), and **FGSM** (0.88%).
- **100% Domain Validity:** Every adversarial perturbation preserves immutable PE header fields (`SizeOfOptionalHeader`, `Subsystem`, `SectionsNb`) and entropy ordering invariants (`Max ≥ Mean ≥ Min`).

---

## Pipeline Architecture

```text
Raw PE CSVs (216,352 rows, 15 features)
        │
        ▼
1. Data Hygiene
   • Drop 'Unnamed: 0' index column
   • Remove 85 cross-class colliding vectors from benign class (75,503 → 75,387)
        │
        ▼
2. Split & Scale (seed = 42)
   • Train (benign only): 60,309 samples (80% of clean benign)
   • Validation (threshold calibration + surrogate): 21,624 samples (7,459 benign / 14,165 malware)
   • Final Test (untouched evaluation):              21,624 samples (7,619 benign / 14,005 malware)
   • Scaling: RobustScaler (median/IQR, fit strictly on X_train)
        │
        ▼
3. Train 7 Unsupervised Detectors (benign only) & Calibrate F1 Thresholds
   • Isolation Forest, One-Class SVM, LOF, HBOS, Fuzzy Logic, Autoencoder, Deep SVDD
        │
        ▼
4. Train Neural Surrogate (MLP: 32 → 16, ReLU) & Generate 4 PE-Constrained Attacks
   • Target subset: first 2,500 malware samples from X_test_final
   • Attacks: FGSM, PGD (10 steps), MalGAN, Carlini & Wagner (C&W)
   • Projection: apply_pe_constraints() enforced on every attack output
        │
        ▼
5. 7 × 4 Cross-Model Robustness Evaluation (28 combinations)
   • Metrics: Clean Recall, Adversarial Recall, Conditional ASR
   • Export CSVs to results/ and plots to results/plots/
```

---

## Dataset & PE Features

| File | Rows | Columns | Description |
| :--- | ---: | :---: | :--- |
| `legitimate_features.csv` | 75,503 | 16 (index + 15) | Benign Windows PE samples (`Unnamed: 0` dropped during loading) |
| `non_legitimate_features.csv` | 140,849 | 16 (index + 15) | Malware Windows PE samples (`Unnamed: 0` dropped during loading) |
| `selected_features.csv` | 216,352 | 15 | Combined feature matrix (no index column) |

### 15 Selected PE Features & Domain Constraints

| Index | Feature Name | Constraint (`attacks/constraints.py`) |
| :---: | :--- | :--- |
| 0 | `SizeOfOptionalHeader` | **Immutable / Frozen** (Windows loader requirement) |
| 1 | `Characteristics` | Perturbable (non-negative in raw space) |
| 2 | `ImageBase` | Perturbable (non-negative in raw space) |
| 3 | `MajorOperatingSystemVersion` | Perturbable (non-negative in raw space) |
| 4 | `MajorSubsystemVersion` | Perturbable (non-negative in raw space) |
| 5 | `CheckSum` | Perturbable (non-negative in raw space) |
| 6 | `Subsystem` | **Immutable / Frozen** (Windows loader requirement) |
| 7 | `DllCharacteristics` | Perturbable (non-negative in raw space) |
| 8 | `SectionsNb` | **Immutable / Frozen** (Windows loader requirement) |
| 9 | `SectionsMeanEntropy` | Entropy ∈ `[0, 8]` (raw space); `SectionsMax ≥ SectionsMean` |
| 10 | `SectionsMaxEntropy` | Entropy ∈ `[0, 8]` (raw space); clamped `≥ SectionsMeanEntropy` |
| 11 | `ResourcesMeanEntropy` | Entropy ∈ `[0, 8]` (raw space); `Max ≥ Mean ≥ Min` |
| 12 | `ResourcesMinEntropy` | Entropy ∈ `[0, 8]` (raw space); clamped `≤ ResourcesMeanEntropy` |
| 13 | `ResourcesMaxEntropy` | Entropy ∈ `[0, 8]` (raw space); clamped `≥ ResourcesMeanEntropy` |
| 14 | `VersionInformationSize` | Perturbable (non-negative in raw space) |

> **Note:** Attacks in `main.ipynb` operate in `RobustScaler` space (`is_scaled_space=True`), so negative scaled values are preserved while immutable columns and entropy ordering invariants remain strictly enforced.

---

## Models & Adversarial Attacks

### 7 Unsupervised Anomaly Detectors (`models/`)

| Model | Module | Key Configuration | Scoring Mechanism |
| :--- | :--- | :--- | :--- |
| **Isolation Forest** | [`models/isolation_forest.py`](models/isolation_forest.py) | `n_estimators=100`, `random_state=42` | Negative decision function (path-length isolation) |
| **One-Class SVM** | [`models/one_class_svm.py`](models/one_class_svm.py) | `kernel="rbf"`, `nu=0.05`, `gamma="scale"`, 10k subsample | Negative signed distance to RBF boundary |
| **LOF** | [`models/lof.py`](models/lof.py) | `n_neighbors=20`, `novelty=True`, 10k subsample | Negative local outlier factor density score |
| **HBOS** | [`models/hbos.py`](models/hbos.py) | Custom NumPy, `n_bins=20`, `alpha=0.1` | Sum of negative log histogram densities |
| **Fuzzy Logic** | [`models/fuzzy_logic.py`](models/fuzzy_logic.py) | Custom NumPy Gaussian membership (median & IQR/1.349) | `1 − mean(exp(−0.5 · z²))` |
| **Autoencoder** | [`models/autoencoder.py`](models/autoencoder.py) | `MLPRegressor(32, 8, 32)`, ReLU, Adam, `max_iter=30` | Mean squared reconstruction error (MSE) |
| **Deep SVDD** | [`models/deep_svdd.py`](models/deep_svdd.py) | `MLPRegressor(32, 8)`, ReLU, Adam, fixed center `c = 0.1` | Squared Euclidean distance `‖φ(x) − c‖²` |

### 4 Adversarial Attacks (`attacks/`)

Because tree/density/histogram detectors are non-differentiable, all attacks query a shared **Surrogate Detector** ([`attacks/surrogate.py`](attacks/surrogate.py)) — an `MLPClassifier(hidden_layer_sizes=(32, 16), activation="relu", max_iter=40, random_state=42)` trained on `(X_val, y_val)` — using central finite-difference gradients (`eps=1e-4`).

| Attack | Module | Key Parameters | Strategy |
| :--- | :--- | :--- | :--- |
| **FGSM** | [`attacks/fgsm.py`](attacks/fgsm.py) | `epsilon=0.15` | Single sign-gradient step: `x − ε · sign(∇x)` |
| **PGD** | [`attacks/pgd.py`](attacks/pgd.py) | `epsilon=0.15`, `alpha=0.03`, `num_steps=10` | Random restart + iterative signed steps clipped to `[-ε, +ε]` |
| **MalGAN** | [`attacks/malgan.py`](attacks/malgan.py) | `noise_dim=10`, `max_iter=25`, `random_state=42` | Randomized shift (`U(0.01, 0.12)`) guided by surrogate gradient sign |
| **C&W** | [`attacks/cw_attack.py`](attacks/cw_attack.py) | `c=1.0`, `max_iter=15` | L2-normalized gradient step: `x − (0.35 · c) · ∇x / ‖∇x‖₂` |

---

## Project Structure

```text
Adversarial Attack/
├── attacks/
│   ├── constraints.py          # Windows PE structural & entropy invariant projection
│   ├── surrogate.py            # MLP surrogate + central finite-difference gradient engine
│   ├── fgsm.py                 # Fast Gradient Sign Method
│   ├── pgd.py                  # Projected Gradient Descent (10 steps)
│   ├── malgan.py               # MalGAN-inspired camouflaged perturbation generator
│   └── cw_attack.py            # L2-normalized Carlini & Wagner attack
├── models/
│   ├── isolation_forest.py     # IsolationForestDetector
│   ├── one_class_svm.py        # OneClassSVMDetector
│   ├── lof.py                  # LOFDetector (novelty=True)
│   ├── hbos.py                 # Custom NumPy HBOSDetector
│   ├── fuzzy_logic.py          # Custom Gaussian FuzzyLogicDetector
│   ├── autoencoder.py          # MLPRegressor AutoencoderDetector
│   └── deep_svdd.py            # MLPRegressor DeepSVDDDetector
├── results/
│   ├── cross_model_evaluation_matrix.csv   # Full 7×4 evaluation metrics (28 rows)
│   ├── model_robustness_ranking.csv        # Mean ASR & Adv_Recall ranking
│   └── plots/
│       ├── 03_clean_baseline_comparison.png
│       ├── 04_final_robustness_heatmap.png
│       ├── 04_robustness_ranking.png
│       └── 05_attack_effectiveness.png
├── saved_attacks/              # Compressed .npz adversarial malware sets (2,500 samples each)
│   ├── adversarial_fgsm.npz
│   ├── adversarial_pgd.npz
│   ├── adversarial_malgan.npz
│   └── adversarial_cw_attack.npz
├── saved_models/               # Trained detector checkpoints (.joblib)
├── legitimate_features.csv     # Raw benign dataset (75,503 rows)
├── non_legitimate_features.csv # Raw malware dataset (140,849 rows)
├── selected_features.csv       # Combined feature matrix (216,352 rows)
├── main.ipynb                  # End-to-end training, attack generation & evaluation notebook
├── build_ppt.py                # Zero-dependency PowerPoint (.pptx) presentation builder
└── README.md
```

---

## Steps to Run

### 1. Clone the Repository

```bash
git clone https://github.com/prashampatel1234/Adversarial-Attack-and-Defense.git
cd Adversarial-Attack-and-Defense
```

### 2. Create a Virtual Environment & Install Dependencies

```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux / macOS
# source .venv/bin/activate

pip install numpy pandas scikit-learn scipy matplotlib seaborn joblib jupyter
```

### 3. Prepare Dataset Path *(required for `main.ipynb`)*

`main.ipynb` (Cell 3) expects the two CSV files inside a `data/` subfolder, whereas in the repository root they sit directly at the top level. Before running the notebook, either:

- **Option A — Copy them into `data/`:**
  ```powershell
  # Windows (PowerShell)
  mkdir data
  Copy-Item legitimate_features.csv, non_legitimate_features.csv data\
  ```
  ```bash
  # Linux / macOS
  mkdir -p data
  cp legitimate_features.csv non_legitimate_features.csv data/
  ```
- **Option B — Update Cell 3 in `main.ipynb`:**
  ```python
  leg_path = "legitimate_features.csv"
  non_path = "non_legitimate_features.csv"
  ```

### 4. Run the Notebook (`main.ipynb`)

```bash
jupyter notebook main.ipynb
```

Run cells sequentially from top to bottom.

> **Heads-up for Cell 21:** `main.ipynb` Cell 21 loops over `models_dict.items()`. If you get a `NameError: name 'models_dict' is not defined`, run this snippet right before Cell 21:
> ```python
> models_dict = {
>     "Isolation Forest": detector,
>     "One-Class SVM": svm_detector,
>     "LOF": lof_detector,
>     "HBOS": hbos_detector,
>     "Fuzzy Logic": fuzzy_detector,
>     "Autoencoder": ae_detector,
>     "Deep SVDD": svdd_detector,
> }
> ```

### 5. Quick CLI Run (No Notebook Edits Needed)

You can also execute the entire pipeline directly from the project root using Python (reads CSVs from root and prints all clean + adversarial tables without modifying saved artifacts):

```bash
python -c "
import numpy as np, pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import RobustScaler
from models.isolation_forest import IsolationForestDetector
from models.one_class_svm import OneClassSVMDetector
from models.lof import LOFDetector
from models.hbos import HBOSDetector
from models.fuzzy_logic import FuzzyLogicDetector
from models.autoencoder import AutoencoderDetector
from models.deep_svdd import DeepSVDDDetector
from attacks.surrogate import SurrogateDetector
from attacks.fgsm import FGSMAttack
from attacks.pgd import PGDAttack
from attacks.malgan import MalGANAttack
from attacks.cw_attack import CarliniWagnerAttack

df_leg = pd.read_csv('legitimate_features.csv').drop(columns=['Unnamed: 0'], errors='ignore')
df_non = pd.read_csv('non_legitimate_features.csv').drop(columns=['Unnamed: 0'], errors='ignore')
conflicts = set(map(tuple, df_leg.values)) & set(map(tuple, df_non.values))
clean_benign = np.array([r for r in df_leg.values if tuple(r) not in conflicts])
X_tr, X_tb = train_test_split(clean_benign, test_size=0.2, random_state=42)
_, X_tm = train_test_split(df_non.values, test_size=0.2, random_state=42)
X_te = np.vstack((X_tb, X_tm))
y_te = np.concatenate((np.zeros(len(X_tb)), np.ones(len(X_tm))))
scaler = RobustScaler()
X_tr_s, X_te_s = scaler.fit_transform(X_tr), scaler.transform(X_te)
X_val, X_fin, y_val, y_fin = train_test_split(X_te_s, y_te, test_size=0.5, random_state=42)

models = {
    'Isolation Forest': IsolationForestDetector(n_estimators=100, random_state=42),
    'One-Class SVM': OneClassSVMDetector(kernel='rbf', nu=0.05, max_train_samples=10000, random_state=42),
    'LOF': LOFDetector(n_neighbors=20, max_train_samples=10000, random_state=42),
    'HBOS': HBOSDetector(n_bins=20),
    'Fuzzy Logic': FuzzyLogicDetector(),
    'Autoencoder': AutoencoderDetector(hidden_layer_sizes=(32, 8, 32), max_iter=30, random_state=42),
    'Deep SVDD': DeepSVDDDetector(rep_dim=8, hidden_dim=32, max_iter=30, random_state=42),
}
for name, m in models.items():
    m.fit(X_tr_s); m.calibrate_threshold(X_val, y_val)
    r = m.evaluate(X_fin, y_fin)
    print(f'{name:16s} | Acc={r[\"Accuracy\"]*100:.2f}% | Rec={r[\"Recall\"]*100:.2f}% | F1={r[\"F1_Score\"]:.4f} | AUC={r[\"AUC_ROC\"]:.4f}')

surr = SurrogateDetector(); surr.fit(X_val, y_val)
X_mal = X_fin[y_fin == 1][:2500]
malgan = MalGANAttack(surr); malgan.fit(X_fin[y_fin == 0][:1500], X_mal[:1500])
attacks = {
    'FGSM': FGSMAttack(surr, 0.15).perturb(X_mal, True),
    'PGD': PGDAttack(surr, 0.15, 0.03, 10).perturb(X_mal, True),
    'MalGAN': malgan.perturb(X_mal, True),
    'CW': CarliniWagnerAttack(surr, 1.0).perturb(X_mal, True),
}
for mn, m in models.items():
    cp = m.predict(X_mal); ci = np.where(cp == 1)[0]
    row = [f'{an}: {(np.sum(m.predict(xa)[ci]==0)/len(ci)*100):.2f}%' for an, xa in attacks.items()]
    print(f'{mn:16s} | ASR -> ' + ' | '.join(row))
"
```

---

## Results & Visualizations

### Clean Baseline Evaluation (7 Models)

Evaluated on the untouched final test set: **21,624 samples** (`7,619` benign, `14,005` malware).

| Model | Threshold | Accuracy | Precision | Recall | F1-Score | AUC-ROC | TN | FP | FN | TP |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | ---: | ---: | ---: | ---: |
| **One-Class SVM** | `-0.0265` | **88.91%** | **88.05%** | 95.89% | **0.9180** | 0.8636 | 5,797 | 1,822 | 576 | 13,429 |
| **Fuzzy Logic** | `0.3679` | 85.78% | 85.45% | 94.04% | 0.8954 | 0.8905 | 5,377 | 2,242 | 834 | 13,171 |
| **HBOS** | `9.2875` | 84.58% | 85.00% | 92.51% | 0.8860 | **0.9166** | 5,333 | 2,286 | 1,049 | 12,956 |
| **Autoencoder** | `1.4378` | 81.71% | 79.31% | 97.08% | 0.8730 | 0.6916 | 4,072 | 3,547 | 409 | 13,596 |
| **Isolation Forest** | `-0.0521` | 80.06% | 79.76% | 92.74% | 0.8576 | 0.8186 | 4,324 | 3,295 | 1,017 | 12,988 |
| **LOF** | `0.9999` | 71.84% | 69.93% | **99.16%** | 0.8202 | 0.7563 | 1,647 | 5,972 | 117 | 13,888 |
| **Deep SVDD** | `0.0004` | 69.50% | 69.10% | 95.72% | 0.8026 | 0.6880 | 1,623 | 5,996 | 599 | 13,406 |

![Clean Baseline ROC Curves and Recall vs F1-Score](results/plots/03_clean_baseline_comparison.png)

---

### Adversarial Evaluation Matrix (7 × 4)

Evaluated on **2,500 malware test samples** per attack.
- **Adv. Recall (%)**: percentage of attacked malware still flagged as malware (higher is better).
- **Conditional ASR (%)**: percentage of *previously detected* malware that successfully evaded detection after perturbation (lower is more robust).

Source: [`results/cross_model_evaluation_matrix.csv`](results/cross_model_evaluation_matrix.csv)

| Model | Attack | Adv. Recall (%) | Conditional ASR (%) |
| :--- | :--- | :---: | :---: |
| Isolation Forest | FGSM | 93.76 | 0.64 |
| Isolation Forest | PGD | 93.76 | 0.60 |
| Isolation Forest | MalGAN | 93.20 | 0.90 |
| Isolation Forest | CW | 93.24 | 0.64 |
| **One-Class SVM** | FGSM | 96.44 | **0.00** |
| **One-Class SVM** | PGD | 96.44 | **0.00** |
| **One-Class SVM** | MalGAN | 96.44 | **0.00** |
| **One-Class SVM** | CW | 96.44 | **0.00** |
| LOF | FGSM | 99.60 | 0.08 |
| LOF | PGD | 99.60 | 0.08 |
| LOF | MalGAN | 99.44 | 0.24 |
| LOF | CW | 99.68 | 0.08 |
| HBOS | FGSM | 100.00 | 0.00 |
| HBOS | PGD | 99.92 | 0.09 |
| HBOS | MalGAN | 96.76 | 1.04 |
| HBOS | CW | 97.28 | 1.65 |
| Fuzzy Logic | FGSM | 94.08 | 0.97 |
| Fuzzy Logic | PGD | 94.00 | 1.06 |
| Fuzzy Logic | MalGAN | 94.48 | 0.47 |
| Fuzzy Logic | CW | 93.92 | 0.89 |
| Autoencoder | FGSM | 97.64 | 0.04 |
| Autoencoder | PGD | 97.64 | 0.04 |
| Autoencoder | MalGAN | 97.64 | 0.04 |
| Autoencoder | CW | 97.60 | 0.08 |
| Deep SVDD | FGSM | 92.96 | 4.40 |
| Deep SVDD | PGD | 93.08 | 4.65 |
| Deep SVDD | MalGAN | 92.52 | 4.61 |
| Deep SVDD | CW | 92.36 | 4.99 |

![7x4 Attack Success Rate Heatmap](results/plots/04_final_robustness_heatmap.png)

---

### Model Robustness Ranking

Source: [`results/model_robustness_ranking.csv`](results/model_robustness_ranking.csv)

| Rank | Model | Mean ASR (%) | Mean Adv. Recall (%) |
| :---: | :--- | :---: | :---: |
| 1 | **One-Class SVM** | **0.00%** | 96.44% |
| 2 | **Autoencoder** | 0.05% | 97.63% |
| 3 | **LOF** | 0.12% | **99.58%** |
| 4 | **HBOS** | 0.69% | 98.49% |
| 5 | **Isolation Forest** | 0.70% | 93.49% |
| 6 | **Fuzzy Logic** | 0.85% | 94.12% |
| 7 | **Deep SVDD** | 4.66% | 92.73% |

![Model Robustness Ranking](results/plots/04_robustness_ranking.png)

---

### Attack Effectiveness Summary

Aggregated across all 7 detection models from [`results/cross_model_evaluation_matrix.csv`](results/cross_model_evaluation_matrix.csv):

| Attack | Mean ASR (%) | Mean Adv. Recall (%) |
| :--- | :---: | :---: |
| **Carlini & Wagner (C&W)** | **1.19%** | 95.79% |
| **MalGAN** | 1.04% | 95.78% |
| **PGD (10-step)** | 0.93% | 96.35% |
| **FGSM** | 0.88% | 96.35% |

![Adversarial Recall by Model and Average ASR by Attack](results/plots/05_attack_effectiveness.png)

---

### Fresh Execution Verification

The complete end-to-end pipeline was re-executed from scratch on **Python 3.14.6** (`scikit-learn 1.9.1`, `numpy 2.5.5`, `pandas 2.3.3`, `scipy 1.18.1`, `matplotlib 3.11.1`, `seaborn 0.13.2`, `joblib 1.6.0`) in **33.79 seconds**:

- **Clean baseline metrics** reproduced identically across all 7 models (exact match on Accuracy, Precision, Recall, F1-Score, AUC-ROC, and calibrated thresholds).
- **Per-model training times:** Fuzzy Logic (`0.42s`), HBOS (`0.50s`), Isolation Forest (`3.00s`), Autoencoder (`3.65s`), LOF (`4.77s`), Deep SVDD (`4.77s`), One-Class SVM (`9.16s`).
- **Attack generation times (2,500 samples):** FGSM (`0.02s`), C&W (`0.03s`), PGD (`0.24s`), MalGAN (`0.25s`).
- **Model Ranking (re-run Mean ASR %):** One-Class SVM `0.00%` · Autoencoder `0.06%` · LOF `0.14%` · HBOS `0.69%` · Isolation Forest `0.71%` · Fuzzy Logic `0.84%` · Deep SVDD `4.67%` *(minor ±0.02% variation vs. saved CSV due to environment/library version differences; rankings are identical).*
- **Attack Summary (re-run Mean ASR %):** C&W `1.18%` · MalGAN `1.04%` · PGD `0.96%` · FGSM `0.88%`.
- **PE Constraint Verification (all 4 attacks):**

| Attack | Max `L∞` Perturbation (scaled) | Mean `L₂` Perturbation (scaled) | Immutable Fields Intact (`0, 6, 8`) | Section Entropy (`Max ≥ Mean`) | Resource Entropy (`Max ≥ Mean ≥ Min`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **FGSM** | 6.2181 | 1.1293 | `True` | `True` | `True` |
| **PGD** | 6.2181 | 1.1348 | `True` | `True` | `True` |
| **MalGAN** | 6.2804 | 0.9608 | `True` | `True` | `True` |
| **C&W** | 6.3076 | 0.9706 | `True` | `True` | `True` |

> **Why is `L∞` ~6.2 when `epsilon=0.15`?** After perturbing in scaled space, `apply_pe_constraints()` enforces entropy ordering invariants (`SectionsMaxEntropy ≥ SectionsMeanEntropy`, `ResourcesMaxEntropy ≥ ResourcesMeanEntropy ≥ ResourcesMinEntropy`). When a sample's entropy columns violate ordering after scaling or perturbation, projection snaps the dependent column to restore a valid PE invariant.

---

## Key Findings & Observations

1. **RBF Margin vs. Tight Hypersphere:** **One-Class SVM** (`0.00%` ASR, `0.9180` F1) combines the strongest clean accuracy with zero black-box transferability under these PE-constrained perturbations, whereas **Deep SVDD** (`4.66%` mean ASR, `0.6880` AUC-ROC) suffers from a very tight calibrated radius (`0.0004`) that allows small surrogate-guided shifts to pull malware inside the safe sphere.
2. **Recall–Precision Trade-off:** **LOF** (`99.16%` clean recall) and **Deep SVDD** (`95.72%`) achieve high malware recall at the cost of higher false positives (`5,972` and `5,996` FPs on clean test data). **One-Class SVM**, **Fuzzy Logic**, and **HBOS** provide the best overall balance.
3. **Histogram Sensitivity Anomaly (HBOS):** On the 2,500-sample malware target subset, HBOS clean recall was `92.40%`, yet jumped to **100.00%** under FGSM and **99.92%** under PGD. Small uniform perturbations nudged previously missed malware samples into sparse/low-density histogram bins, inadvertently *increasing* their anomaly score.
4. **Constrained Transferability:** Enforcing Windows PE invariants significantly limits black-box evasion rates across non-differentiable detectors (average ASR ≤ `1.19%`), demonstrating the importance of domain-realistic threat modeling over unconstrained `Lₚ` perturbations.

---

## Optional: Build Presentation Deck

This repository also includes a zero-dependency PowerPoint builder ([`build_ppt.py`](build_ppt.py)) that generates a Beamer-styled 18-slide `.pptx` summary using only Python's standard library:

```bash
python build_ppt.py
# Outputs: Malware_Detection_Presentation.pptx
```

---

## Future Work

- **Adversarial Hardening:** Retrain neural detectors (Deep SVDD, Autoencoder) with bounded PE-constrained adversarial samples to close the 4.66% robustness gap.
- **White-Box & Adaptive Attacks:** Benchmark gradient-free black-box attacks (e.g., boundary / genetic / query-based attacks) directly against non-differentiable models without relying solely on a single MLP surrogate.
- **Multi-Modal & External Benchmarks:** Combine static PE headers with dynamic API call sequences and validate across larger datasets such as **EMBER** and **BODMAS**.
