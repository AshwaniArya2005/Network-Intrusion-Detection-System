# Feature-reduction study: results (3 seeds)

Cells: mean ± std over seeds (median; min–max). Unit of replication = seed. Closed-set and open-set results are reported separately. See EXPERIMENT.md for the procedure and deviations.

## Closed-set results (known classes, test split)

### ranked

| arm | tier | seeds | Accuracy | Macro F1 | Normal false-positive rate | ECE (calibration error) |
|---|---|---|---|---|---|---|
| A_decorr | 58 | 3 | 0.9930 ± 0.0007 (med 0.9927; 0.9926–0.9938) | 0.9802 ± 0.0014 (med 0.9809; 0.9786–0.9810) | 0.0079 ± 0.0009 (med 0.0084; 0.0068–0.0084) | 0.0084 ± 0.0009 (med 0.0087; 0.0074–0.0092) |
| A_decorr | 40 | 3 | 0.9930 ± 0.0008 (med 0.9927; 0.9925–0.9939) | 0.9802 ± 0.0022 (med 0.9810; 0.9778–0.9819) | 0.0079 ± 0.0009 (med 0.0084; 0.0069–0.0085) | 0.0072 ± 0.0005 (med 0.0074; 0.0066–0.0075) |
| A_decorr | 30 | 3 | 0.9939 ± 0.0023 (med 0.9926; 0.9925–0.9966) | 0.9806 ± 0.0036 (med 0.9796; 0.9776–0.9845) | 0.0068 ± 0.0029 (med 0.0084; 0.0034–0.0085) | 0.0084 ± 0.0010 (med 0.0083; 0.0075–0.0095) |
| A_decorr | 25 | 3 | 0.9925 ± 0.0001 (med 0.9925; 0.9925–0.9926) | 0.9782 ± 0.0016 (med 0.9776; 0.9771–0.9800) | 0.0085 ± 0.0000 (med 0.0085; 0.0085–0.0085) | 0.0048 ± 0.0000 (med 0.0048; 0.0048–0.0048) |
| A_decorr | 20 | 3 | 0.9923 ± 0.0002 (med 0.9924; 0.9920–0.9924) | 0.9724 ± 0.0066 (med 0.9762; 0.9648–0.9762) | 0.0085 ± 0.0000 (med 0.0085; 0.0085–0.0085) | 0.0055 ± 0.0002 (med 0.0054; 0.0053–0.0057) |
| A_decorr | 15 | 3 | 0.9923 ± 0.0001 (med 0.9923; 0.9923–0.9924) | 0.9758 ± 0.0008 (med 0.9762; 0.9749–0.9763) | 0.0086 ± 0.0000 (med 0.0086; 0.0086–0.0086) | 0.0092 ± 0.0003 (med 0.0093; 0.0089–0.0094) |

## Open-set results (held-out zero-day families; threshold fixed on validation at 5% false-Unknown)

### ranked

| arm | tier | seeds | Zero-day detection rate | Zero-day AUROC | False-Unknown alarm rate (known test flows) |
|---|---|---|---|---|---|
| A_decorr | 58 | 3 | 0.9917 ± 0.0054 (med 0.9898; 0.9875–0.9977) | 0.9892 ± 0.0015 (med 0.9888; 0.9880–0.9909) | 0.0500 ± 0.0072 (med 0.0479; 0.0441–0.0580) |
| A_decorr | 40 | 3 | 0.9947 ± 0.0017 (med 0.9943; 0.9932–0.9966) | 0.9912 ± 0.0001 (med 0.9912; 0.9911–0.9913) | 0.0519 ± 0.0069 (med 0.0483; 0.0476–0.0598) |
| A_decorr | 30 | 3 | 0.9939 ± 0.0006 (med 0.9943; 0.9932–0.9943) | 0.9927 ± 0.0025 (med 0.9920; 0.9907–0.9955) | 0.0505 ± 0.0095 (med 0.0452; 0.0448–0.0614) |
| A_decorr | 25 | 3 | 0.9844 ± 0.0171 (med 0.9943; 0.9647–0.9943) | 0.9927 ± 0.0011 (med 0.9925; 0.9918–0.9939) | 0.0470 ± 0.0072 (med 0.0461; 0.0403–0.0547) |
| A_decorr | 20 | 3 | 0.7178 ± 0.1508 (med 0.6325; 0.6291–0.8919) | 0.9606 ± 0.0083 (med 0.9630; 0.9513–0.9674) | 0.0439 ± 0.0093 (med 0.0423; 0.0356–0.0539) |
| A_decorr | 15 | 3 | 0.2006 ± 0.0769 (med 0.1763; 0.1388–0.2867) | 0.8968 ± 0.0123 (med 0.8916; 0.8880–0.9109) | 0.0459 ± 0.0074 (med 0.0472; 0.0380–0.0526) |

