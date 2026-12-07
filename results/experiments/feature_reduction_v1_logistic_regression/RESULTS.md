# Feature-reduction study: results (3 seeds)

Cells: mean ± std over seeds (median; min–max). Unit of replication = seed. Closed-set and open-set results are reported separately. See EXPERIMENT.md for the procedure and deviations.

## Closed-set results (known classes, test split)

### ranked

| arm | tier | seeds | Accuracy | Macro F1 | Normal false-positive rate | ECE (calibration error) |
|---|---|---|---|---|---|---|
| A_decorr | 58 | 3 | 0.9858 ± 0.0005 (med 0.9860; 0.9852–0.9861) | 0.9523 ± 0.0020 (med 0.9526; 0.9502–0.9541) | 0.0166 ± 0.0006 (med 0.0164; 0.0162–0.0173) | 0.0083 ± 0.0007 (med 0.0082; 0.0077–0.0090) |
| A_decorr | 40 | 3 | 0.9853 ± 0.0004 (med 0.9855; 0.9848–0.9856) | 0.9431 ± 0.0011 (med 0.9430; 0.9421–0.9443) | 0.0171 ± 0.0006 (med 0.0168; 0.0168–0.0178) | 0.0083 ± 0.0003 (med 0.0084; 0.0079–0.0085) |
| A_decorr | 30 | 3 | 0.9836 ± 0.0013 (med 0.9843; 0.9821–0.9843) | 0.9026 ± 0.0202 (med 0.9132; 0.8793–0.9153) | 0.0192 ± 0.0017 (med 0.0183; 0.0182–0.0212) | 0.0079 ± 0.0003 (med 0.0079; 0.0076–0.0081) |
| A_decorr | 25 | 3 | 0.9802 ± 0.0010 (med 0.9805; 0.9791–0.9811) | 0.8536 ± 0.0089 (med 0.8523; 0.8454–0.8631) | 0.0233 ± 0.0014 (med 0.0229; 0.0222–0.0249) | 0.0055 ± 0.0018 (med 0.0051; 0.0040–0.0075) |
| A_decorr | 20 | 3 | 0.9618 ± 0.0008 (med 0.9616; 0.9611–0.9627) | 0.7591 ± 0.0104 (med 0.7629; 0.7473–0.7671) | 0.0471 ± 0.0010 (med 0.0472; 0.0460–0.0480) | 0.0204 ± 0.0023 (med 0.0194; 0.0187–0.0230) |
| A_decorr | 15 | 3 | 0.9599 ± 0.0026 (med 0.9587; 0.9582–0.9629) | 0.7277 ± 0.0110 (med 0.7220; 0.7207–0.7403) | 0.0494 ± 0.0032 (med 0.0507; 0.0458–0.0517) | 0.0268 ± 0.0003 (med 0.0269; 0.0265–0.0271) |

## Open-set results (held-out zero-day families; threshold fixed on validation at 5% false-Unknown)

### ranked

| arm | tier | seeds | Zero-day detection rate | Zero-day AUROC | False-Unknown alarm rate (known test flows) |
|---|---|---|---|---|---|
| A_decorr | 58 | 3 | 0.4589 ± 0.3934 (med 0.6849; 0.0046–0.6871) | 0.7617 ± 0.0082 (med 0.7633; 0.7529–0.7690) | 0.0415 ± 0.0156 (med 0.0441; 0.0247–0.0556) |
| A_decorr | 40 | 3 | 0.7054 ± 0.0474 (med 0.6803; 0.6758–0.7600) | 0.7609 ± 0.0080 (med 0.7645; 0.7518–0.7665) | 0.0371 ± 0.0085 (med 0.0395; 0.0276–0.0441) |
| A_decorr | 30 | 3 | 0.7975 ± 0.0621 (med 0.7622; 0.7611–0.8692) | 0.8353 ± 0.0553 (med 0.8548; 0.7729–0.8783) | 0.0408 ± 0.0067 (med 0.0428; 0.0333–0.0463) |
| A_decorr | 25 | 3 | 0.7065 ± 0.0394 (med 0.6849; 0.6826–0.7520) | 0.7632 ± 0.0021 (med 0.7623; 0.7617–0.7656) | 0.0450 ± 0.0019 (med 0.0460; 0.0428–0.0461) |
| A_decorr | 20 | 3 | 0.7668 ± 0.0023 (med 0.7668; 0.7645–0.7691) | 0.8012 ± 0.0163 (med 0.7962; 0.7880–0.8194) | 0.0425 ± 0.0025 (med 0.0412; 0.0409–0.0454) |
| A_decorr | 15 | 3 | 0.0068 ± 0.0012 (med 0.0068; 0.0057–0.0080) | 0.5432 ± 0.0327 (med 0.5364; 0.5145–0.5788) | 0.0411 ± 0.0004 (med 0.0412; 0.0406–0.0414) |

