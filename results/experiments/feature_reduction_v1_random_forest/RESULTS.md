# Feature-reduction study: results (5 seeds)

Cells: mean ± std over seeds (median; min–max). Unit of replication = seed. Closed-set and open-set results are reported separately. See EXPERIMENT.md for the procedure and deviations.

## Closed-set results (known classes, test split)

### ranked

| arm | tier | seeds | Accuracy | Macro F1 | Normal false-positive rate | ECE (calibration error) |
|---|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 0.9925 ± 0.0006 (med 0.9921; 0.9920–0.9932) | 0.9156 ± 0.0039 (med 0.9153; 0.9116–0.9197) | 0.0078 ± 0.0009 (med 0.0084; 0.0068–0.0085) | 0.0100 ± 0.0010 (med 0.0099; 0.0084–0.0111) |
| A_decorr | 40 | 5 | 0.9927 ± 0.0007 (med 0.9931; 0.9919–0.9932) | 0.9118 ± 0.0013 (med 0.9123; 0.9096–0.9130) | 0.0075 ± 0.0008 (med 0.0069; 0.0069–0.0085) | 0.0086 ± 0.0008 (med 0.0089; 0.0072–0.0091) |
| A_decorr | 30 | 5 | 0.9943 ± 0.0022 (med 0.9959; 0.9919–0.9959) | 0.9141 ± 0.0012 (med 0.9140; 0.9121–0.9152) | 0.0054 ± 0.0028 (med 0.0034; 0.0033–0.0085) | 0.0098 ± 0.0007 (med 0.0097; 0.0087–0.0105) |
| A_decorr | 25 | 5 | 0.9919 ± 0.0000 (med 0.9919; 0.9919–0.9919) | 0.9201 ± 0.0047 (med 0.9215; 0.9135–0.9257) | 0.0085 ± 0.0000 (med 0.0085; 0.0085–0.0085) | 0.0062 ± 0.0008 (med 0.0060; 0.0050–0.0070) |
| A_decorr | 20 | 5 | 0.9919 ± 0.0001 (med 0.9919; 0.9918–0.9919) | 0.9247 ± 0.0015 (med 0.9248; 0.9224–0.9266) | 0.0085 ± 0.0000 (med 0.0085; 0.0085–0.0085) | 0.0077 ± 0.0014 (med 0.0076; 0.0064–0.0100) |
| A_decorr | 15 | 5 | 0.9917 ± 0.0000 (med 0.9917; 0.9917–0.9918) | 0.9240 ± 0.0027 (med 0.9233; 0.9207–0.9282) | 0.0086 ± 0.0000 (med 0.0086; 0.0086–0.0086) | 0.0108 ± 0.0007 (med 0.0106; 0.0101–0.0119) |

## Open-set results (held-out zero-day families; threshold fixed on validation at 5% false-Unknown)

### ranked

| arm | tier | seeds | Zero-day detection rate | Zero-day AUROC | False-Unknown alarm rate (known test flows) |
|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 0.9945 ± 0.0122 (med 1.0000; 0.9727–1.0000) | 0.9875 ± 0.0028 (med 0.9887; 0.9839–0.9902) | 0.1048 ± 0.0242 (med 0.1062; 0.0660–0.1322) |
| A_decorr | 40 | 5 | 0.9984 ± 0.0013 (med 0.9989; 0.9966–1.0000) | 0.9886 ± 0.0012 (med 0.9882; 0.9874–0.9899) | 0.1082 ± 0.0278 (med 0.1137; 0.0664–0.1437) |
| A_decorr | 30 | 5 | 0.9959 ± 0.0021 (med 0.9954; 0.9932–0.9989) | 0.9913 ± 0.0021 (med 0.9908; 0.9891–0.9939) | 0.1055 ± 0.0254 (med 0.1068; 0.0683–0.1379) |
| A_decorr | 25 | 5 | 0.9952 ± 0.0019 (med 0.9954; 0.9920–0.9966) | 0.9912 ± 0.0029 (med 0.9929; 0.9867–0.9937) | 0.1117 ± 0.0202 (med 0.1144; 0.0802–0.1361) |
| A_decorr | 20 | 5 | 0.9547 ± 0.0322 (med 0.9659; 0.8976–0.9761) | 0.9591 ± 0.0041 (med 0.9597; 0.9541–0.9634) | 0.1055 ± 0.0248 (med 0.1107; 0.0691–0.1372) |
| A_decorr | 15 | 5 | 0.7074 ± 0.3150 (med 0.9067; 0.2105–0.9261) | 0.9130 ± 0.0209 (med 0.9229; 0.8844–0.9358) | 0.1031 ± 0.0258 (med 0.1071; 0.0655–0.1362) |

