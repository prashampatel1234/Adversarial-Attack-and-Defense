# Changes needed in the paper

All numbers come from `python run_all.py` (seed 42 unless stated). ASR is the share of malware detected before the attack that is labelled benign after it. A corrected copy of the Word paper (v5) has these changes in yellow. The original v4 file was not edited.

## 1. Main points

1. **The old attack results were not valid.** About 73-80% of the old attacked samples broke a PE rule, and about 40% of the FGSM and PGD samples exceeded epsilon. The old "C&W" and "MalGAN" were single gradient steps. All four attacks have been redone.
2. **At epsilon 0.15 the attacks are weak even against the surrogate they were built on.** FGSM, PGD and MalGAN evade it about 3% of the time. Low ASR on the detectors is therefore weak evidence that the detectors are robust.
3. **Most attack and detector pairs are no better than random noise.** Only 9 of 28 pairs beat noise of the same size after correcting for multiple tests, and only 3 of 28 once repeated samples are removed (section 11).
4. **The Autoencoder is not robust.** Transfer attacks reach at most 0.33%, but PGD using its own gradient reaches 23.3% at the same epsilon.
5. **One-Class SVM's 0% ASR holds only for small changes.** It is best explained by feature scaling (section 6). Setting the single feature `Characteristics` to its benign median evades it 90% of the time (section 12).
6. **The C&W result is new and matters most.** It has no epsilon limit, evades the surrogate every time, and reaches 13.72% on Fuzzy Logic with seed 42. The five-seed mean is 10.73%, so report both.

## 2. Clean results (unchanged)

Test set: 21,624 files (7,619 benign, 14,005 malware).

| Model | Threshold | Accuracy | Recall | Precision | F1 | AUC |
|---|---|---|---|---|---|---|
| One-Class SVM | -0.0265 | 0.8891 | 0.9589 | 0.8805 | 0.9180 | 0.8636 |
| Fuzzy Logic | 0.3679 | 0.8578 | 0.9404 | 0.8545 | 0.8954 | 0.8905 |
| HBOS | 9.2875 | 0.8458 | 0.9251 | 0.8500 | 0.8860 | 0.9166 |
| Autoencoder | 1.4378 | 0.8171 | 0.9708 | 0.7931 | 0.8730 | 0.6916 |
| Isolation Forest | -0.0521 | 0.8006 | 0.9274 | 0.7976 | 0.8576 | 0.8186 |
| LOF | 0.9999 | 0.7184 | 0.9916 | 0.6993 | 0.8202 | 0.7563 |
| Deep SVDD | 0.0004 | 0.6950 | 0.9572 | 0.6910 | 0.8026 | 0.6880 |

A baseline that labels every file as malware gets accuracy 0.6477, recall 1.0 and **F1 0.7862**. Deep SVDD (0.8026) and LOF (0.8202) are only slightly better. The paper should report this baseline next to F1.

## 3. Main 7 x 4 matrix

ASR (%):

| Model | FGSM | PGD | MalGAN | C&W | Mean |
|---|---|---|---|---|---|
| One-Class SVM | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| HBOS | 0.00 | 0.00 | 0.04 | 0.04 | 0.02 |
| Autoencoder | 0.25 | 0.25 | 0.33 | 0.21 | 0.26 |
| Isolation Forest | 0.56 | 0.56 | 0.64 | 1.58 | 0.84 |
| LOF | 0.20 | 0.20 | 0.12 | 4.90 | 1.36 |
| Fuzzy Logic | 1.27 | 1.27 | 2.03 | 13.72 | 4.57 |
| Deep SVDD | 5.62 | 4.69 | 5.41 | 7.75 | 5.87 |

Recall after the attack (%), with clean recall on the same 2,500 samples:

| Model | Clean | FGSM | PGD | MalGAN | C&W |
|---|---|---|---|---|---|
| One-Class SVM | 96.44 | 96.44 | 96.44 | 96.44 | 96.44 |
| HBOS | 92.40 | 100.00 | 100.00 | 99.96 | 98.40 |
| Autoencoder | 97.52 | 97.28 | 97.28 | 97.20 | 97.40 |
| Isolation Forest | 93.40 | 93.56 | 93.56 | 93.56 | 92.36 |
| LOF | 99.52 | 99.40 | 99.44 | 99.52 | 94.92 |
| Fuzzy Logic | 94.48 | 93.36 | 93.36 | 92.56 | 81.60 |
| Deep SVDD | 95.44 | 90.72 | 91.72 | 91.44 | 89.04 |

Figures: `04_final_robustness_heatmap.png`, `04_robustness_ranking.png`.

The ranking orders detectors by their response to transferred attacks only. Differences between the top places are a handful of samples, so they should not be read as a real order. Direct attacks give a different order (section 11): HBOS is second here but reaches 7.67% when attacked directly.

## 4. Old and new ASR (%)