### Zero-day reliability: share of seeds with detection >= 80%

| arm | tier | n_seeds | share_of_seeds | unknown_detection_rate_min | unknown_detection_rate_max |
|---|---|---|---|---|---|
| A_decorr | 58 | 3 | 0.0000 | 0.0046 | 0.6871 |
| A_decorr | 40 | 3 | 0.0000 | 0.6758 | 0.7600 |
| A_decorr | 30 | 3 | 0.3333 | 0.7611 | 0.8692 |
| A_decorr | 25 | 3 | 0.0000 | 0.6826 | 0.7520 |
| A_decorr | 20 | 3 | 0.0000 | 0.7645 | 0.7691 |
| A_decorr | 15 | 3 | 0.0000 | 0.0057 | 0.0080 |

## Error tracking: Normal → Portscan (share of Normal test flows called Portscan)

| arm | tier | n_seeds | rate |
|---|---|---|---|
| A_decorr | 58 | 3 | 0.0138 ± 0.0005 (med 0.0137; 0.0134–0.0143) |
| A_decorr | 40 | 3 | 0.0136 ± 0.0003 (med 0.0135; 0.0135–0.0140) |
| A_decorr | 30 | 3 | 0.0132 ± 0.0002 (med 0.0132; 0.0131–0.0135) |
| A_decorr | 25 | 3 | 0.0148 ± 0.0008 (med 0.0145; 0.0143–0.0157) |
| A_decorr | 20 | 3 | 0.0202 ± 0.0004 (med 0.0204; 0.0197–0.0205) |
| A_decorr | 15 | 3 | 0.0171 ± 0.0002 (med 0.0171; 0.0169–0.0174) |

## Error tracking: Slow DoS (arm A, ranked; share of the class's test flows, confusions of at least 0.5%)