### Zero-day reliability: share of seeds with detection >= 80%

| arm | tier | n_seeds | share_of_seeds | unknown_detection_rate_min | unknown_detection_rate_max |
|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 1.0000 | 0.9727 | 1.0000 |
| A_decorr | 40 | 5 | 1.0000 | 0.9966 | 1.0000 |
| A_decorr | 30 | 5 | 1.0000 | 0.9932 | 0.9989 |
| A_decorr | 25 | 5 | 1.0000 | 0.9920 | 0.9966 |
| A_decorr | 20 | 5 | 1.0000 | 0.8976 | 0.9761 |
| A_decorr | 15 | 5 | 0.6000 | 0.2105 | 0.9261 |

## Error tracking: Normal → Portscan (share of Normal test flows called Portscan)

| arm | tier | n_seeds | rate |
|---|---|---|---|
| A_decorr | 58 | 5 | 0.0078 ± 0.0009 (med 0.0084; 0.0068–0.0085) |
| A_decorr | 40 | 5 | 0.0075 ± 0.0008 (med 0.0069; 0.0069–0.0085) |
| A_decorr | 30 | 5 | 0.0054 ± 0.0028 (med 0.0034; 0.0033–0.0085) |
| A_decorr | 25 | 5 | 0.0084 ± 0.0000 (med 0.0084; 0.0084–0.0085) |
| A_decorr | 20 | 5 | 0.0084 ± 0.0000 (med 0.0084; 0.0084–0.0085) |
| A_decorr | 15 | 5 | 0.0084 ± 0.0000 (med 0.0084; 0.0084–0.0085) |

## Error tracking: Slowhttptest and Slowloris (arm A, ranked; share of the class's test flows, confusions of at least 0.5%)