| Model | FGSM old | FGSM new | PGD old | PGD new | MalGAN old | MalGAN new | C&W old | C&W new | Mean old | Mean new |
|---|---|---|---|---|---|---|---|---|---|---|
| One-Class SVM | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| HBOS | 0.00 | 0.00 | 0.09 | 0.00 | 1.04 | 0.04 | 1.65 | 0.04 | 0.69 | 0.02 |
| Autoencoder | 0.04 | 0.25 | 0.08 | 0.25 | 0.04 | 0.33 | 0.08 | 0.21 | 0.06 | 0.26 |
| Isolation Forest | 0.64 | 0.56 | 0.64 | 0.56 | 0.90 | 0.64 | 0.64 | 1.58 | 0.71 | 0.84 |
| LOF | 0.08 | 0.20 | 0.16 | 0.20 | 0.24 | 0.12 | 0.08 | 4.90 | 0.14 | 1.36 |
| Fuzzy Logic | 0.93 | 1.27 | 1.06 | 1.27 | 0.47 | 2.03 | 0.89 | 13.72 | 0.84 | 4.57 |
| Deep SVDD | 4.44 | 5.62 | 4.69 | 4.69 | 4.61 | 5.41 | 4.95 | 7.75 | 4.67 | 5.87 |

Figure: `07_old_vs_new_asr.png`.

What changed:

- **Constraints.** The old code compared entropy columns after scaling, where each column has a different centre and width, so "Max >= Mean" had no meaning. It also skipped the checks for negative values and entropy above 8. This moved features by up to 6.2 scaled units. Applying only that faulty step, with no attack, already gave Deep SVDD an ASR of 1.68%.
- **Epsilon.** It is now applied together with the constraints. No sample exceeds it.
- **FGSM and PGD.** Exact gradients replace finite differences. For 8.6% of the targets the old gradient was exactly zero because the surrogate's output was saturated, so FGSM did not move them. PGD now has its own seed.
- **C&W.** It was one gradient step of fixed length. It is now an iterative optimisation with a search over c. This causes most of the increase for Fuzzy Logic and LOF.
- **MalGAN.** The old generator was trained only on test samples and then never used. It is now a real generator trained on validation malware only.

The old simplified versions with correct constraints, for comparison only:

| Model | Old simplified C&W | Old simplified MalGAN | Old constraint bug alone (no attack) |
|---|---|---|---|
| One-Class SVM | 0.00 | 0.00 | 0.00 |
| HBOS | 1.43 | 0.74 | 0.43 |
| Autoencoder | 0.16 | 0.12 | 0.04 |
| Isolation Forest | 0.60 | 0.86 | 0.13 |
| LOF | 0.16 | 0.56 | 0.08 |
| Fuzzy Logic | 1.06 | 0.68 | 0.04 |
| Deep SVDD | 4.23 | 3.48 | 1.68 |
| Surrogate | 1.84 | 1.39 | 0.04 |

## 5. Extra experiments

### 5.1 Do the attacks work on the surrogate?

| Attack | ASR | CI_Low | CI_High |
|---|---|---|---|
| FGSM | 2.99 | 2.38 | 3.74 |
| PGD | 3.03 | 2.42 | 3.79 |
| MalGAN | 2.95 | 2.35 | 3.70 |
| C&W | 100.00 | 99.84 | 100.00 |

### 5.2 Attacks against random noise

FGSM, PGD and MalGAN are compared with random +/-epsilon noise. C&W is compared with random noise of the same L2 size per sample; projection makes that noise slightly smaller. "p" is a paired exact McNemar test and "Holm p" corrects for 28 comparisons. Figure: `05_attack_effectiveness.png`.