| true | tier | predicted_as | rate |
|---|---|---|---|
| Slow DoS | 58 | DoS GoldenEye | 0.0119 ± 0.0039 (med 0.0134; 0.0074–0.0149) |
| Slow DoS | 58 | Normal | 0.1603 ± 0.0221 (med 0.1688; 0.1353–0.1770) |
| Slow DoS | 58 | Slow DoS | 0.8275 ± 0.0187 (med 0.8178; 0.8156–0.8491) |
| Slow DoS | 40 | DoS GoldenEye | 0.0144 ± 0.0009 (med 0.0149; 0.0134–0.0149) |
| Slow DoS | 40 | Normal | 0.2010 ± 0.0151 (med 0.1963; 0.1888–0.2178) |
| Slow DoS | 40 | Slow DoS | 0.7846 ± 0.0153 (med 0.7903; 0.7673–0.7963) |
| Slow DoS | 30 | DoS GoldenEye | 0.0545 ± 0.0404 (med 0.0424; 0.0216–0.0996) |
| Slow DoS | 30 | Normal | 0.1103 ± 0.0395 (med 0.1197; 0.0669–0.1442) |
| Slow DoS | 30 | Portscan | 0.0359 ± 0.0104 (med 0.0349; 0.0260–0.0468) |
| Slow DoS | 30 | Slow DoS | 0.7985 ± 0.0089 (med 0.7985; 0.7896–0.8074) |
| Slow DoS | 25 | DoS GoldenEye | 0.1086 ± 0.0000 (med 0.1086; 0.1086–0.1086) |
| Slow DoS | 25 | Normal | 0.0756 ± 0.0279 (med 0.0602; 0.0587–0.1078) |
| Slow DoS | 25 | Portscan | 0.0208 ± 0.0034 (med 0.0201; 0.0178–0.0245) |
| Slow DoS | 25 | Slow DoS | 0.7950 ± 0.0311 (med 0.8126; 0.7591–0.8134) |
| Slow DoS | 20 | DoS GoldenEye | 0.0558 ± 0.0329 (med 0.0379; 0.0357–0.0937) |
| Slow DoS | 20 | Normal | 0.1358 ± 0.0493 (med 0.1413; 0.0840–0.1822) |
| Slow DoS | 20 | Slow DoS | 0.8084 ± 0.0247 (med 0.8223; 0.7799–0.8230) |
| Slow DoS | 15 | Normal | 0.1252 ± 0.0567 (med 0.1197; 0.0714–0.1844) |
| Slow DoS | 15 | Slow DoS | 0.8748 ± 0.0567 (med 0.8803; 0.8156–0.9286) |

## Per-class precision / recall / F1 (arm A, ranked; all classes and arms are in report/per_class_metrics.csv)