| true | tier | predicted_as | rate |
|---|---|---|---|
| DoS Slowhttptest | 58 | DoS Slowhttptest | 0.5474 ± 0.0338 (med 0.5550; 0.5120–0.5789) |
| DoS Slowhttptest | 58 | DoS Slowloris | 0.0722 ± 0.0506 (med 0.0766; 0.0024–0.1196) |
| DoS Slowhttptest | 58 | Normal | 0.3804 ± 0.0218 (med 0.3684; 0.3684–0.4187) |
| DoS Slowhttptest | 40 | DoS Slowhttptest | 0.4990 ± 0.0013 (med 0.5000; 0.4976–0.5000) |
| DoS Slowhttptest | 40 | DoS Slowloris | 0.1124 ± 0.0160 (med 0.1196; 0.0837–0.1196) |
| DoS Slowhttptest | 40 | Normal | 0.3885 ± 0.0169 (med 0.3804; 0.3804–0.4187) |
| DoS Slowhttptest | 30 | DoS Slowhttptest | 0.4943 ± 0.0089 (med 0.4976; 0.4785–0.5000) |
| DoS Slowhttptest | 30 | DoS Slowloris | 0.1196 ± 0.0000 (med 0.1196; 0.1196–0.1196) |
| DoS Slowhttptest | 30 | Normal | 0.3861 ± 0.0089 (med 0.3828; 0.3804–0.4019) |
| DoS Slowhttptest | 25 | DoS GoldenEye | 0.1191 ± 0.1171 (med 0.0981; 0.0000–0.2727) |
| DoS Slowhttptest | 25 | DoS Slowhttptest | 0.4928 ± 0.0085 (med 0.4952; 0.4785–0.5000) |
| DoS Slowhttptest | 25 | DoS Slowloris | 0.1153 ± 0.0096 (med 0.1196; 0.0981–0.1196) |
| DoS Slowhttptest | 25 | Normal | 0.2727 ± 0.1222 (med 0.3086; 0.1100–0.4019) |
| DoS Slowhttptest | 20 | DoS GoldenEye | 0.0617 ± 0.0990 (med 0.0000; 0.0000–0.2273) |
| DoS Slowhttptest | 20 | DoS Slowhttptest | 0.4694 ± 0.0035 (med 0.4689; 0.4641–0.4737) |
| DoS Slowhttptest | 20 | DoS Slowloris | 0.1029 ± 0.0145 (med 0.0981; 0.0837–0.1196) |
| DoS Slowhttptest | 20 | Normal | 0.3660 ± 0.1027 (med 0.4115; 0.2010–0.4474) |
| DoS Slowhttptest | 15 | DoS GoldenEye | 0.1967 ± 0.1069 (med 0.2344; 0.0813–0.2990) |
| DoS Slowhttptest | 15 | DoS Slowhttptest | 0.4823 ± 0.0125 (med 0.4809; 0.4689–0.5024) |
| DoS Slowhttptest | 15 | DoS Slowloris | 0.0517 ± 0.0474 (med 0.0813; 0.0000–0.0933) |
| DoS Slowhttptest | 15 | Normal | 0.2694 ± 0.1355 (med 0.2967; 0.1316–0.4378) |
| DoS Slowloris | 58 | DoS Slowhttptest | 0.2533 ± 0.0147 (med 0.2600; 0.2330–0.2665) |
| DoS Slowloris | 58 | DoS Slowloris | 0.6934 ± 0.0019 (med 0.6947; 0.6904–0.6947) |
| DoS Slowloris | 58 | Normal | 0.0533 ± 0.0162 (med 0.0453; 0.0388–0.0744) |
| DoS Slowloris | 40 | DoS Slowhttptest | 0.2431 ± 0.0239 (med 0.2406; 0.2233–0.2837) |
| DoS Slowloris | 40 | DoS Slowloris | 0.6947 ± 0.0000 (med 0.6947; 0.6947–0.6947) |
| DoS Slowloris | 40 | Normal | 0.0621 ± 0.0239 (med 0.0647; 0.0216–0.0820) |
| DoS Slowloris | 30 | DoS Slowhttptest | 0.2175 ± 0.0273 (med 0.2244; 0.1704–0.2416) |
| DoS Slowloris | 30 | DoS Slowloris | 0.6947 ± 0.0000 (med 0.6947; 0.6947–0.6947) |
| DoS Slowloris | 30 | Normal | 0.0878 ± 0.0273 (med 0.0809; 0.0636–0.1348) |
| DoS Slowloris | 25 | DoS Slowhttptest | 0.0850 ± 0.0647 (med 0.0809; 0.0194–0.1866) |
| DoS Slowloris | 25 | DoS Slowloris | 0.6947 ± 0.0000 (med 0.6947; 0.6947–0.6947) |
| DoS Slowloris | 25 | Normal | 0.2203 ± 0.0647 (med 0.2244; 0.1187–0.2859) |
| DoS Slowloris | 20 | DoS Slowhttptest | 0.0155 ± 0.0087 (med 0.0194; 0.0000–0.0194) |
| DoS Slowloris | 20 | DoS Slowloris | 0.6947 ± 0.0000 (med 0.6947; 0.6947–0.6947) |
| DoS Slowloris | 20 | Normal | 0.2898 ± 0.0087 (med 0.2859; 0.2859–0.3053) |
| DoS Slowloris | 15 | DoS Slowhttptest | 0.0155 ± 0.0087 (med 0.0194; 0.0000–0.0194) |
| DoS Slowloris | 15 | DoS Slowloris | 0.6949 ± 0.0005 (med 0.6947; 0.6947–0.6958) |
| DoS Slowloris | 15 | Normal | 0.2895 ± 0.0088 (med 0.2859; 0.2848–0.3053) |

