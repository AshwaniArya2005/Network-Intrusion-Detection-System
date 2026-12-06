# Feature-reduction study: results (5 seeds)

Cells: mean ± std over seeds (median; min–max). Unit of replication = seed. Closed-set and open-set results are reported separately. See EXPERIMENT.md for the procedure and deviations.

## Closed-set results (known classes, test split)

### ranked

| arm | tier | seeds | Accuracy | Macro F1 | Normal false-positive rate | ECE (calibration error) |
|---|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 0.9861 ± 0.0007 (med 0.9861; 0.9852–0.9870) | 0.9535 ± 0.0028 (med 0.9529; 0.9502–0.9579) | 0.0162 ± 0.0008 (med 0.0162; 0.0151–0.0173) | 0.0080 ± 0.0007 (med 0.0078; 0.0072–0.0090) |
| A_decorr | 40 | 5 | 0.9852 ± 0.0003 (med 0.9851; 0.9848–0.9856) | 0.9417 ± 0.0025 (med 0.9421; 0.9378–0.9443) | 0.0173 ± 0.0005 (med 0.0175; 0.0168–0.0178) | 0.0076 ± 0.0009 (med 0.0079; 0.0064–0.0085) |
| A_decorr | 30 | 5 | 0.9833 ± 0.0010 (med 0.9831; 0.9821–0.9843) | 0.8996 ± 0.0149 (med 0.8957; 0.8793–0.9153) | 0.0196 ± 0.0013 (med 0.0199; 0.0182–0.0212) | 0.0076 ± 0.0005 (med 0.0076; 0.0068–0.0081) |
| A_decorr | 25 | 5 | 0.9802 ± 0.0007 (med 0.9802; 0.9792–0.9811) | 0.8539 ± 0.0057 (med 0.8529; 0.8476–0.8631) | 0.0234 ± 0.0010 (med 0.0235; 0.0222–0.0249) | 0.0069 ± 0.0022 (med 0.0075; 0.0040–0.0090) |
| A_decorr | 20 | 5 | 0.9617 ± 0.0012 (med 0.9613; 0.9607–0.9636) | 0.7566 ± 0.0090 (med 0.7576; 0.7450–0.7681) | 0.0472 ± 0.0015 (med 0.0475; 0.0448–0.0485) | 0.0219 ± 0.0025 (med 0.0233; 0.0181–0.0239) |
| A_decorr | 15 | 5 | 0.9591 ± 0.0019 (med 0.9586; 0.9572–0.9623) | 0.7253 ± 0.0080 (med 0.7241; 0.7173–0.7385) | 0.0505 ± 0.0024 (med 0.0508; 0.0465–0.0529) | 0.0264 ± 0.0010 (med 0.0263; 0.0253–0.0278) |

## Open-set results (held-out zero-day families; threshold fixed on validation at 5% false-Unknown)

### ranked

| arm | tier | seeds | Zero-day detection rate | Zero-day AUROC | False-Unknown alarm rate (known test flows) |
|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 0.7611 ± 0.0079 (med 0.7634; 0.7531–0.7713) | 0.7592 ± 0.0069 (med 0.7576; 0.7529–0.7690) | 0.0675 ± 0.0026 (med 0.0666; 0.0649–0.0719) |
| A_decorr | 40 | 5 | 0.7474 ± 0.0350 (med 0.7622; 0.6849–0.7656) | 0.7594 ± 0.0077 (med 0.7638; 0.7503–0.7665) | 0.0672 ± 0.0017 (med 0.0672; 0.0656–0.0695) |
| A_decorr | 30 | 5 | 0.8007 ± 0.0520 (med 0.7645; 0.7622–0.8703) | 0.8090 ± 0.0532 (med 0.7729; 0.7675–0.8783) | 0.0785 ± 0.0076 (med 0.0766; 0.0717–0.0916) |
| A_decorr | 25 | 5 | 0.7649 ± 0.0045 (med 0.7622; 0.7622–0.7725) | 0.7588 ± 0.0057 (med 0.7597; 0.7510–0.7656) | 0.1025 ± 0.0142 (med 0.0984; 0.0904–0.1271) |
| A_decorr | 20 | 5 | 0.7793 ± 0.0038 (med 0.7804; 0.7736–0.7838) | 0.7917 ± 0.0084 (med 0.7896; 0.7821–0.8026) | 0.0967 ± 0.0175 (med 0.0929; 0.0778–0.1256) |
| A_decorr | 15 | 5 | 0.0116 ± 0.0015 (med 0.0114; 0.0102–0.0137) | 0.5507 ± 0.0236 (med 0.5458; 0.5199–0.5808) | 0.0952 ± 0.0292 (med 0.0926; 0.0674–0.1431) |