| Model | Attack | Attack ASR | Noise ASR | p | Holm p | Beats noise |
|---|---|---|---|---|---|---|
| Isolation Forest | FGSM | 0.56 | 0.81 | 0.327 | 1.000 | no |
| Isolation Forest | PGD | 0.56 | 0.81 | 0.327 | 1.000 | no |
| Isolation Forest | MalGAN | 0.64 | 0.81 | 0.572 | 1.000 | no |
| Isolation Forest | C&W | 1.58 | 0.69 | 0.002 | 0.049 | yes |
| One-Class SVM | FGSM | 0.00 | 0.00 | 1.000 | 1.000 | no |
| One-Class SVM | PGD | 0.00 | 0.00 | 1.000 | 1.000 | no |
| One-Class SVM | MalGAN | 0.00 | 0.00 | 1.000 | 1.000 | no |
| One-Class SVM | C&W | 0.00 | 0.00 | 1.000 | 1.000 | no |
| LOF | FGSM | 0.20 | 0.36 | 0.344 | 1.000 | no |
| LOF | PGD | 0.20 | 0.36 | 0.344 | 1.000 | no |
| LOF | MalGAN | 0.12 | 0.36 | 0.109 | 1.000 | no |
| LOF | C&W | 4.90 | 2.01 | <0.001 | <0.001 | yes |
| HBOS | FGSM | 0.00 | 0.13 | 0.250 | 1.000 | no |
| HBOS | PGD | 0.00 | 0.13 | 0.250 | 1.000 | no |
| HBOS | MalGAN | 0.04 | 0.13 | 0.625 | 1.000 | no |
| HBOS | C&W | 0.04 | 0.13 | 0.625 | 1.000 | no |
| Fuzzy Logic | FGSM | 1.27 | 0.59 | 0.002 | 0.049 | yes |
| Fuzzy Logic | PGD | 1.27 | 0.59 | 0.004 | 0.067 | before correction only |
| Fuzzy Logic | MalGAN | 2.03 | 0.59 | <0.001 | <0.001 | yes |
| Fuzzy Logic | C&W | 13.72 | 1.31 | <0.001 | <0.001 | yes |
| Autoencoder | FGSM | 0.25 | 0.12 | 0.375 | 1.000 | no |
| Autoencoder | PGD | 0.25 | 0.12 | 0.375 | 1.000 | no |
| Autoencoder | MalGAN | 0.33 | 0.12 | 0.125 | 1.000 | no |
| Autoencoder | C&W | 0.21 | 2.67 | <0.001 | <0.001 | no |
| Deep SVDD | FGSM | 5.62 | 3.35 | <0.001 | <0.001 | yes |
| Deep SVDD | PGD | 4.69 | 3.35 | <0.001 | 0.003 | yes |
| Deep SVDD | MalGAN | 5.41 | 3.35 | <0.001 | <0.001 | yes |
| Deep SVDD | C&W | 7.75 | 5.32 | <0.001 | <0.001 | yes |
| Surrogate | FGSM | 2.99 | 0.45 | <0.001 | - | yes (not in correction) |
| Surrogate | PGD | 3.03 | 0.45 | <0.001 | - | yes (not in correction) |
| Surrogate | MalGAN | 2.95 | 0.45 | <0.001 | - | yes (not in correction) |
| Surrogate | C&W | 100.00 | 5.57 | <0.001 | - | yes (not in correction) |

**No better than random noise after correction:**

- One-Class SVM and HBOS: all four attacks.
- Autoencoder: all four attacks. C&W is significantly *worse* than noise of the same size.
- Isolation Forest and LOF: FGSM, PGD and MalGAN.
- Fuzzy Logic: PGD (p = 0.004 before correction, 0.067 after).

**Weak even though significant:** Isolation Forest with C&W (Holm p = 0.049), and LOF with C&W, which depends heavily on the seed (section 5.5).

### 5.3 Baselines (ASR %)

| Model | No attack | Constraints only | Uniform noise | Sign noise | L2-matched noise (C&W) |
|---|---|---|---|---|---|
| One-Class SVM | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| HBOS | 0.00 | 0.00 | 0.35 | 0.13 | 0.13 |
| Autoencoder | 0.00 | 0.00 | 0.12 | 0.12 | 2.67 |
| Isolation Forest | 0.00 | 0.00 | 0.86 | 0.81 | 0.69 |
| LOF | 0.00 | 0.00 | 0.28 | 0.36 | 2.01 |
| Fuzzy Logic | 0.00 | 0.00 | 0.55 | 0.59 | 1.31 |
| Deep SVDD | 0.00 | 0.00 | 2.51 | 3.35 | 5.32 |
| Surrogate | 0.00 | 0.00 | 0.16 | 0.45 | 5.57 |

"Constraints only" is 0 because every clean sample is already valid.

### 5.4 Epsilon sweep (ASR %)

PGD uses alpha = epsilon / 5. Figure: `06_epsilon_sweep.png`.