## Per-class precision / recall / F1 (arm A, ranked; all classes and arms are in report/per_class_metrics.csv)

| class | tier | precision | recall | F1 |
|---|---|---|---|---|
| DoS Slowhttptest | 58 | 0.4780 ± 0.0277 (med 0.4715; 0.4496–0.5116) | 0.5474 ± 0.0337 (med 0.5550; 0.5120–0.5789) | 0.5103 ± 0.0302 (med 0.5099; 0.4787–0.5432) |
| DoS Slowhttptest | 40 | 0.4670 ± 0.0226 (med 0.4676; 0.4300–0.4860) | 0.4990 ± 0.0013 (med 0.5000; 0.4976–0.5000) | 0.4822 ± 0.0121 (med 0.4832; 0.4624–0.4923) |
| DoS Slowhttptest | 30 | 0.4940 ± 0.0311 (med 0.4848; 0.4674–0.5479) | 0.4943 ± 0.0089 (med 0.4976; 0.4785–0.5000) | 0.4935 ± 0.0106 (med 0.4917; 0.4820–0.5109) |
| DoS Slowhttptest | 25 | 0.7212 ± 0.1358 (med 0.7138; 0.5278–0.8850) | 0.4928 ± 0.0084 (med 0.4952; 0.4785–0.5000) | 0.5808 ± 0.0433 (med 0.5847; 0.5135–0.6211) |
| DoS Slowhttptest | 20 | 0.8882 ± 0.0375 (med 0.8834; 0.8559–0.9515) | 0.4694 ± 0.0036 (med 0.4689; 0.4641–0.4737) | 0.6140 ± 0.0086 (med 0.6121; 0.6059–0.6282) |
| DoS Slowhttptest | 15 | 0.8740 ± 0.0352 (med 0.8634; 0.8434–0.9349) | 0.4823 ± 0.0125 (med 0.4809; 0.4689–0.5024) | 0.6213 ± 0.0111 (med 0.6196; 0.6078–0.6351) |
| DoS Slowloris | 58 | 0.9560 ± 0.0302 (med 0.9527; 0.9280–0.9984) | 0.6934 ± 0.0019 (med 0.6947; 0.6904–0.6947) | 0.8036 ± 0.0094 (med 0.8035; 0.7946–0.8163) |
| DoS Slowloris | 40 | 0.9321 ± 0.0092 (med 0.9280; 0.9280–0.9485) | 0.6947 ± 0.0000 (med 0.6947; 0.6947–0.6947) | 0.7961 ± 0.0033 (med 0.7946; 0.7946–0.8020) |
| DoS Slowloris | 30 | 0.9280 ± 0.0000 (med 0.9280; 0.9280–0.9280) | 0.6947 ± 0.0000 (med 0.6947; 0.6947–0.6947) | 0.7946 ± 0.0000 (med 0.7946; 0.7946–0.7946) |
| DoS Slowloris | 25 | 0.9283 ± 0.0066 (med 0.9253; 0.9253–0.9401) | 0.6947 ± 0.0000 (med 0.6947; 0.6947–0.6947) | 0.7947 ± 0.0024 (med 0.7936; 0.7936–0.7990) |
| DoS Slowloris | 20 | 0.9326 ± 0.0091 (med 0.9320; 0.9213–0.9457) | 0.6947 ± 0.0000 (med 0.6947; 0.6947–0.6947) | 0.7962 ± 0.0033 (med 0.7960; 0.7921–0.8010) |
| DoS Slowloris | 15 | 0.9558 ± 0.0332 (med 0.9402; 0.9226–0.9923) | 0.6949 ± 0.0005 (med 0.6947; 0.6947–0.6958) | 0.8046 ± 0.0116 (med 0.7998; 0.7926–0.8173) |
| Normal | 58 | 0.9990 ± 0.0001 (med 0.9990; 0.9989–0.9991) | 0.9922 ± 0.0009 (med 0.9916; 0.9915–0.9932) | 0.9956 ± 0.0004 (med 0.9953; 0.9953–0.9961) |
| Normal | 40 | 0.9989 ± 0.0001 (med 0.9989; 0.9989–0.9990) | 0.9925 ± 0.0008 (med 0.9931; 0.9915–0.9931) | 0.9957 ± 0.0005 (med 0.9960; 0.9952–0.9961) |
| Normal | 30 | 0.9989 ± 0.0001 (med 0.9989; 0.9987–0.9989) | 0.9946 ± 0.0028 (med 0.9966; 0.9915–0.9967) | 0.9967 ± 0.0014 (med 0.9977; 0.9951–0.9978) |
| Normal | 25 | 0.9987 ± 0.0002 (med 0.9988; 0.9983–0.9988) | 0.9915 ± 0.0000 (med 0.9915; 0.9915–0.9915) | 0.9951 ± 0.0001 (med 0.9951; 0.9949–0.9952) |
| Normal | 20 | 0.9984 ± 0.0002 (med 0.9983; 0.9982–0.9986) | 0.9915 ± 0.0000 (med 0.9915; 0.9915–0.9915) | 0.9949 ± 0.0000 (med 0.9949; 0.9949–0.9950) |
| Normal | 15 | 0.9984 ± 0.0002 (med 0.9984; 0.9981–0.9986) | 0.9914 ± 0.0000 (med 0.9914; 0.9914–0.9914) | 0.9949 ± 0.0001 (med 0.9949; 0.9948–0.9950) |
| Portscan | 58 | 0.9193 ± 0.0081 (med 0.9136; 0.9129–0.9283) | 0.9975 ± 0.0003 (med 0.9977; 0.9971–0.9977) | 0.9568 ± 0.0043 (med 0.9538; 0.9534–0.9615) |
| Portscan | 40 | 0.9220 ± 0.0081 (med 0.9277; 0.9129–0.9281) | 0.9973 ± 0.0003 (med 0.9971; 0.9971–0.9977) | 0.9582 ± 0.0043 (med 0.9612; 0.9534–0.9614) |
| Portscan | 30 | 0.9434 ± 0.0277 (med 0.9634; 0.9127–0.9638) | 0.9973 ± 0.0003 (med 0.9972; 0.9971–0.9977) | 0.9694 ± 0.0146 (med 0.9800; 0.9533–0.9802) |
| Portscan | 25 | 0.9131 ± 0.0002 (med 0.9131; 0.9128–0.9133) | 0.9977 ± 0.0000 (med 0.9977; 0.9977–0.9977) | 0.9535 ± 0.0001 (med 0.9535; 0.9533–0.9536) |
| Portscan | 20 | 0.9132 ± 0.0003 (med 0.9132; 0.9128–0.9135) | 0.9977 ± 0.0000 (med 0.9977; 0.9977–0.9977) | 0.9536 ± 0.0001 (med 0.9536; 0.9534–0.9537) |
| Portscan | 15 | 0.9133 ± 0.0002 (med 0.9133; 0.9129–0.9135) | 0.9977 ± 0.0000 (med 0.9977; 0.9977–0.9977) | 0.9536 ± 0.0001 (med 0.9536; 0.9534–0.9537) |

