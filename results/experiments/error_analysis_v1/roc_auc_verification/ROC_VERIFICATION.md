# ROC / AUC verification

Refitted models of the pilot (arm A, 58 and 20 features), recomputed independently from per-flow predictions. See `scripts/verify_roc_auc.py`.

**29 of 29 checks passed.**

| scope | check | result | detail |
|---|---|---|---|
| A58 (seed 42) | number of test flows | PASS | 440580 predictions, pilot n_test 440580, test frame 440580 |
| A58 (seed 42) | class counts equal the test frame | PASS | DDoS=22835; DoS GoldenEye=1817; DoS Hulk=38033; DoS Slowhttptest=418; DoS Slowloris=927; FTP-Patator=954; Normal=344301; Portscan=30584; SSH-Patator=711 |
| A58 (seed 42) | probability columns follow the class mapping | PASS | ['DDoS', 'DoS GoldenEye', 'DoS Hulk', 'DoS Slowhttptest', 'DoS Slowloris', 'FTP-Patator', 'Normal', 'Portscan', 'SSH-Patator'] |
| A58 (seed 42) | rows sum to 1 | PASS | max |sum-1| = 8.83e-08 |
| A58 (seed 42) | argmax equals the predicted class | PASS | 0 disagreements |
| A58 (seed 42) | true-class column has the highest mean probability | PASS | mean p(true class) per class: DDoS 0.998, DoS GoldenEye 0.997, DoS Hulk 1.000, DoS Slowhttptest 0.573, DoS Slowloris 0.699, FTP-Patator 1.000, Normal 0.992, Portscan 0.998, SSH-Patator 0.957 |
| A58 (seed 42) | confusion matrix equals the pilot's, cell for cell | PASS | 0 differing cells of 81 |
| A58 (seed 42) | per-class precision and recall equal the pilot's | PASS | max |difference| 4.71e-05 |
| A58 (seed 42) | ROC-AUC: sklearn = rank statistic written out here | PASS | max gap 1.11e-16 |
| A58 (seed 42) | ROC-AUC: sklearn = trapezoid on the ROC curve | PASS | max gap 0.00e+00 |
| A58 (seed 42) | ROC-AUC equals the pilot's recorded per-class values | PASS | max gap 4.48e-05 (the pilot rounds to 4 decimals) |
| A58 (seed 42) | macro ROC-AUC equals the pilot's | PASS | 0.99993 vs recorded 0.99990 |
| A58 (seed 42) | PR-AUC (average precision) equals the pilot's | PASS | max gap 4.88e-05 |
| A58 (seed 42) | stored ROC curves reproduce the exact AUC | PASS | max AUC gap of the thinned curves 8.72e-06 |
| A20 (seed 42) | number of test flows | PASS | 440580 predictions, pilot n_test 440580, test frame 440580 |
| A20 (seed 42) | class counts equal the test frame | PASS | DDoS=22835; DoS GoldenEye=1817; DoS Hulk=38033; DoS Slowhttptest=418; DoS Slowloris=927; FTP-Patator=954; Normal=344301; Portscan=30584; SSH-Patator=711 |
| A20 (seed 42) | probability columns follow the class mapping | PASS | ['DDoS', 'DoS GoldenEye', 'DoS Hulk', 'DoS Slowhttptest', 'DoS Slowloris', 'FTP-Patator', 'Normal', 'Portscan', 'SSH-Patator'] |
| A20 (seed 42) | rows sum to 1 | PASS | max |sum-1| = 8.83e-08 |
| A20 (seed 42) | argmax equals the predicted class | PASS | 0 disagreements |
| A20 (seed 42) | true-class column has the highest mean probability | PASS | mean p(true class) per class: DDoS 0.999, DoS GoldenEye 0.997, DoS Hulk 1.000, DoS Slowhttptest 0.471, DoS Slowloris 0.695, FTP-Patator 0.992, Normal 0.991, Portscan 0.998, SSH-Patator 0.956 |
| A20 (seed 42) | confusion matrix equals the pilot's, cell for cell | PASS | 0 differing cells of 81 |
| A20 (seed 42) | per-class precision and recall equal the pilot's | PASS | max |difference| 4.82e-05 |
| A20 (seed 42) | ROC-AUC: sklearn = rank statistic written out here | PASS | max gap 1.11e-16 |
| A20 (seed 42) | ROC-AUC: sklearn = trapezoid on the ROC curve | PASS | max gap 0.00e+00 |
| A20 (seed 42) | ROC-AUC equals the pilot's recorded per-class values | PASS | max gap 3.43e-05 (the pilot rounds to 4 decimals) |
| A20 (seed 42) | macro ROC-AUC equals the pilot's | PASS | 0.99978 vs recorded 0.99980 |
| A20 (seed 42) | PR-AUC (average precision) equals the pilot's | PASS | max gap 4.89e-05 |
| A20 (seed 42) | stored ROC curves reproduce the exact AUC | PASS | max AUC gap of the thinned curves 2.85e-04 |
| A58 + A20, seeds 42-46 | recorded per-class ROC-AUC reproduced for every seed | PASS | max gap 4.94e-05 over 10 fits |

## Why a class can have ROC-AUC near 1 and low recall

ROC-AUC asks whether a class's flows get higher scores than all other flows; recall at the decision threshold asks how many of them are *called* that class. With 440,580 test flows, a class with a few hundred flows has almost 440,000 negatives, so a false-positive RATE of 0.1% is already hundreds of false positives, as many as the class has true flows: the ROC curve (whose x axis is that rate) looks perfect while the precision is poor. Precision-recall curves, which count false positives against true positives, show the real difficulty.

| class | positives | negatives | ROC-AUC | PR-AUC | recall @ argmax | precision @ argmax | FPR @ argmax | TPR @ FPR 1e-3 | precision @ recall 0.8 | main false-positive sources |
|---|---|---|---|---|---|---|---|---|---|---|
| DoS Slowhttptest | 418 | 440162 | 0.9996 | 0.734 | 0.500 | 0.427 | 0.00064 | 0.935 | 0.545 | DoS GoldenEye=6; DoS Hulk=1; DoS Slowloris=272; Normal=1 |
| DoS Slowloris | 927 | 439653 | 0.9999 | 0.953 | 0.695 | 0.921 | 0.00013 | 1.000 | 0.851 | DDoS=4; DoS Slowhttptest=50; SSH-Patator=1 |
| Portscan | 30584 | 409996 | 1.0000 | 0.999 | 0.998 | 0.916 | 0.00687 | 0.991 | 1.000 | Normal=2815 |

![roc vs recall](roc_vs_recall.png)