| Model | Attack | 0.05 | 0.15 | 0.3 | 0.5 | 1.0 |
|---|---|---|---|---|---|---|
| One-Class SVM | FGSM | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| One-Class SVM | MalGAN | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| One-Class SVM | PGD | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| One-Class SVM | Sign noise | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| HBOS | FGSM | 1.73 | 0.00 | 0.00 | 0.00 | 3.03 |
| HBOS | MalGAN | 2.03 | 0.04 | 0.00 | 0.00 | 0.00 |
| HBOS | PGD | 1.73 | 0.00 | 0.00 | 0.00 | 0.61 |
| HBOS | Sign noise | 0.61 | 0.13 | 0.04 | 0.00 | 0.22 |
| Autoencoder | FGSM | 0.12 | 0.25 | 0.49 | 0.49 | 0.86 |
| Autoencoder | MalGAN | 0.08 | 0.33 | 0.74 | 0.94 | 0.37 |
| Autoencoder | PGD | 0.12 | 0.25 | 0.49 | 0.57 | 0.37 |
| Autoencoder | Sign noise | 0.04 | 0.12 | 2.75 | 3.49 | 2.17 |
| Isolation Forest | FGSM | 0.81 | 0.56 | 1.93 | 0.17 | 0.94 |
| Isolation Forest | MalGAN | 0.34 | 0.64 | 0.99 | 0.47 | 0.26 |
| Isolation Forest | PGD | 0.60 | 0.56 | 0.64 | 0.21 | 0.56 |
| Isolation Forest | Sign noise | 0.64 | 0.81 | 0.69 | 0.56 | 0.26 |
| LOF | FGSM | 0.12 | 0.20 | 0.52 | 4.94 | 5.39 |
| LOF | MalGAN | 0.12 | 0.12 | 0.48 | 4.94 | 5.39 |
| LOF | PGD | 0.12 | 0.20 | 0.52 | 4.94 | 5.39 |
| LOF | Sign noise | 0.20 | 0.36 | 0.88 | 2.73 | 2.69 |
| Fuzzy Logic | FGSM | 0.64 | 1.27 | 4.11 | 4.83 | 3.73 |
| Fuzzy Logic | MalGAN | 0.80 | 2.03 | 5.00 | 5.42 | 1.82 |
| Fuzzy Logic | PGD | 0.64 | 1.27 | 4.28 | 5.25 | 6.52 |
| Fuzzy Logic | Sign noise | 0.21 | 0.59 | 1.31 | 2.07 | 1.74 |
| Deep SVDD | FGSM | 3.60 | 5.62 | 7.92 | 8.89 | 14.96 |
| Deep SVDD | MalGAN | 3.90 | 5.41 | 6.83 | 6.62 | 9.05 |
| Deep SVDD | PGD | 3.60 | 4.69 | 6.50 | 6.33 | 13.45 |
| Deep SVDD | Sign noise | 2.22 | 3.35 | 4.74 | 6.54 | 7.96 |
| Surrogate | FGSM | 0.61 | 2.99 | 9.21 | 18.14 | 63.43 |
| Surrogate | MalGAN | 0.61 | 2.95 | 9.25 | 19.70 | 62.16 |
| Surrogate | PGD | 0.61 | 3.03 | 9.66 | 20.19 | 65.77 |
| Surrogate | Sign noise | 0.00 | 0.45 | 1.27 | 2.21 | 7.29 |

ASR on the surrogate rises steadily to about 62-66% at epsilon 1.0, so the attacks work when given room. It does not rise steadily on the detectors. For the Autoencoder, noise beats every transfer attack from epsilon 0.3 upwards. Most of these attacks do not transfer well.

### 5.5 Five seeds (42-46), ASR % as mean ± standard deviation

Each seed retrains the surrogate and the random attacks. The detectors stay fixed.

| Model | FGSM | PGD | MalGAN | C&W | Uniform noise | Sign noise | L2-matched noise (C&W) |
|---|---|---|---|---|---|---|---|
| One-Class SVM | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| HBOS | 0.01 ± 0.02 | 0.01 ± 0.02 | 0.03 ± 0.02 | 0.10 ± 0.17 | 0.48 ± 0.16 | 0.10 ± 0.06 | 0.08 ± 0.04 |
| Autoencoder | 0.31 ± 0.06 | 0.30 ± 0.05 | 0.39 ± 0.08 | 0.30 ± 0.13 | 0.10 ± 0.02 | 0.17 ± 0.07 | 2.53 ± 0.30 |
| Isolation Forest | 0.76 ± 0.68 | 0.72 ± 0.30 | 0.85 ± 0.59 | 1.77 ± 1.11 | 0.74 ± 0.16 | 0.87 ± 0.17 | 0.60 ± 0.09 |
| LOF | 0.39 ± 0.55 | 0.47 ± 0.43 | 0.39 ± 0.52 | 2.34 ± 1.79 | 0.26 ± 0.04 | 0.35 ± 0.10 | 2.00 ± 0.24 |
| Fuzzy Logic | 1.45 ± 0.34 | 1.46 ± 0.30 | 1.61 ± 0.39 | 10.73 ± 3.67 | 0.40 ± 0.10 | 0.69 ± 0.10 | 1.77 ± 0.36 |
| Deep SVDD | 5.85 ± 1.03 | 5.67 ± 0.91 | 5.50 ± 0.69 | 7.95 ± 0.27 | 2.48 ± 0.07 | 3.29 ± 0.24 | 5.57 ± 0.35 |
| Surrogate | 2.22 ± 0.65 | 2.23 ± 0.67 | 2.11 ± 0.68 | 100.00 ± 0.00 | 0.16 ± 0.05 | 0.31 ± 0.08 | 5.81 ± 0.45 |

C&W on LOF ranges from 0.16% to 4.90% across seeds. Seed 42, used in the main matrix, gives the highest value, and the mean is close to that of random noise. C&W on Fuzzy Logic ranges from 4.83% to 13.72%, and seed 42 is again the highest. The paper should give the means next to the main matrix.

### 5.6 Direct attacks on Autoencoder and Deep SVDD (ASR %)

These use the detector's own gradient, so they assume full access to the model. Figure: `08_direct_attacks.png`.