### Zero-day reliability: share of seeds with detection >= 80%

| arm | tier | n_seeds | share_of_seeds | unknown_detection_rate_min | unknown_detection_rate_max |
|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 0.0000 | 0.7531 | 0.7713 |
| A_decorr | 40 | 5 | 0.0000 | 0.6849 | 0.7656 |
| A_decorr | 30 | 5 | 0.4000 | 0.7622 | 0.8703 |
| A_decorr | 25 | 5 | 0.0000 | 0.7622 | 0.7725 |
| A_decorr | 20 | 5 | 0.0000 | 0.7736 | 0.7838 |
| A_decorr | 15 | 5 | 0.0000 | 0.0102 | 0.0137 |

## Error tracking: Normal → Portscan (share of Normal test flows called Portscan)

| arm | tier | n_seeds | rate |
|---|---|---|---|
| A_decorr | 58 | 5 | 0.0133 ± 0.0008 (med 0.0134; 0.0123–0.0143) |
| A_decorr | 40 | 5 | 0.0138 ± 0.0003 (med 0.0136; 0.0135–0.0142) |
| A_decorr | 30 | 5 | 0.0133 ± 0.0002 (med 0.0132; 0.0131–0.0135) |
| A_decorr | 25 | 5 | 0.0150 ± 0.0006 (med 0.0150; 0.0143–0.0158) |
| A_decorr | 20 | 5 | 0.0207 ± 0.0001 (med 0.0208; 0.0205–0.0209) |
| A_decorr | 15 | 5 | 0.0173 ± 0.0003 (med 0.0174; 0.0170–0.0176) |

## Error tracking: Slow DoS (arm A, ranked; share of the class's test flows, confusions of at least 0.5%)

| true | tier | predicted_as | rate |
|---|---|---|---|
| Slow DoS | 58 | DoS GoldenEye | 0.0106 ± 0.0034 (med 0.0097; 0.0074–0.0149) |
| Slow DoS | 58 | Normal | 0.1538 ± 0.0183 (med 0.1487; 0.1353–0.1770) |
| Slow DoS | 58 | Slow DoS | 0.8352 ± 0.0171 (med 0.8431; 0.8156–0.8506) |
| Slow DoS | 40 | DoS GoldenEye | 0.0117 ± 0.0062 (med 0.0149; 0.0007–0.0149) |
| Slow DoS | 40 | Normal | 0.1945 ± 0.0141 (med 0.1888; 0.1814–0.2178) |
| Slow DoS | 40 | Slow DoS | 0.7936 ± 0.0178 (med 0.7963; 0.7673–0.8171) |
| Slow DoS | 30 | DoS GoldenEye | 0.0596 ± 0.0354 (med 0.0424; 0.0216–0.0996) |
| Slow DoS | 30 | Normal | 0.1036 ± 0.0326 (med 0.1138; 0.0669–0.1442) |
| Slow DoS | 30 | Portscan | 0.0354 ± 0.0110 (med 0.0349; 0.0230–0.0468) |
| Slow DoS | 30 | Slow DoS | 0.8006 ± 0.0072 (med 0.8007; 0.7896–0.8074) |
| Slow DoS | 25 | DoS GoldenEye | 0.1078 ± 0.0017 (med 0.1086; 0.1048–0.1086) |
| Slow DoS | 25 | Normal | 0.0642 ± 0.0250 (med 0.0587; 0.0454–0.1078) |
| Slow DoS | 25 | Portscan | 0.0177 ± 0.0103 (med 0.0201; 0.0022–0.0283) |
| Slow DoS | 25 | Slow DoS | 0.8103 ± 0.0299 (med 0.8164; 0.7591–0.8327) |
| Slow DoS | 20 | DoS GoldenEye | 0.0509 ± 0.0249 (med 0.0357; 0.0357–0.0929) |
| Slow DoS | 20 | Normal | 0.1399 ± 0.0318 (med 0.1420; 0.0922–0.1717) |
| Slow DoS | 20 | Slow DoS | 0.8092 ± 0.0237 (med 0.8149; 0.7740–0.8357) |
| Slow DoS | 15 | Normal | 0.1207 ± 0.0447 (med 0.1100; 0.0825–0.1926) |
| Slow DoS | 15 | Slow DoS | 0.8793 ± 0.0447 (med 0.8900; 0.8074–0.9175) |

## Per-class precision / recall / F1 (arm A, ranked; all classes and arms are in report/per_class_metrics.csv)