### Zero-day reliability: share of seeds with detection >= 80%

| arm | tier | n_seeds | share_of_seeds | unknown_detection_rate_min | unknown_detection_rate_max |
|---|---|---|---|---|---|
| A_decorr | 58 | 3 | 1.0000 | 0.9875 | 0.9977 |
| A_decorr | 40 | 3 | 1.0000 | 0.9932 | 0.9966 |
| A_decorr | 30 | 3 | 1.0000 | 0.9932 | 0.9943 |
| A_decorr | 25 | 3 | 1.0000 | 0.9647 | 0.9943 |
| A_decorr | 20 | 3 | 0.3333 | 0.6291 | 0.8919 |
| A_decorr | 15 | 3 | 0.0000 | 0.1388 | 0.2867 |

## Error tracking: Normal → Portscan (share of Normal test flows called Portscan)

| arm | tier | n_seeds | rate |
|---|---|---|---|
| A_decorr | 58 | 3 | 0.0079 ± 0.0009 (med 0.0084; 0.0068–0.0084) |
| A_decorr | 40 | 3 | 0.0079 ± 0.0009 (med 0.0084; 0.0069–0.0085) |
| A_decorr | 30 | 3 | 0.0067 ± 0.0029 (med 0.0084; 0.0033–0.0085) |
| A_decorr | 25 | 3 | 0.0084 ± 0.0000 (med 0.0084; 0.0084–0.0085) |
| A_decorr | 20 | 3 | 0.0084 ± 0.0000 (med 0.0084; 0.0084–0.0085) |
| A_decorr | 15 | 3 | 0.0084 ± 0.0000 (med 0.0084; 0.0084–0.0085) |

## Error tracking: Slow DoS (arm A, ranked; share of the class's test flows, confusions of at least 0.5%)

| true | tier | predicted_as | rate |
|---|---|---|---|
| Slow DoS | 58 | Normal | 0.1475 ± 0.0162 (med 0.1442; 0.1331–0.1651) |
| Slow DoS | 58 | Slow DoS | 0.8525 ± 0.0162 (med 0.8558; 0.8349–0.8669) |
| Slow DoS | 40 | Normal | 0.1455 ± 0.0247 (med 0.1323; 0.1301–0.1740) |
| Slow DoS | 40 | Slow DoS | 0.8545 ± 0.0247 (med 0.8677; 0.8260–0.8699) |
| Slow DoS | 30 | Normal | 0.1502 ± 0.0226 (med 0.1457; 0.1301–0.1747) |
| Slow DoS | 30 | Slow DoS | 0.8498 ± 0.0226 (med 0.8543; 0.8253–0.8699) |
| Slow DoS | 25 | Normal | 0.1589 ± 0.0201 (med 0.1636; 0.1368–0.1762) |
| Slow DoS | 25 | Slow DoS | 0.8411 ± 0.0201 (med 0.8364; 0.8238–0.8632) |
| Slow DoS | 20 | Normal | 0.2315 ± 0.0816 (med 0.1844; 0.1844–0.3257) |
| Slow DoS | 20 | Slow DoS | 0.7685 ± 0.0816 (med 0.8156; 0.6743–0.8156) |
| Slow DoS | 15 | Normal | 0.1708 ± 0.0074 (med 0.1703; 0.1636–0.1784) |
| Slow DoS | 15 | Slow DoS | 0.8292 ± 0.0074 (med 0.8297; 0.8216–0.8364) |

## Per-class precision / recall / F1 (arm A, ranked; all classes and arms are in report/per_class_metrics.csv)