| Model | Attack | 0.05 | 0.15 | 0.3 | 0.5 | 1.0 |
|---|---|---|---|---|---|---|
| Autoencoder | Direct FGSM | 0.33 | 23.05 | 28.22 | 40.61 | 56.40 |
| Autoencoder | Direct PGD | 0.33 | 23.34 | 28.42 | 41.55 | 61.77 |
| Deep SVDD | Direct FGSM | 6.58 | 12.87 | 21.04 | 15.88 | 2.10 |
| Deep SVDD | Direct PGD | 6.66 | 14.12 | 31.77 | 64.38 | 57.59 |

FGSM on Deep SVDD falls at large epsilon because one big step jumps past the small benign region. PGD takes smaller steps and does better.

### 5.7 95% confidence intervals for ASR (Wilson)

| Model | FGSM | PGD | MalGAN | C&W |
|---|---|---|---|---|
| One-Class SVM | 0.00 (0.00-0.16) | 0.00 (0.00-0.16) | 0.00 (0.00-0.16) | 0.00 (0.00-0.16) |
| HBOS | 0.00 (0.00-0.17) | 0.00 (0.00-0.17) | 0.04 (0.01-0.24) | 0.04 (0.01-0.24) |
| Autoencoder | 0.25 (0.11-0.54) | 0.25 (0.11-0.54) | 0.33 (0.17-0.65) | 0.21 (0.09-0.48) |
| Isolation Forest | 0.56 (0.33-0.95) | 0.56 (0.33-0.95) | 0.64 (0.39-1.06) | 1.58 (1.15-2.18) |
| LOF | 0.20 (0.09-0.47) | 0.20 (0.09-0.47) | 0.12 (0.04-0.35) | 4.90 (4.12-5.82) |
| Fuzzy Logic | 1.27 (0.89-1.81) | 1.27 (0.89-1.81) | 2.03 (1.54-2.68) | 13.72 (12.39-15.16) |
| Deep SVDD | 5.62 (4.76-6.61) | 4.69 (3.92-5.62) | 5.41 (4.57-6.39) | 7.75 (6.75-8.90) |
| Surrogate | 2.99 (2.38-3.74) | 3.03 (2.42-3.79) | 2.95 (2.35-3.70) | 100.00 (99.84-100.00) |

The intervals treat samples as independent. Only 1,988 of the 2,500 targets are unique, so the true uncertainty is somewhat larger.

### 5.8 Integer features rounded after the attack (ASR %)

| Model | FGSM | PGD | MalGAN | C&W |
|---|---|---|---|---|
| One-Class SVM | 0.00 | 0.00 | 0.00 | 0.00 |
| HBOS | 0.04 | 0.04 | 0.17 | 0.04 |
| Autoencoder | 0.29 | 0.29 | 0.29 | 0.25 |
| Isolation Forest | 2.01 | 0.51 | 0.51 | 2.10 |
| LOF | 0.16 | 0.16 | 0.12 | 4.94 |
| Fuzzy Logic | 1.02 | 1.02 | 1.35 | 14.35 |
| Deep SVDD | 5.07 | 4.78 | 4.74 | 7.46 |
| Surrogate | 1.76 | 1.80 | 1.80 | 41.48 |

Rounding uses the nearest integer that respects epsilon. On the surrogate, C&W drops from 100% to 41.48%, because its samples stop exactly at the decision boundary. Many integer features cannot change at all at epsilon 0.15: one unit of the OS or subsystem version is 1.0 in scaled units.

### 5.9 Targets that do not also occur in validation malware (ASR %)

849 of the 2,500 targets have the same 15 feature values as a validation malware row. The rows are different, but the surrogate and MalGAN saw identical vectors in training. On the other 1,651:

| Model | FGSM | PGD | MalGAN | C&W |
|---|---|---|---|---|
| One-Class SVM | 0.00 | 0.00 | 0.00 | 0.00 |
| HBOS | 0.00 | 0.00 | 0.06 | 0.06 |
| Autoencoder | 0.37 | 0.37 | 0.44 | 0.31 |
| Isolation Forest | 0.58 | 0.58 | 0.45 | 1.28 |
| LOF | 0.24 | 0.24 | 0.12 | 4.27 |
| Fuzzy Logic | 1.65 | 1.59 | 2.35 | 13.26 |
| Deep SVDD | 2.10 | 1.97 | 2.60 | 3.18 |
| Surrogate | 2.99 | 3.05 | 2.92 | 100.00 |

Deep SVDD drops by more than half, so part of its ASR comes from repeated samples.

### 5.10 Perturbation size and validity (scaled units)