| class | tier | precision | recall | F1 |
|---|---|---|---|---|
| Normal | 58 | 0.9987 ± 0.0001 (med 0.9988; 0.9986–0.9988) | 0.9838 ± 0.0008 (med 0.9838; 0.9827–0.9849) | 0.9912 ± 0.0004 (med 0.9912; 0.9906–0.9918) |
| Normal | 40 | 0.9987 ± 0.0000 (med 0.9987; 0.9986–0.9987) | 0.9827 ± 0.0005 (med 0.9825; 0.9822–0.9832) | 0.9906 ± 0.0002 (med 0.9905; 0.9904–0.9909) |
| Normal | 30 | 0.9989 ± 0.0001 (med 0.9988; 0.9988–0.9990) | 0.9804 ± 0.0013 (med 0.9801; 0.9788–0.9818) | 0.9896 ± 0.0007 (med 0.9895; 0.9887–0.9902) |
| Normal | 25 | 0.9989 ± 0.0001 (med 0.9989; 0.9988–0.9990) | 0.9766 ± 0.0010 (med 0.9765; 0.9751–0.9778) | 0.9876 ± 0.0005 (med 0.9876; 0.9869–0.9882) |
| Normal | 20 | 0.9987 ± 0.0002 (med 0.9986; 0.9985–0.9989) | 0.9528 ± 0.0015 (med 0.9525; 0.9515–0.9552) | 0.9752 ± 0.0008 (med 0.9749; 0.9745–0.9765) |
| Normal | 15 | 0.9986 ± 0.0002 (med 0.9986; 0.9983–0.9987) | 0.9495 ± 0.0024 (med 0.9492; 0.9471–0.9535) | 0.9734 ± 0.0013 (med 0.9731; 0.9721–0.9756) |
| Portscan | 58 | 0.8686 ± 0.0064 (med 0.8683; 0.8606–0.8777) | 0.9929 ± 0.0001 (med 0.9929; 0.9928–0.9930) | 0.9266 ± 0.0037 (med 0.9265; 0.9220–0.9318) |
| Portscan | 40 | 0.8648 ± 0.0027 (med 0.8660; 0.8610–0.8672) | 0.9936 ± 0.0001 (med 0.9936; 0.9935–0.9938) | 0.9248 ± 0.0015 (med 0.9254; 0.9226–0.9261) |
| Portscan | 30 | 0.8677 ± 0.0013 (med 0.8684; 0.8660–0.8689) | 0.9925 ± 0.0005 (med 0.9923; 0.9923–0.9935) | 0.9259 ± 0.0006 (med 0.9262; 0.9251–0.9265) |
| Portscan | 25 | 0.8537 ± 0.0050 (med 0.8538; 0.8481–0.8595) | 0.9955 ± 0.0007 (med 0.9958; 0.9947–0.9960) | 0.9192 ± 0.0027 (med 0.9189; 0.9161–0.9222) |
| Portscan | 20 | 0.8098 ± 0.0010 (med 0.8096; 0.8087–0.8113) | 0.9964 ± 0.0003 (med 0.9966; 0.9960–0.9966) | 0.8934 ± 0.0006 (med 0.8934; 0.8928–0.8944) |
| Portscan | 15 | 0.8359 ± 0.0020 (med 0.8353; 0.8334–0.8387) | 0.9963 ± 0.0000 (med 0.9963; 0.9963–0.9964) | 0.9091 ± 0.0012 (med 0.9087; 0.9076–0.9107) |
| Slow DoS | 58 | 0.9286 ± 0.0076 (med 0.9293; 0.9202–0.9384) | 0.8352 ± 0.0172 (med 0.8431; 0.8156–0.8506) | 0.8794 ± 0.0092 (med 0.8832; 0.8668–0.8882) |
| Slow DoS | 40 | 0.8135 ± 0.0544 (med 0.8279; 0.7346–0.8622) | 0.7936 ± 0.0178 (med 0.7963; 0.7673–0.8171) | 0.8022 ± 0.0206 (med 0.8087; 0.7737–0.8267) |
| Slow DoS | 30 | 0.7051 ± 0.0259 (med 0.6955; 0.6812–0.7378) | 0.8006 ± 0.0072 (med 0.8007; 0.7896–0.8074) | 0.7496 ± 0.0148 (med 0.7470; 0.7362–0.7710) |
| Slow DoS | 25 | 0.6930 ± 0.0158 (med 0.6908; 0.6711–0.7150) | 0.8103 ± 0.0299 (med 0.8164; 0.7591–0.8327) | 0.7465 ± 0.0070 (med 0.7480; 0.7364–0.7542) |
| Slow DoS | 20 | 0.2141 ± 0.0201 (med 0.2197; 0.1865–0.2341) | 0.8092 ± 0.0237 (med 0.8149; 0.7740–0.8357) | 0.3384 ± 0.0272 (med 0.3468; 0.3006–0.3657) |
| Slow DoS | 15 | 0.2003 ± 0.0236 (med 0.1973; 0.1744–0.2375) | 0.8793 ± 0.0447 (med 0.8900; 0.8074–0.9175) | 0.3260 ± 0.0335 (med 0.3230; 0.2869–0.3769) |