| class | tier | precision | recall | F1 |
|---|---|---|---|---|
| Normal | 58 | 0.9990 ± 0.0001 (med 0.9990; 0.9990–0.9991) | 0.9921 ± 0.0009 (med 0.9916; 0.9916–0.9932) | 0.9956 ± 0.0005 (med 0.9953; 0.9953–0.9961) |
| Normal | 40 | 0.9990 ± 0.0001 (med 0.9991; 0.9989–0.9991) | 0.9921 ± 0.0009 (med 0.9916; 0.9915–0.9931) | 0.9955 ± 0.0005 (med 0.9953; 0.9952–0.9961) |
| Normal | 30 | 0.9990 ± 0.0001 (med 0.9990; 0.9989–0.9990) | 0.9932 ± 0.0029 (med 0.9916; 0.9915–0.9966) | 0.9961 ± 0.0015 (med 0.9953; 0.9952–0.9978) |
| Normal | 25 | 0.9990 ± 0.0001 (med 0.9990; 0.9989–0.9991) | 0.9915 ± 0.0000 (med 0.9915; 0.9915–0.9915) | 0.9952 ± 0.0001 (med 0.9952; 0.9952–0.9953) |
| Normal | 20 | 0.9987 ± 0.0003 (med 0.9988; 0.9983–0.9989) | 0.9915 ± 0.0000 (med 0.9915; 0.9915–0.9915) | 0.9951 ± 0.0002 (med 0.9952; 0.9949–0.9952) |
| Normal | 15 | 0.9989 ± 0.0000 (med 0.9989; 0.9989–0.9989) | 0.9914 ± 0.0000 (med 0.9914; 0.9914–0.9914) | 0.9951 ± 0.0000 (med 0.9951; 0.9951–0.9951) |
| Portscan | 58 | 0.9183 ± 0.0088 (med 0.9134; 0.9130–0.9284) | 0.9975 ± 0.0003 (med 0.9977; 0.9971–0.9977) | 0.9562 ± 0.0046 (med 0.9537; 0.9535–0.9615) |
| Portscan | 40 | 0.9181 ± 0.0085 (med 0.9134; 0.9129–0.9279) | 0.9973 ± 0.0003 (med 0.9971; 0.9971–0.9977) | 0.9560 ± 0.0046 (med 0.9534; 0.9534–0.9613) |
| Portscan | 30 | 0.9299 ± 0.0292 (med 0.9133; 0.9128–0.9636) | 0.9973 ± 0.0003 (med 0.9971; 0.9971–0.9977) | 0.9623 ± 0.0154 (med 0.9534; 0.9533–0.9801) |
| Portscan | 25 | 0.9130 ± 0.0002 (med 0.9131; 0.9128–0.9132) | 0.9977 ± 0.0000 (med 0.9977; 0.9977–0.9977) | 0.9535 ± 0.0001 (med 0.9535; 0.9534–0.9536) |
| Portscan | 20 | 0.9130 ± 0.0002 (med 0.9131; 0.9128–0.9131) | 0.9977 ± 0.0000 (med 0.9977; 0.9977–0.9977) | 0.9535 ± 0.0001 (med 0.9535; 0.9534–0.9535) |
| Portscan | 15 | 0.9130 ± 0.0002 (med 0.9131; 0.9128–0.9131) | 0.9978 ± 0.0001 (med 0.9977; 0.9977–0.9979) | 0.9535 ± 0.0002 (med 0.9535; 0.9533–0.9536) |
| Slow DoS | 58 | 0.9865 ± 0.0010 (med 0.9868; 0.9854–0.9873) | 0.8525 ± 0.0162 (med 0.8558; 0.8349–0.8669) | 0.9146 ± 0.0094 (med 0.9160; 0.9046–0.9232) |
| Slow DoS | 40 | 0.9860 ± 0.0012 (med 0.9857; 0.9849–0.9873) | 0.8545 ± 0.0247 (med 0.8677; 0.8260–0.8699) | 0.9154 ± 0.0147 (med 0.9236; 0.8985–0.9242) |
| Slow DoS | 30 | 0.9853 ± 0.0018 (med 0.9849; 0.9837–0.9873) | 0.8498 ± 0.0226 (med 0.8543; 0.8253–0.8699) | 0.9125 ± 0.0135 (med 0.9144; 0.8981–0.9249) |
| Slow DoS | 25 | 0.9832 ± 0.0033 (med 0.9831; 0.9800–0.9866) | 0.8411 ± 0.0201 (med 0.8364; 0.8238–0.8632) | 0.9065 ± 0.0112 (med 0.9025; 0.8979–0.9192) |
| Slow DoS | 20 | 0.9822 ± 0.0023 (med 0.9816; 0.9803–0.9847) | 0.7685 ± 0.0816 (med 0.8156; 0.6743–0.8156) | 0.8607 ± 0.0530 (med 0.8904; 0.7995–0.8922) |
| Slow DoS | 15 | 0.9718 ± 0.0020 (med 0.9713; 0.9701–0.9740) | 0.8292 ± 0.0074 (med 0.8297; 0.8216–0.8364) | 0.8949 ± 0.0052 (med 0.8949; 0.8897–0.9000) |

## Paired comparisons (first minus second; effect sizes first; Holm-corrected p within each family)