## Paired comparisons (first minus second; effect sizes first; Holm-corrected p within each family)

| family | metric | set | tier | n_pairs | mean_diff | ci95_low | ci95_high | cohens_dz | share_first_larger | wilcoxon_p_holm | min_attainable_p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A_decorr: tier vs whole pool | f1 | closed-set | 40 | 5 | -0.00382 | -0.008249 | 0.0006088 | -1.071 | 0.2 | 0.375 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 30 | 5 | -0.00158 | -0.006706 | 0.003546 | -0.3827 | 0.4 | 0.5 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 25 | 5 | 0.0045 | -0.00322 | 0.01222 | 0.7237 | 0.8 | 0.5 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 20 | 5 | 0.00902 | 0.003248 | 0.01479 | 1.94 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 15 | 5 | 0.00832 | 0.002671 | 0.01397 | 1.829 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 40 | 5 | -0.00028 | -0.001129 | 0.0005685 | -0.4097 | 0.2 | 1 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 30 | 5 | -0.0024 | -0.005246 | 0.0004464 | -1.047 | 0 | 0.5 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 25 | 5 | 0.0007 | -0.0003789 | 0.001779 | 0.8056 | 0.8 | 0.5 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 20 | 5 | 0.0007 | -0.0003789 | 0.001779 | 0.8056 | 0.8 | 0.5 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 15 | 5 | 0.0008 | -0.0002789 | 0.001879 | 0.9207 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 40 | 5 | 0.00388 | -0.01005 | 0.01781 | 0.3458 | 0.2 | 1 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 30 | 5 | 0.00136 | -0.01204 | 0.01476 | 0.126 | 0.2 | 1 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 25 | 5 | 0.00066 | -0.0123 | 0.01362 | 0.06323 | 0.2 | 1 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 20 | 5 | -0.03982 | -0.06486 | -0.01478 | -1.975 | 0 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 15 | 5 | -0.2871 | -0.665 | 0.09073 | -0.9435 | 0 | 0.3125 | 0.0625 |