| class | tier | precision | recall | F1 |
|---|---|---|---|---|
| Normal | 58 | 0.9987 ± 0.0001 (med 0.9987; 0.9986–0.9988) | 0.9834 ± 0.0006 (med 0.9836; 0.9827–0.9838) | 0.9910 ± 0.0003 (med 0.9912; 0.9906–0.9912) |
| Normal | 40 | 0.9987 ± 0.0001 (med 0.9987; 0.9986–0.9987) | 0.9829 ± 0.0006 (med 0.9832; 0.9822–0.9832) | 0.9907 ± 0.0003 (med 0.9908; 0.9904–0.9909) |
| Normal | 30 | 0.9989 ± 0.0001 (med 0.9988; 0.9988–0.9990) | 0.9808 ± 0.0017 (med 0.9817; 0.9788–0.9818) | 0.9897 ± 0.0009 (med 0.9902; 0.9887–0.9902) |
| Normal | 25 | 0.9989 ± 0.0001 (med 0.9989; 0.9988–0.9989) | 0.9767 ± 0.0014 (med 0.9771; 0.9751–0.9778) | 0.9876 ± 0.0007 (med 0.9878; 0.9869–0.9882) |
| Normal | 20 | 0.9987 ± 0.0002 (med 0.9987; 0.9985–0.9989) | 0.9529 ± 0.0010 (med 0.9528; 0.9520–0.9540) | 0.9753 ± 0.0005 (med 0.9751; 0.9749–0.9759) |
| Normal | 15 | 0.9986 ± 0.0002 (med 0.9986; 0.9984–0.9988) | 0.9506 ± 0.0032 (med 0.9493; 0.9483–0.9542) | 0.9740 ± 0.0017 (med 0.9732; 0.9728–0.9760) |
| Portscan | 58 | 0.8647 ± 0.0039 (med 0.8652; 0.8606–0.8683) | 0.9930 ± 0.0001 (med 0.9930; 0.9929–0.9930) | 0.9244 ± 0.0023 (med 0.9246; 0.9220–0.9265) |
| Portscan | 40 | 0.8657 ± 0.0023 (med 0.8669; 0.8630–0.8672) | 0.9936 ± 0.0001 (med 0.9936; 0.9935–0.9937) | 0.9253 ± 0.0014 (med 0.9260; 0.9237–0.9261) |
| Portscan | 30 | 0.8678 ± 0.0016 (med 0.8686; 0.8660–0.8689) | 0.9927 ± 0.0007 (med 0.9923; 0.9923–0.9935) | 0.9261 ± 0.0006 (med 0.9263; 0.9254–0.9265) |
| Portscan | 25 | 0.8551 ± 0.0062 (med 0.8578; 0.8481–0.8595) | 0.9955 ± 0.0006 (med 0.9958; 0.9948–0.9960) | 0.9200 ± 0.0034 (med 0.9217; 0.9161–0.9222) |
| Portscan | 20 | 0.8139 ± 0.0032 (med 0.8126; 0.8116–0.8175) | 0.9964 ± 0.0003 (med 0.9965; 0.9960–0.9966) | 0.8959 ± 0.0020 (med 0.8950; 0.8946–0.8982) |
| Portscan | 15 | 0.8372 ± 0.0019 (med 0.8375; 0.8352–0.8389) | 0.9962 ± 0.0001 (med 0.9962; 0.9962–0.9963) | 0.9098 ± 0.0011 (med 0.9100; 0.9086–0.9108) |
| Slow DoS | 58 | 0.9269 ± 0.0100 (med 0.9220; 0.9202–0.9384) | 0.8275 ± 0.0187 (med 0.8178; 0.8156–0.8491) | 0.8742 ± 0.0083 (med 0.8727; 0.8668–0.8832) |
| Slow DoS | 40 | 0.8499 ± 0.0191 (med 0.8596; 0.8279–0.8622) | 0.7846 ± 0.0153 (med 0.7903; 0.7673–0.7963) | 0.8158 ± 0.0096 (med 0.8120; 0.8087–0.8267) |
| Slow DoS | 30 | 0.7163 ± 0.0288 (med 0.7274; 0.6836–0.7378) | 0.7985 ± 0.0089 (med 0.7985; 0.7896–0.8074) | 0.7549 ± 0.0173 (med 0.7572; 0.7366–0.7710) |
| Slow DoS | 25 | 0.7002 ± 0.0138 (med 0.6980; 0.6876–0.7150) | 0.7950 ± 0.0311 (med 0.8126; 0.7591–0.8134) | 0.7442 ± 0.0073 (med 0.7452; 0.7364–0.7509) |
| Slow DoS | 20 | 0.2078 ± 0.0214 (med 0.2150; 0.1837–0.2247) | 0.8084 ± 0.0247 (med 0.8223; 0.7799–0.8230) | 0.3304 ± 0.0293 (med 0.3409; 0.2973–0.3529) |
| Slow DoS | 15 | 0.2084 ± 0.0389 (med 0.1962; 0.1770–0.2519) | 0.8748 ± 0.0567 (med 0.8803; 0.8156–0.9286) | 0.3360 ± 0.0543 (med 0.3208; 0.2909–0.3963) |

## Paired comparisons (first minus second; effect sizes first; Holm-corrected p within each family)