| Set | Attack | Invalid | Over epsilon | Linf median | Linf max | L2 median | L2 mean | L2 max |
|---|---|---|---|---|---|---|---|---|
| Main | FGSM | 0 | 0 | 0.15 | 0.15 | 0.50 | 0.50 | 0.52 |
| Main | PGD | 0 | 0 | 0.15 | 0.15 | 0.50 | 0.49 | 0.52 |
| Main | MalGAN | 0 | 0 | 0.15 | 0.15 | 0.52 | 0.51 | 0.52 |
| Main | C&W | 0 | no limit | 0.96 | 12309.58 | 1.42 | 495.60 | 12310.48 |
| Rounded | FGSM | 0 | 0 | 0.15 | 0.15 | 0.44 | 0.44 | 0.47 |
| Rounded | PGD | 0 | 0 | 0.15 | 0.15 | 0.44 | 0.44 | 0.47 |
| Rounded | MalGAN | 0 | 0 | 0.15 | 0.15 | 0.46 | 0.45 | 0.47 |
| Rounded | C&W | 0 | no limit | 1.00 | 12309.58 | 1.42 | 495.62 | 12310.48 |
| Random | Uniform noise | 0 | 0 | 0.14 | 0.15 | 0.28 | 0.28 | 0.41 |
| Random | Sign noise | 0 | 0 | 0.15 | 0.15 | 0.50 | 0.48 | 0.52 |
| Random | L2-matched noise (C&W) | 0 | no limit | 0.88 | 6212.99 | 1.37 | 268.61 | 8096.75 |

No attacked sample is invalid and none exceeds epsilon, with or without rounding. C&W has no epsilon. Its median L2 size is 1.42, but the mean is far larger because some files have an extreme `CheckSum` and need changes of thousands of units. 8.7% of C&W samples need an L2 change above 10, and only 2.8% stay within 0.15 on every feature. **C&W must not be compared with the other three as if the budgets were equal.**

## 6. Why One-Class SVM shows 0%

`gamma="scale"` depends on the variance of the whole training matrix. `ImageBase` has a few extreme values and supplies 99.05% of that variance, so gamma becomes 3.06e-07 (it would be 1.66e-04 without that column). With such a small gamma the score hardly reacts: random noise at epsilon 0.15 moves it by about 2% of its median distance to the threshold.

| Model | Median distance to threshold | Median score change (noise) | Change / distance |
|---|---|---|---|
| Isolation Forest | 0.0470 | 0.0054 | 11.4% |
| One-Class SVM | 0.0244 | 0.0005 | 1.9% |
| LOF | 0.2734 | 0.0225 | 8.2% |
| HBOS | 7.7237 | 22.9470 | 297.1% |
| Fuzzy Logic | 0.1239 | 0.0113 | 9.1% |
| Autoencoder | 0.8157 | 0.0929 | 11.4% |
| Deep SVDD | 0.0050 | 0.0005 | 9.8% |

This explanation was later tested by retraining with other gammas and by attacking One-Class SVM directly (section 11). The main results still use the original setting. Large changes do evade it (section 12).

HBOS is a different case. Its score does move a lot, but usually upwards, because small changes push values into rare histogram bins.

## 7. Exact method paragraphs

### Data
The dataset has 75,503 benign and 140,849 malware files (216,352 in total) with 15 numeric PE features. 85 feature patterns occur in both classes, and the 116 benign rows with those patterns were removed, leaving 75,387. Benign files were split 80/20 (seed 42), giving 60,309 training files. Twenty percent of the malware (28,170) was held out in the same way; the other 112,679 malware files were not used. The held-out benign and malware files were combined and split in half into 21,624 validation and 21,624 test files, the latter with 14,005 malware. RobustScaler (median and interquartile range) was fitted on the training files only. Attacks target the first 2,500 malware files of the test set.

### Threshold
Each detector gives an anomaly score. The threshold is the one with the best F1 on the labelled validation set, chosen from 100 evenly spaced percentiles between the 1st and 99th. Training uses benign files only, but this step uses labels from both classes, so the full pipeline is not strictly unsupervised.

### Detectors
**One-Class SVM.** RBF kernel, nu = 0.05, gamma = "scale" (3.06e-07 here), trained on a random subset of 10,000 benign training files (seed 42). The score is the negative decision function.

**Autoencoder.** A scikit-learn MLPRegressor with layers 15-32-8-32-15 and ReLU hidden units, trained to reproduce its input. Adam, learning rate 0.001, batch size 200, L2 penalty 0.0001, at most 30 epochs, early stopping on 10% of the training data with patience 5 (it stopped after 22 epochs), seed 42. The score is the mean squared reconstruction error.

**LOF.** 20 neighbours, Euclidean distance, novelty mode, trained on a random subset of 10,000 benign training files (seed 42). The score is the local outlier factor.

**HBOS.** Our own NumPy version. One histogram with 20 equal-width bins per feature, with 0.1 added to each count and densities divided by the largest bin. The score is the sum over features of -log(density + 1e-7). Values outside the training range use the nearest end bin.

**Isolation Forest.** 100 trees, 256 samples per tree, seed 42. The score is the negative decision function.

**Fuzzy Logic.** Our own NumPy version. Each feature has one Gaussian membership function, exp(-z²/2), centred on the benign median with width IQR/1.349 (at least 0.0001). The score is 1 minus the mean membership. There are no fuzzy rules, so "Gaussian membership score" would describe it better.