| family | metric | set | tier | n_pairs | mean_diff | ci95_low | ci95_high | cohens_dz | share_first_larger | wilcoxon_p_holm | min_attainable_p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A_decorr: tier vs whole pool | f1 | closed-set | 40 | 3 | 6.667e-05 | -0.002046 | 0.002179 | 0.07839 | 0.6667 | 1 | 0.25 |
| A_decorr: tier vs whole pool | f1 | closed-set | 30 | 3 | 0.0004 | -0.00628 | 0.00708 | 0.1488 | 0.3333 | 1 | 0.25 |
| A_decorr: tier vs whole pool | f1 | closed-set | 25 | 3 | -0.001933 | -0.005175 | 0.001309 | -1.481 | 0 | 1 | 0.25 |
| A_decorr: tier vs whole pool | f1 | closed-set | 20 | 3 | -0.007767 | -0.02075 | 0.005214 | -1.486 | 0 | 1 | 0.25 |
| A_decorr: tier vs whole pool | f1 | closed-set | 15 | 3 | -0.004367 | -0.005801 | -0.002932 | -7.563 | 0 | 1 | 0.25 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 40 | 3 | 6.667e-05 | -7.676e-05 | 0.0002101 | 1.155 | 0.6667 | 1 | 0.25 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 30 | 3 | -0.0011 | -0.00605 | 0.00385 | -0.5521 | 0.3333 | 1 | 0.25 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 25 | 3 | 0.0006333 | -0.001661 | 0.002928 | 0.6856 | 1 | 1 | 0.25 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 20 | 3 | 0.0006333 | -0.001661 | 0.002928 | 0.6856 | 1 | 1 | 0.25 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 15 | 3 | 0.0007333 | -0.001561 | 0.003028 | 0.7939 | 1 | 1 | 0.25 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 40 | 3 | 0.003033 | -0.006811 | 0.01288 | 0.7655 | 0.6667 | 1 | 0.25 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 30 | 3 | 0.002267 | -0.01257 | 0.0171 | 0.3796 | 0.6667 | 1 | 0.25 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 25 | 3 | -0.007233 | -0.04213 | 0.02766 | -0.5149 | 0.3333 | 1 | 0.25 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 20 | 3 | -0.2738 | -0.6527 | 0.105 | -1.795 | 0 | 1 | 0.25 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 15 | 3 | -0.7911 | -0.9833 | -0.5988 | -10.22 | 0 | 1 | 0.25 |

## Explanation stability

| arm | tier | n_seeds | spearman_vs_full_mean | spearman_cross_seed_mean | top10_jaccard_vs_full_mean | dst_port_share_of_importance_mean |
|---|---|---|---|---|---|---|
| A_decorr | 58 | 3 | 1.000 | 0.981 | 1.000 | 0.033 |
| A_decorr | 40 | 3 | 0.966 | 0.976 | 0.818 | 0.034 |
| A_decorr | 30 | 3 | 0.921 | 0.948 | 0.768 | 0.031 |
| A_decorr | 25 | 3 | 0.877 | 0.942 | 0.624 | 0.041 |
| A_decorr | 20 | 3 | 0.858 | 0.923 | 0.397 | nan |
| A_decorr | 15 | 3 | 0.781 | 0.940 | 0.250 | nan |

## Open-set threshold: validation-only selection

The threshold is the 5% quantile of max-class confidence on Normal-only validation flows. The study asserts, for every fit, that it equals that quantile recomputed independently from the validation probabilities (a fit that disagrees aborts the run). Below: the false-Unknown rate on the calibration population in validation, and on all known test flows.

| arm | method | tier | n_fits | val_false_unknown_mean | val_false_unknown_min | val_false_unknown_max | test_false_unknown_mean | test_false_unknown_max |
|---|---|---|---|---|---|---|---|---|
| A_decorr | ranked | 58 | 3 | 0.0501 | 0.0500 | 0.0501 | 0.0500 | 0.0580 |
| A_decorr | ranked | 40 | 3 | 0.0501 | 0.0500 | 0.0501 | 0.0519 | 0.0598 |
| A_decorr | ranked | 30 | 3 | 0.0501 | 0.0500 | 0.0501 | 0.0505 | 0.0614 |
| A_decorr | ranked | 25 | 3 | 0.0501 | 0.0500 | 0.0501 | 0.0470 | 0.0547 |
| A_decorr | ranked | 20 | 3 | 0.0501 | 0.0500 | 0.0501 | 0.0439 | 0.0539 |
| A_decorr | ranked | 15 | 3 | 0.0501 | 0.0500 | 0.0501 | 0.0459 | 0.0526 |

## Integrity checks

| arm | method | n_fits |
|---|---|---|
| ALL | test_hash distinct values (must be 1) | 1 |
| ALL | unknown_hash distinct values (must be 1) | 1 |
| ALL | fits whose validation false-Unknown rate is within 2-6% of the 5% target | 18 |
| ALL | all fits | 18 |
| A_decorr | ranked | 18 |