## Explanation stability

| arm | tier | n_seeds | spearman_vs_full_mean | spearman_cross_seed_mean | top10_jaccard_vs_full_mean | dst_port_share_of_importance_mean |
|---|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 1.000 | 0.976 | 1.000 | 0.032 |
| A_decorr | 40 | 5 | 0.962 | 0.963 | 0.824 | 0.034 |
| A_decorr | 30 | 5 | 0.933 | 0.945 | 0.818 | 0.034 |
| A_decorr | 25 | 5 | 0.863 | 0.925 | 0.564 | 0.044 |
| A_decorr | 20 | 5 | 0.842 | 0.913 | 0.393 | nan |
| A_decorr | 15 | 5 | 0.766 | 0.892 | 0.300 | nan |

## Open-set threshold: validation-only selection

The threshold is the 5% quantile of the max-probability of the KNOWN VALIDATION flows. The study asserts, for every fit, that it equals that quantile recomputed independently from the validation probabilities (a fit that disagrees aborts the run). Below: the false-Unknown rate this threshold gives on validation (target 0.05) and on the known test flows (it rises under the train-to-test shift).

| arm | method | tier | n_fits | val_false_unknown_mean | val_false_unknown_min | val_false_unknown_max | test_false_unknown_mean | test_false_unknown_max |
|---|---|---|---|---|---|---|---|---|
| A_decorr | ranked | 58 | 5 | 0.0500 | 0.0500 | 0.0500 | 0.1048 | 0.1322 |
| A_decorr | ranked | 40 | 5 | 0.0500 | 0.0500 | 0.0500 | 0.1082 | 0.1437 |
| A_decorr | ranked | 30 | 5 | 0.0500 | 0.0499 | 0.0500 | 0.1055 | 0.1379 |
| A_decorr | ranked | 25 | 5 | 0.0500 | 0.0499 | 0.0500 | 0.1117 | 0.1361 |
| A_decorr | ranked | 20 | 5 | 0.0500 | 0.0499 | 0.0500 | 0.1055 | 0.1372 |
| A_decorr | ranked | 15 | 5 | 0.0500 | 0.0500 | 0.0500 | 0.1031 | 0.1362 |

## Integrity checks

| arm | method | n_fits |
|---|---|---|
| ALL | test_hash distinct values (must be 1) | 1 |
| ALL | unknown_hash distinct values (must be 1) | 1 |
| ALL | fits whose validation false-Unknown rate is within 2-6% of the 5% target | 30 |
| ALL | all fits | 30 |
| A_decorr | ranked | 30 |