**Deep SVDD.** A simplified version. An MLPRegressor with layers 15-32-8-8 is trained to output the constant vector 0.1 for benign files, with the same optimiser settings as the Autoencoder; it reached the 30-epoch limit without converging. The score is the squared distance from that vector. Unlike the original method (Ruff et al., 2018), the centre is not computed from the data and bias terms are kept, so the network can collapse to a near-constant output. The paper should say it is simplified.

### Attacks
**Surrogate.** All four attacks use a scikit-learn MLPClassifier with layers 15-32-16-1, ReLU, Adam and 40 epochs, trained on the labelled validation set. Its test accuracy is 95.9%. Gradients are exact and were checked against finite differences. The attacks never query the detectors, so this is a transfer setting.

**Constraints.** Every attacked sample is converted to raw values, projected and scaled back. SizeOfOptionalHeader, Subsystem and SectionsNb cannot change. All features stay at or above 0, the five entropies stay in [0, 8], SectionsMax >= SectionsMean, and ResourcesMin <= ResourcesMean <= ResourcesMax. For FGSM, PGD and MalGAN the epsilon limit is applied in the same projection.

**FGSM.** One step of 0.15 against the sign of the gradient of the surrogate's malware logit, then projection.

**PGD.** One random uniform start within epsilon = 0.15, then **10** steps of alpha = 0.03 with projection after each step. The last step is used.

**C&W.** The L2 attack minimises ||d||² + c·max(logit(x + d), 0), with confidence 0. For each sample, c starts at 0.01, is multiplied by 10 until the attack succeeds, and is then refined by bisection, for 9 rounds in total. Each round runs 300 Adam steps with learning rate 0.05 times max(1, |feature value|). The smallest successful change is kept. Two differences from Carlini and Wagner: samples are projected onto the constraints instead of using a tanh variable, and the surrogate has one logit. Samples the surrogate already calls benign (58 of 2,500) are left unchanged.

**MalGAN-style attack.** A generator with layers 25-64-64-15 (ReLU, tanh output) reads the 15 features, compressed with arcsinh, and 10 uniform noise values. Its output times epsilon = 0.15 is the perturbation. It is trained on the 14,165 validation malware files for 30 epochs (Adam, learning rate 0.001, batch size 256) to minimise -log(1 - D(x)), where D is the surrogate's malware probability. Differences from Hu and Tan (2017): they use binary API features and only add features; they retrain the substitute detector on labels from the black-box detector, while our surrogate is trained once and fixed. The paper should call it "MalGAN-style".

## 8. Corrections

| Item | Wrong or old | Correct |
|---|---|---|
| Benign files | 75,502 | 75,503 |
| Overlap between classes | 85 rows removed | 85 shared patterns = 116 benign rows removed, leaving 75,387 |
| PGD steps | 20 | 10 |
| One-Class SVM and LOF training size | not stated, or 60,309 | 10,000 benign samples each |
| Fuzzy Logic width | not stated | IQR / 1.349 |
| "100% domain validity" | claimed for the old attacks | false then, true for the listed rules now |
| Versions | - | Python 3.14.6, numpy 2.5.5, pandas 2.3.3, scikit-learn 1.9.1, scipy 1.18.1, joblib 1.6.0, torch 2.13.0, matplotlib 3.11.1, seaborn 0.13.2 |

`build_ppt.py` now shows the new results and attack descriptions. Its 7 x 4 table and ranking are read from `results/`.

## 9. Claims

### Supported
- One-Class SVM had the best clean F1 (0.9180), and HBOS the best AUC (0.9166).
- No transferred attack tested here evaded One-Class SVM, up to epsilon 1.0 and including C&W. Direct attacks up to epsilon 1.0 did not either.
- Deep SVDD had the highest mean ASR in the main matrix, and all four attacks beat random noise on it. Part of this comes from repeated samples (section 5.9).
- C&W on the surrogate transfers to Fuzzy Logic clearly better than noise, for every seed.
- Autoencoder and Deep SVDD are much weaker against direct attacks than against transfer attacks.

### Must be weakened
- "One-Class SVM is the most robust model": say it had 0% ASR *under these small, limited attacks*, give the gamma explanation, and report that one large feature change evades it (section 12).
- "PE constraints limit evasion": this was not tested, because there is no run without constraints. Low ASR also has two other causes: a small epsilon and poor transfer.
- "C&W is the strongest attack": only with a much larger, unlimited budget.
- Any ranking of the top detectors: the gaps are too small.
- "Unsupervised": thresholds use labelled malware.

### Must be removed
- "Autoencoder is the robust runner-up".
- Every old ASR number, and the old perturbation table.
- "Every adversarial sample is a valid Windows executable". Only 15 feature values are checked. No PE file was built or run, and changing these features in a real file may not be possible without breaking it.
- Any suggestion that FGSM, PGD or MalGAN at epsilon 0.15 is an effective attack on One-Class SVM, HBOS, Autoencoder, Isolation Forest or LOF. They are no better than random noise there.

## 10. Open questions for the authors