| family | metric | set | tier | n_pairs | mean_diff | ci95_low | ci95_high | cohens_dz | share_first_larger | wilcoxon_p_holm | min_attainable_p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A_decorr: tier vs whole pool | f1 | closed-set | 40 | 3 | -0.009167 | -0.01147 | -0.006859 | -9.866 | 0 | 1 | 0.25 |
| A_decorr: tier vs whole pool | f1 | closed-set | 30 | 3 | -0.0497 | -0.09531 | -0.004086 | -2.707 | 0 | 1 | 0.25 |
| A_decorr: tier vs whole pool | f1 | closed-set | 25 | 3 | -0.0987 | -0.1188 | -0.07856 | -12.17 | 0 | 1 | 0.25 |
| A_decorr: tier vs whole pool | f1 | closed-set | 20 | 3 | -0.1932 | -0.2152 | -0.1712 | -21.78 | 0 | 1 | 0.25 |
| A_decorr: tier vs whole pool | f1 | closed-set | 15 | 3 | -0.2246 | -0.2484 | -0.2009 | -23.49 | 0 | 1 | 0.25 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 40 | 3 | 0.0005 | 0.0002516 | 0.0007484 | 5 | 1 | 1 | 0.25 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 30 | 3 | 0.0026 | -0.0001995 | 0.005399 | 2.307 | 1 | 1 | 0.25 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 25 | 3 | 0.0067 | 0.004464 | 0.008936 | 7.444 | 1 | 1 | 0.25 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 20 | 3 | 0.03043 | 0.02907 | 0.0318 | 55.26 | 1 | 1 | 0.25 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 15 | 3 | 0.03277 | 0.02595 | 0.03958 | 11.95 | 1 | 1 | 0.25 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 40 | 3 | 0.2465 | -0.6722 | 1.165 | 0.6665 | 0.6667 | 1 | 0.25 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 30 | 3 | 0.3386 | -0.5722 | 1.25 | 0.9235 | 1 | 1 | 0.25 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 25 | 3 | 0.2476 | -0.8275 | 1.323 | 0.5721 | 0.3333 | 1 | 0.25 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 20 | 3 | 0.3079 | -0.6644 | 1.28 | 0.7867 | 1 | 1 | 0.25 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 15 | 3 | -0.452 | -1.427 | 0.5228 | -1.152 | 0.3333 | 1 | 0.25 |

## Explanation stability

| arm | tier | n_seeds | spearman_vs_full_mean | spearman_cross_seed_mean | top10_jaccard_vs_full_mean | dst_port_share_of_importance_mean |
|---|---|---|---|---|---|---|
| A_decorr | 58 | 3 | 1.000 | 0.929 | 1.000 | 0.026 |
| A_decorr | 40 | 3 | 0.948 | 0.856 | 0.545 | 0.040 |
| A_decorr | 30 | 3 | 0.878 | 0.874 | 0.365 | 0.062 |
| A_decorr | 25 | 3 | 0.817 | 0.889 | 0.306 | 0.072 |
| A_decorr | 20 | 3 | 0.793 | 0.887 | 0.250 | nan |
| A_decorr | 15 | 3 | 0.704 | 0.865 | 0.133 | nan |

## Open-set threshold: validation-only selection

The threshold is the 5% quantile of max-class confidence on Normal-only validation flows. The study asserts, for every fit, that it equals that quantile recomputed independently from the validation probabilities (a fit that disagrees aborts the run). Below: the false-Unknown rate on the calibration population in validation, and on all known test flows.

| arm | method | tier | n_fits | val_false_unknown_mean | val_false_unknown_min | val_false_unknown_max | test_false_unknown_mean | test_false_unknown_max |
|---|---|---|---|---|---|---|---|---|
| A_decorr | ranked | 58 | 3 | 0.0501 | 0.0500 | 0.0501 | 0.0415 | 0.0556 |
| A_decorr | ranked | 40 | 3 | 0.0501 | 0.0500 | 0.0501 | 0.0371 | 0.0441 |
| A_decorr | ranked | 30 | 3 | 0.0501 | 0.0500 | 0.0501 | 0.0408 | 0.0463 |
| A_decorr | ranked | 25 | 3 | 0.0501 | 0.0500 | 0.0501 | 0.0450 | 0.0461 |
| A_decorr | ranked | 20 | 3 | 0.0501 | 0.0500 | 0.0501 | 0.0425 | 0.0454 |
| A_decorr | ranked | 15 | 3 | 0.0501 | 0.0500 | 0.0501 | 0.0411 | 0.0414 |

## Integrity checks

| arm | method | n_fits |
|---|---|---|
| ALL | test_hash distinct values (must be 1) | 1 |
| ALL | unknown_hash distinct values (must be 1) | 1 |
| ALL | fits whose validation false-Unknown rate is within 2-6% of the 5% target | 18 |
| ALL | all fits | 18 |
| A_decorr | ranked | 18 |