## Paired comparisons (first minus second; effect sizes first; Holm-corrected p within each family)

| family | metric | set | tier | n_pairs | mean_diff | ci95_low | ci95_high | cohens_dz | share_first_larger | wilcoxon_p_holm | min_attainable_p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A_decorr: tier vs whole pool | f1 | closed-set | 40 | 5 | -0.01186 | -0.01656 | -0.007156 | -3.13 | 0 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 30 | 5 | -0.05392 | -0.07177 | -0.03607 | -3.751 | 0 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 25 | 5 | -0.09966 | -0.1071 | -0.09218 | -16.55 | 0 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 20 | 5 | -0.197 | -0.2062 | -0.1878 | -26.66 | 0 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 15 | 5 | -0.2282 | -0.2385 | -0.218 | -27.74 | 0 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 40 | 5 | 0.00114 | -3.664e-05 | 0.002317 | 1.203 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 30 | 5 | 0.00338 | 0.001711 | 0.005049 | 2.514 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 25 | 5 | 0.00726 | 0.005947 | 0.008573 | 6.866 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 20 | 5 | 0.03098 | 0.0289 | 0.03306 | 18.52 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 15 | 5 | 0.03434 | 0.03103 | 0.03765 | 12.88 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 40 | 5 | -0.01364 | -0.05246 | 0.02518 | -0.4363 | 0.4 | 1 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 30 | 5 | 0.0396 | -0.01759 | 0.09679 | 0.8598 | 0.8 | 0.375 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 25 | 5 | 0.00386 | -0.008922 | 0.01664 | 0.375 | 0.4 | 1 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 20 | 5 | 0.0182 | 0.008166 | 0.02823 | 2.252 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 15 | 5 | -0.7495 | -0.7583 | -0.7407 | -105.6 | 0 | 0.3125 | 0.0625 |

## Explanation stability

| arm | tier | n_seeds | spearman_vs_full_mean | spearman_cross_seed_mean | top10_jaccard_vs_full_mean | dst_port_share_of_importance_mean |
|---|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 1.000 | 0.937 | 1.000 | 0.029 |
| A_decorr | 40 | 5 | 0.945 | 0.893 | 0.568 | 0.044 |
| A_decorr | 30 | 5 | 0.866 | 0.892 | 0.352 | 0.069 |
| A_decorr | 25 | 5 | 0.801 | 0.902 | 0.283 | 0.079 |
| A_decorr | 20 | 5 | 0.811 | 0.897 | 0.221 | nan |
| A_decorr | 15 | 5 | 0.710 | 0.894 | 0.137 | nan |

## Open-set threshold: validation-only selection

The threshold is the 5% quantile of max-class confidence on all known validation flows. The study asserts, for every fit, that it equals that quantile recomputed independently from the validation probabilities (a fit that disagrees aborts the run). Below: the false-Unknown rate on the calibration population in validation, and on all known test flows.

| arm | method | tier | n_fits | val_false_unknown_mean | val_false_unknown_min | val_false_unknown_max | test_false_unknown_mean | test_false_unknown_max |
|---|---|---|---|---|---|---|---|---|
| A_decorr | ranked | 58 | 5 | 0.0500 | 0.0500 | 0.0500 | 0.0675 | 0.0719 |
| A_decorr | ranked | 40 | 5 | 0.0500 | 0.0500 | 0.0500 | 0.0672 | 0.0695 |
| A_decorr | ranked | 30 | 5 | 0.0500 | 0.0500 | 0.0500 | 0.0785 | 0.0916 |
| A_decorr | ranked | 25 | 5 | 0.0500 | 0.0500 | 0.0500 | 0.1025 | 0.1271 |
| A_decorr | ranked | 20 | 5 | 0.0500 | 0.0500 | 0.0500 | 0.0967 | 0.1256 |
| A_decorr | ranked | 15 | 5 | 0.0488 | 0.0455 | 0.0500 | 0.0952 | 0.1431 |

## Integrity checks

| arm | method | n_fits |
|---|---|---|
| ALL | test_hash distinct values (must be 1) | 1 |
| ALL | unknown_hash distinct values (must be 1) | 1 |
| ALL | fits whose validation false-Unknown rate is within 2-6% of the 5% target | 30 |
| ALL | all fits | 30 |
| A_decorr | ranked | 30 |