1. **Dataset source, licence, collection dates and labelling method:** TODO: author to confirm. A web search found no page confirming these row counts. One paper listed on ResearchGate reportedly uses a dataset of 216,352 rows and 58 features, and a public script loads a file with matching column names from the GitHub repository `securitylab-repository/malware_classification`, which is no longer available. Neither link could be verified, so do not cite them without checking.
2. **"Defence" in the title (removed in the v5 paper):** no defence method was in the original experiments, and none was added. The title does not look justified without one.
3. **"Adaptive" in the title (removed in the v5 paper):** the original attacks never adapted to a detector. The direct attacks in section 5.6 are white-box attacks on two detectors, not attacks on a defence. A title about "transfer attacks" or "robustness evaluation" would fit better.
4. Why were epsilon 0.15 and these three frozen features chosen? TODO: author to confirm.
5. `CheckSum`, `Characteristics` and `DllCharacteristics` are a checksum and two sets of bit flags. Treating them as continuous numbers is unrealistic. `ImageBase` normally has to be a multiple of 65,536, which is not enforced. Should they be frozen in future work?
6. Is it acceptable that many samples repeat? Only 88,979 of the 140,849 malware rows are unique.
7. One-Class SVM has now been rerun with other gammas and attacked directly (section 11). Should it also be rerun with `ImageBase` clipped?

## 11. Added for paper v6: unique samples, direct attacks, gamma test

Run with `python run_direct.py` (or as part of `run_all.py`). It uses the attacked samples saved in `saved_attacks/`. This section replaces the claims in sections 5.6, 6 and 9 where they differ.

**Unique samples.** 1,646 of the 2,500 targets remain after removing repeats and samples also found in validation malware. Mean ASR: Fuzzy Logic 4.73%, Deep SVDD 2.47%, LOF 1.22%, Isolation Forest 0.72%, Autoencoder 0.37%, HBOS 0.03%, One-Class SVM 0.00%. Only 3 of 28 pairs beat random noise after Holm correction: Fuzzy Logic with MalGAN and C&W, and LOF with C&W. "Deep SVDD is the most vulnerable detector" holds only when repeats are kept.

**Direct attacks at epsilon 0.15, unique samples, ASR (%).** Transfer is the highest of FGSM, PGD and MalGAN. Query and Random are means over five seeds.

| Model | Transfer | Direct PGD | Direct query | Best of 200 random |
|---|---|---|---|---|
| One-Class SVM | 0.00 | 0.00 | 0.00 | 0.00 |
| LOF | 0.24 | - | 1.71 | 1.42 |
| Fuzzy Logic | 2.36 | 6.87 | 6.39 | 4.48 |
| HBOS | 0.06 | - | 7.67 | 1.40 |
| Isolation Forest | 0.58 | - | 9.13 | 5.13 |
| Deep SVDD | 2.61 | 10.77 | 10.82 | 9.36 |
| Autoencoder | 0.44 | 33.69 | 33.10 | 13.70 |

**One-Class SVM and gamma (direct PGD, unique samples).** See `results/extra/svm_gamma_sweep.csv`. Gamma up to 1e-4 keeps ASR below 0.4%. Gamma of 0.001 or more gives over 40% at epsilon 1.0, with lower clean F1. The very small default gamma is therefore the likely main reason for the 0% result.

Files: `unique_targets_matrix.csv`, `unique_attack_vs_noise.csv`, `direct_attacks.csv`, `direct_query_seeds.csv`, `transfer_vs_direct.csv`, `svm_gamma_sweep.csv`, and plots `08_direct_attacks.png`, `09_transfer_vs_direct.png`.

## 12. Large changes: features set to the benign median

Features are set to their benign median with no limit on the change. The PE feature rules still hold and the three frozen features stay fixed. ASR (%):

| Model | All changeable features | All, unique samples | Only `Characteristics` | Only `Characteristics`, unique samples |
|---|---|---|---|---|
| One-Class SVM | 99.75 | 99.62 | 90.21 | 95.24 |
| LOF | 49.48 | 60.00 | 2.33 | 1.71 |
| Fuzzy Logic | 100.00 | 100.00 | 13.59 | 17.12 |
| HBOS | 99.52 | 99.35 | 10.00 | 7.05 |
| Isolation Forest | 99.57 | 99.36 | 15.50 | 14.28 |
| Deep SVDD | 96.14 | 95.67 | 7.59 | 4.40 |
| Autoencoder | 98.85 | 98.75 | 57.71 | 60.14 |

- **No detector is robust to large changes.** LOF resists best, and about half of the malware still evades it.
- **One-Class SVM depends heavily on `Characteristics`.** No other single feature evades it more than 0.05% of the time. The median change is 36.57 scaled units, about 240 times the 0.15 limit, which is why the limited attacks never find it.
- The benign median of `Characteristics` is 8450, which includes the DLL flag. The most common malware value is 258, which does not. The detector may therefore be separating DLLs from EXEs more than benign files from malware. This should be checked before claiming more.
- These are feature values only. Changing this flag in a real program may stop it from running.

File: `feature_reset.csv`, written by `run_all.py` and `run_direct.py`.
