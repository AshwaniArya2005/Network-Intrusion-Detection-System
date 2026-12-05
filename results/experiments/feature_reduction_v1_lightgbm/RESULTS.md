# Feature-reduction study: results (5 seeds)

Cells: mean ± std over seeds (median; min–max). Unit of replication = seed. Closed-set and open-set results are reported separately. See EXPERIMENT.md for the procedure and deviations.

## Closed-set results (known classes, test split)

### ranked

| arm | tier | seeds | Accuracy | Macro F1 | Normal false-positive rate | ECE (calibration error) |
|---|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 0.9959 ± 0.0018 (med 0.9966; 0.9926–0.9968) | 0.9830 ± 0.0022 (med 0.9839; 0.9791–0.9847) | 0.0043 ± 0.0023 (med 0.0034; 0.0031–0.0085) | 0.0040 ± 0.0018 (med 0.0032; 0.0031–0.0072) |
| A_decorr | 40 | 5 | 0.9959 ± 0.0018 (med 0.9966; 0.9926–0.9968) | 0.9833 ± 0.0018 (med 0.9838; 0.9802–0.9847) | 0.0043 ± 0.0023 (med 0.0034; 0.0032–0.0084) | 0.0040 ± 0.0018 (med 0.0033; 0.0031–0.0073) |
| A_decorr | 30 | 5 | 0.9959 ± 0.0018 (med 0.9967; 0.9927–0.9968) | 0.9836 ± 0.0030 (med 0.9843; 0.9784–0.9856) | 0.0044 ± 0.0023 (med 0.0035; 0.0032–0.0085) | 0.0040 ± 0.0018 (med 0.0032; 0.0031–0.0072) |
| A_decorr | 25 | 5 | 0.9933 ± 0.0004 (med 0.9933; 0.9926–0.9937) | 0.9742 ± 0.0057 (med 0.9713; 0.9682–0.9809) | 0.0074 ± 0.0006 (med 0.0071; 0.0070–0.0085) | 0.0065 ± 0.0005 (med 0.0064; 0.0061–0.0073) |
| A_decorr | 20 | 5 | 0.9931 ± 0.0005 (med 0.9933; 0.9922–0.9935) | 0.9688 ± 0.0031 (med 0.9678; 0.9668–0.9744) | 0.0073 ± 0.0006 (med 0.0070; 0.0069–0.0084) | 0.0068 ± 0.0005 (med 0.0066; 0.0064–0.0077) |
| A_decorr | 15 | 5 | 0.9934 ± 0.0007 (med 0.9936; 0.9922–0.9937) | 0.9772 ± 0.0033 (med 0.9781; 0.9717–0.9800) | 0.0074 ± 0.0007 (med 0.0071; 0.0071–0.0086) | 0.0064 ± 0.0007 (med 0.0062; 0.0059–0.0076) |
| C_no_dst_port | 57 | 5 | 0.9962 ± 0.0022 (med 0.9968; 0.9924–0.9977) | 0.9801 ± 0.0086 (med 0.9833; 0.9647–0.9849) | 0.0038 ± 0.0024 (med 0.0032; 0.0021–0.0080) | 0.0037 ± 0.0022 (med 0.0031; 0.0022–0.0075) |
| C_no_dst_port | 40 | 5 | 0.9961 ± 0.0021 (med 0.9967; 0.9924–0.9976) | 0.9790 ± 0.0078 (med 0.9823; 0.9661–0.9849) | 0.0038 ± 0.0024 (med 0.0032; 0.0021–0.0080) | 0.0038 ± 0.0021 (med 0.0032; 0.0025–0.0076) |
| C_no_dst_port | 30 | 5 | 0.9959 ± 0.0014 (med 0.9965; 0.9934–0.9966) | 0.9773 ± 0.0076 (med 0.9818; 0.9646–0.9824) | 0.0040 ± 0.0015 (med 0.0034; 0.0032–0.0067) | 0.0039 ± 0.0011 (med 0.0035; 0.0033–0.0058) |
| C_no_dst_port | 25 | 5 | 0.9936 ± 0.0005 (med 0.9938; 0.9927–0.9939) | 0.9809 ± 0.0023 (med 0.9817; 0.9771–0.9829) | 0.0073 ± 0.0007 (med 0.0070; 0.0069–0.0085) | 0.0062 ± 0.0006 (med 0.0060; 0.0057–0.0073) |
| C_no_dst_port | 20 | 5 | 0.9931 ± 0.0005 (med 0.9933; 0.9922–0.9935) | 0.9688 ± 0.0031 (med 0.9678; 0.9668–0.9744) | 0.0073 ± 0.0006 (med 0.0070; 0.0069–0.0084) | 0.0068 ± 0.0005 (med 0.0066; 0.0064–0.0077) |
| C_no_dst_port | 15 | 5 | 0.9934 ± 0.0007 (med 0.9936; 0.9922–0.9937) | 0.9772 ± 0.0033 (med 0.9781; 0.9717–0.9800) | 0.0074 ± 0.0007 (med 0.0071; 0.0071–0.0086) | 0.0064 ± 0.0007 (med 0.0062; 0.0059–0.0076) |
| D_original83 | 83 | 5 | 0.9959 ± 0.0019 (med 0.9967; 0.9925–0.9969) | 0.9810 ± 0.0069 (med 0.9830; 0.9691–0.9867) | 0.0042 ± 0.0021 (med 0.0033; 0.0032–0.0080) | 0.0040 ± 0.0018 (med 0.0032; 0.0031–0.0072) |
| D_original83 | 40 | 5 | 0.9958 ± 0.0018 (med 0.9966; 0.9927–0.9967) | 0.9827 ± 0.0026 (med 0.9838; 0.9789–0.9855) | 0.0044 ± 0.0023 (med 0.0035; 0.0032–0.0085) | 0.0040 ± 0.0017 (med 0.0032; 0.0032–0.0070) |
| D_original83 | 30 | 5 | 0.9935 ± 0.0005 (med 0.9937; 0.9926–0.9940) | 0.9769 ± 0.0053 (med 0.9780; 0.9685–0.9830) | 0.0072 ± 0.0007 (med 0.0069; 0.0068–0.0084) | 0.0062 ± 0.0007 (med 0.0060; 0.0056–0.0074) |
| D_original83 | 25 | 5 | 0.9936 ± 0.0009 (med 0.9934; 0.9925–0.9949) | 0.9747 ± 0.0056 (med 0.9773; 0.9676–0.9800) | 0.0069 ± 0.0010 (med 0.0069; 0.0055–0.0084) | 0.0062 ± 0.0008 (med 0.0061; 0.0052–0.0075) |
| D_original83 | 20 | 5 | 0.9932 ± 0.0007 (med 0.9934; 0.9920–0.9937) | 0.9715 ± 0.0064 (med 0.9724; 0.9649–0.9788) | 0.0073 ± 0.0007 (med 0.0071; 0.0070–0.0085) | 0.0067 ± 0.0007 (med 0.0064; 0.0061–0.0079) |
| D_original83 | 15 | 5 | 0.9930 ± 0.0006 (med 0.9931; 0.9919–0.9936) | 0.9671 ± 0.0062 (med 0.9656; 0.9621–0.9776) | 0.0074 ± 0.0007 (med 0.0071; 0.0070–0.0086) | 0.0068 ± 0.0007 (med 0.0066; 0.0060–0.0079) |

### random

| arm | tier | seeds | Accuracy | Macro F1 | Normal false-positive rate | ECE (calibration error) |
|---|---|---|---|---|---|---|
| A_decorr | 40 | 5 | 0.9960 ± 0.0019 (med 0.9968; 0.9926–0.9971) | 0.9854 ± 0.0046 (med 0.9855; 0.9786–0.9916) | 0.0043 ± 0.0023 (med 0.0033; 0.0031–0.0084) | 0.0039 ± 0.0019 (med 0.0032; 0.0029–0.0073) |
| A_decorr | 30 | 5 | 0.9952 ± 0.0019 (med 0.9956; 0.9925–0.9970) | 0.9842 ± 0.0051 (med 0.9828; 0.9772–0.9893) | 0.0054 ± 0.0023 (med 0.0047; 0.0032–0.0085) | 0.0045 ± 0.0019 (med 0.0038; 0.0028–0.0073) |
| A_decorr | 25 | 5 | 0.9944 ± 0.0018 (med 0.9938; 0.9923–0.9971) | 0.9768 ± 0.0111 (med 0.9770; 0.9645–0.9921) | 0.0060 ± 0.0018 (med 0.0063; 0.0033–0.0081) | 0.0054 ± 0.0018 (med 0.0060; 0.0029–0.0075) |
| A_decorr | 20 | 5 | 0.9958 ± 0.0016 (med 0.9965; 0.9930–0.9967) | 0.9818 ± 0.0042 (med 0.9801; 0.9792–0.9892) | 0.0043 ± 0.0023 (med 0.0033; 0.0032–0.0084) | 0.0040 ± 0.0017 (med 0.0035; 0.0029–0.0070) |
| A_decorr | 15 | 5 | 0.9933 ± 0.0019 (med 0.9936; 0.9908–0.9957) | 0.9714 ± 0.0051 (med 0.9729; 0.9631–0.9763) | 0.0070 ± 0.0018 (med 0.0070; 0.0043–0.0088) | 0.0062 ± 0.0018 (med 0.0064; 0.0038–0.0083) |

### worst

| arm | tier | seeds | Accuracy | Macro F1 | Normal false-positive rate | ECE (calibration error) |
|---|---|---|---|---|---|---|
| A_decorr | 40 | 5 | 0.9968 ± 0.0007 (med 0.9969; 0.9957–0.9976) | 0.9872 ± 0.0058 (med 0.9886; 0.9770–0.9912) | 0.0034 ± 0.0006 (med 0.0034; 0.0026–0.0043) | 0.0030 ± 0.0007 (med 0.0029; 0.0022–0.0042) |
| A_decorr | 30 | 5 | 0.5393 ± 0.2108 (med 0.4900; 0.3218–0.7779) | 0.2971 ± 0.1430 (med 0.2145; 0.1814–0.4574) | 0.4807 ± 0.3100 (med 0.6015; 0.0520–0.7556) | 0.4607 ± 0.2108 (med 0.5100; 0.2221–0.6782) |
| A_decorr | 25 | 5 | 0.9561 ± 0.0012 (med 0.9563; 0.9542–0.9572) | 0.8115 ± 0.0089 (med 0.8143; 0.7976–0.8218) | 0.0325 ± 0.0011 (med 0.0324; 0.0314–0.0343) | 0.0202 ± 0.0018 (med 0.0205; 0.0173–0.0217) |
| A_decorr | 20 | 5 | 0.8177 ± 0.0004 (med 0.8176; 0.8173–0.8182) | 0.5448 ± 0.0026 (med 0.5433; 0.5421–0.5478) | 0.1965 ± 0.0006 (med 0.1967; 0.1955–0.1971) | 0.0888 ± 0.0015 (med 0.0880; 0.0876–0.0913) |
| A_decorr | 15 | 5 | 0.6838 ± 0.0001 (med 0.6838; 0.6837–0.6840) | 0.3446 ± 0.0021 (med 0.3449; 0.3411–0.3466) | 0.2941 ± 0.0001 (med 0.2940; 0.2940–0.2943) | 0.0543 ± 0.0049 (med 0.0531; 0.0496–0.0605) |

## Open-set results (held-out zero-day families; threshold fixed on validation at 5% false-Unknown)

### ranked

| arm | tier | seeds | Zero-day detection rate | Zero-day AUROC | False-Unknown alarm rate (known test flows) |
|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 0.9966 ± 0.0022 (med 0.9954; 0.9943–0.9989) | 0.9918 ± 0.0020 (med 0.9911; 0.9897–0.9950) | 0.0498 ± 0.0033 (med 0.0502; 0.0448–0.0537) |
| A_decorr | 40 | 5 | 0.9641 ± 0.0429 (med 0.9807; 0.8965–0.9977) | 0.9899 ± 0.0026 (med 0.9893; 0.9873–0.9941) | 0.0516 ± 0.0036 (med 0.0516; 0.0471–0.0560) |
| A_decorr | 30 | 5 | 0.9554 ± 0.0420 (med 0.9522; 0.8931–0.9954) | 0.9921 ± 0.0032 (med 0.9924; 0.9868–0.9953) | 0.0506 ± 0.0042 (med 0.0502; 0.0454–0.0555) |
| A_decorr | 25 | 5 | 0.9857 ± 0.0113 (med 0.9886; 0.9716–0.9966) | 0.9943 ± 0.0009 (med 0.9947; 0.9932–0.9953) | 0.0473 ± 0.0044 (med 0.0484; 0.0414–0.0522) |
| A_decorr | 20 | 5 | 0.9022 ± 0.0795 (med 0.9386; 0.7600–0.9397) | 0.9778 ± 0.0036 (med 0.9791; 0.9739–0.9824) | 0.0482 ± 0.0057 (med 0.0473; 0.0406–0.0564) |
| A_decorr | 15 | 5 | 0.7832 ± 0.1748 (med 0.8726; 0.4915–0.9135) | 0.9524 ± 0.0167 (med 0.9547; 0.9247–0.9670) | 0.0497 ± 0.0031 (med 0.0491; 0.0465–0.0548) |
| C_no_dst_port | 57 | 5 | 0.9575 ± 0.0160 (med 0.9670; 0.9363–0.9704) | 0.9781 ± 0.0045 (med 0.9803; 0.9721–0.9826) | 0.0495 ± 0.0040 (med 0.0503; 0.0439–0.0548) |
| C_no_dst_port | 40 | 5 | 0.9388 ± 0.0317 (med 0.9499; 0.8840–0.9625) | 0.9704 ± 0.0031 (med 0.9698; 0.9660–0.9737) | 0.0490 ± 0.0026 (med 0.0480; 0.0458–0.0523) |
| C_no_dst_port | 30 | 5 | 0.9590 ± 0.0150 (med 0.9636; 0.9329–0.9693) | 0.9826 ± 0.0034 (med 0.9842; 0.9776–0.9856) | 0.0494 ± 0.0021 (med 0.0485; 0.0473–0.0521) |
| C_no_dst_port | 25 | 5 | 0.9554 ± 0.0161 (med 0.9556; 0.9317–0.9738) | 0.9868 ± 0.0035 (med 0.9879; 0.9830–0.9910) | 0.0499 ± 0.0036 (med 0.0482; 0.0476–0.0561) |
| C_no_dst_port | 20 | 5 | 0.9022 ± 0.0795 (med 0.9386; 0.7600–0.9397) | 0.9778 ± 0.0036 (med 0.9791; 0.9739–0.9824) | 0.0482 ± 0.0057 (med 0.0473; 0.0406–0.0564) |
| C_no_dst_port | 15 | 5 | 0.7832 ± 0.1748 (med 0.8726; 0.4915–0.9135) | 0.9524 ± 0.0167 (med 0.9547; 0.9247–0.9670) | 0.0497 ± 0.0031 (med 0.0491; 0.0465–0.0548) |
| D_original83 | 83 | 5 | 0.9923 ± 0.0110 (med 0.9966; 0.9727–0.9989) | 0.9917 ± 0.0020 (med 0.9930; 0.9891–0.9934) | 0.0503 ± 0.0022 (med 0.0510; 0.0465–0.0521) |
| D_original83 | 40 | 5 | 0.9597 ± 0.0527 (med 0.9772; 0.8669–0.9989) | 0.9906 ± 0.0030 (med 0.9917; 0.9860–0.9934) | 0.0500 ± 0.0057 (med 0.0500; 0.0438–0.0583) |
| D_original83 | 30 | 5 | 0.8987 ± 0.0573 (med 0.8703; 0.8487–0.9761) | 0.9836 ± 0.0036 (med 0.9836; 0.9788–0.9889) | 0.0503 ± 0.0067 (med 0.0497; 0.0434–0.0606) |
| D_original83 | 25 | 5 | 0.8928 ± 0.0573 (med 0.8635; 0.8453–0.9659) | 0.9825 ± 0.0030 (med 0.9834; 0.9792–0.9855) | 0.0492 ± 0.0033 (med 0.0481; 0.0463–0.0549) |
| D_original83 | 20 | 5 | 0.4701 ± 0.3713 (med 0.3447; 0.1069–0.9147) | 0.9211 ± 0.0524 (med 0.9339; 0.8442–0.9683) | 0.0429 ± 0.0052 (med 0.0425; 0.0364–0.0503) |
| D_original83 | 15 | 5 | 0.1477 ± 0.0442 (med 0.1638; 0.0796–0.1877) | 0.7758 ± 0.0434 (med 0.7827; 0.7047–0.8149) | 0.0428 ± 0.0031 (med 0.0435; 0.0389–0.0457) |

### random

| arm | tier | seeds | Zero-day detection rate | Zero-day AUROC | False-Unknown alarm rate (known test flows) |
|---|---|---|---|---|---|
| A_decorr | 40 | 5 | 0.9743 ± 0.0331 (med 0.9920; 0.9181–0.9966) | 0.9928 ± 0.0009 (med 0.9925; 0.9919–0.9942) | 0.0506 ± 0.0035 (med 0.0504; 0.0473–0.0559) |
| A_decorr | 30 | 5 | 0.9825 ± 0.0291 (med 0.9943; 0.9306–1.0000) | 0.9924 ± 0.0030 (med 0.9918; 0.9884–0.9958) | 0.0514 ± 0.0032 (med 0.0525; 0.0464–0.0549) |
| A_decorr | 25 | 5 | 0.5037 ± 0.3501 (med 0.4175; 0.1035–0.8703) | 0.8996 ± 0.0855 (med 0.9034; 0.7710–0.9863) | 0.0499 ± 0.0032 (med 0.0496; 0.0455–0.0530) |
| A_decorr | 20 | 5 | 0.7247 ± 0.3174 (med 0.8919; 0.1911–0.9659) | 0.9457 ± 0.0548 (med 0.9603; 0.8507–0.9910) | 0.0511 ± 0.0081 (med 0.0509; 0.0414–0.0599) |
| A_decorr | 15 | 5 | 0.6592 ± 0.3498 (med 0.8020; 0.0341–0.8328) | 0.9043 ± 0.0853 (med 0.9391; 0.7520–0.9505) | 0.0562 ± 0.0085 (med 0.0555; 0.0465–0.0698) |

### worst

| arm | tier | seeds | Zero-day detection rate | Zero-day AUROC | False-Unknown alarm rate (known test flows) |
|---|---|---|---|---|---|
| A_decorr | 40 | 5 | 0.9454 ± 0.0044 (med 0.9431; 0.9408–0.9511) | 0.9883 ± 0.0018 (med 0.9877; 0.9868–0.9913) | 0.0519 ± 0.0024 (med 0.0523; 0.0481–0.0546) |
| A_decorr | 30 | 5 | 0.0002 ± 0.0005 (med 0.0000; 0.0000–0.0011) | 0.5001 ± 0.0003 (med 0.5000; 0.5000–0.5006) | 0.0000 ± 0.0000 (med 0.0000; 0.0000–0.0001) |
| A_decorr | 25 | 5 | 0.2680 ± 0.0981 (med 0.2685; 0.1445–0.3663) | 0.8809 ± 0.0040 (med 0.8817; 0.8752–0.8856) | 0.0724 ± 0.0200 (med 0.0786; 0.0494–0.0915) |
| A_decorr | 20 | 5 | 0.0819 ± 0.0000 (med 0.0819; 0.0819–0.0819) | 0.8255 ± 0.0058 (med 0.8260; 0.8171–0.8326) | 0.0352 ± 0.0004 (med 0.0351; 0.0350–0.0360) |
| A_decorr | 15 | 5 | 0.0000 ± 0.0000 (med 0.0000; 0.0000–0.0000) | 0.7741 ± 0.0135 (med 0.7786; 0.7502–0.7826) | 0.0000 ± 0.0000 (med 0.0000; 0.0000–0.0000) |

### Zero-day reliability: share of seeds with detection >= 80%

| arm | tier | n_seeds | share_of_seeds | unknown_detection_rate_min | unknown_detection_rate_max |
|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 1.0000 | 0.9943 | 0.9989 |
| A_decorr | 40 | 5 | 1.0000 | 0.8965 | 0.9977 |
| A_decorr | 30 | 5 | 1.0000 | 0.8931 | 0.9954 |
| A_decorr | 25 | 5 | 1.0000 | 0.9716 | 0.9966 |
| A_decorr | 20 | 5 | 0.8000 | 0.7600 | 0.9397 |
| A_decorr | 15 | 5 | 0.6000 | 0.4915 | 0.9135 |
| C_no_dst_port | 57 | 5 | 1.0000 | 0.9363 | 0.9704 |
| C_no_dst_port | 40 | 5 | 1.0000 | 0.8840 | 0.9625 |
| C_no_dst_port | 30 | 5 | 1.0000 | 0.9329 | 0.9693 |
| C_no_dst_port | 25 | 5 | 1.0000 | 0.9317 | 0.9738 |
| C_no_dst_port | 20 | 5 | 0.8000 | 0.7600 | 0.9397 |
| C_no_dst_port | 15 | 5 | 0.6000 | 0.4915 | 0.9135 |
| D_original83 | 83 | 5 | 1.0000 | 0.9727 | 0.9989 |
| D_original83 | 40 | 5 | 1.0000 | 0.8669 | 0.9989 |
| D_original83 | 30 | 5 | 1.0000 | 0.8487 | 0.9761 |
| D_original83 | 25 | 5 | 1.0000 | 0.8453 | 0.9659 |
| D_original83 | 20 | 5 | 0.4000 | 0.1069 | 0.9147 |
| D_original83 | 15 | 5 | 0.0000 | 0.0796 | 0.1877 |

## Does the ranked selection beat random and worst-N?

Paired by seed, ranked minus baseline; verdict = whether the 95% interval of the difference excludes 0 (with 5 seeds treat as indicative).

| baseline | tier | metric | set | n_pairs | ranked_mean | baseline_mean | mean_diff_ranked_minus_baseline | ci95_low | ci95_high | cohens_dz | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| random | 40 | f1 | closed-set | 5 | 0.9833 | 0.9854 | -0.00206 | -0.006178 | 0.002058 | -0.6212 | not distinguishable |
| random | 40 | false_positive_rate | closed-set | 5 | 0.00432 | 0.00428 | 4e-05 | -2.801e-05 | 0.000108 | 0.7303 | not distinguishable |
| random | 40 | unknown_detection_rate | open-set | 5 | 0.9641 | 0.9743 | -0.01022 | -0.02639 | 0.005949 | -0.7848 | not distinguishable |
| random | 40 | unknown_auroc | open-set | 5 | 0.9899 | 0.9928 | -0.00286 | -0.005008 | -0.0007119 | -1.653 | ranked worse |
| random | 30 | f1 | closed-set | 5 | 0.9836 | 0.9842 | -0.00064 | -0.005067 | 0.003787 | -0.1795 | not distinguishable |
| random | 30 | false_positive_rate | closed-set | 5 | 0.00442 | 0.00538 | -0.00096 | -0.002903 | 0.0009827 | -0.6136 | not distinguishable |
| random | 30 | unknown_detection_rate | open-set | 5 | 0.9554 | 0.9825 | -0.02708 | -0.05532 | 0.001163 | -1.191 | not distinguishable |
| random | 30 | unknown_auroc | open-set | 5 | 0.9921 | 0.9924 | -0.00034 | -0.002852 | 0.002172 | -0.1681 | not distinguishable |
| random | 25 | f1 | closed-set | 5 | 0.9742 | 0.9768 | -0.00256 | -0.02023 | 0.01511 | -0.1799 | not distinguishable |
| random | 25 | false_positive_rate | closed-set | 5 | 0.00738 | 0.00604 | 0.00134 | -0.0004282 | 0.003108 | 0.941 | not distinguishable |
| random | 25 | unknown_detection_rate | open-set | 5 | 0.9857 | 0.5037 | 0.4819 | 0.04822 | 0.9156 | 1.38 | ranked better |
| random | 25 | unknown_auroc | open-set | 5 | 0.9943 | 0.8996 | 0.09472 | -0.01071 | 0.2002 | 1.115 | not distinguishable |
| random | 20 | f1 | closed-set | 5 | 0.9688 | 0.9818 | -0.013 | -0.02046 | -0.005535 | -2.162 | ranked worse |
| random | 20 | false_positive_rate | closed-set | 5 | 0.00726 | 0.00434 | 0.00292 | 0.0008847 | 0.004955 | 1.781 | ranked worse |
| random | 20 | unknown_detection_rate | open-set | 5 | 0.9022 | 0.7247 | 0.1775 | -0.2675 | 0.6225 | 0.4953 | not distinguishable |
| random | 20 | unknown_auroc | open-set | 5 | 0.9778 | 0.9457 | 0.03214 | -0.03428 | 0.09856 | 0.6008 | not distinguishable |
| random | 15 | f1 | closed-set | 5 | 0.9772 | 0.9714 | 0.00576 | -0.0002557 | 0.01178 | 1.189 | not distinguishable |
| random | 15 | false_positive_rate | closed-set | 5 | 0.00742 | 0.007 | 0.00042 | -0.00156 | 0.0024 | 0.2634 | not distinguishable |
| random | 15 | unknown_detection_rate | open-set | 5 | 0.7832 | 0.6592 | 0.124 | -0.4402 | 0.6882 | 0.2729 | not distinguishable |
| random | 15 | unknown_auroc | open-set | 5 | 0.9524 | 0.9043 | 0.04814 | -0.06698 | 0.1633 | 0.5192 | not distinguishable |
| worst | 40 | f1 | closed-set | 5 | 0.9833 | 0.9872 | -0.00384 | -0.008904 | 0.001224 | -0.9416 | not distinguishable |
| worst | 40 | false_positive_rate | closed-set | 5 | 0.00432 | 0.00336 | 0.00096 | -0.001241 | 0.003161 | 0.5415 | not distinguishable |
| worst | 40 | unknown_detection_rate | open-set | 5 | 0.9641 | 0.9454 | 0.01868 | -0.03332 | 0.07068 | 0.446 | not distinguishable |
| worst | 40 | unknown_auroc | open-set | 5 | 0.9899 | 0.9883 | 0.00162 | -0.002059 | 0.005299 | 0.5468 | not distinguishable |
| worst | 30 | f1 | closed-set | 5 | 0.9836 | 0.2971 | 0.6865 | 0.5093 | 0.8637 | 4.811 | ranked better |
| worst | 30 | false_positive_rate | closed-set | 5 | 0.00442 | 0.4807 | -0.4763 | -0.8634 | -0.08921 | -1.528 | ranked better |
| worst | 30 | unknown_detection_rate | open-set | 5 | 0.9554 | 0.00022 | 0.9552 | 0.9033 | 1.007 | 22.86 | ranked better |
| worst | 30 | unknown_auroc | open-set | 5 | 0.9921 | 0.5001 | 0.4919 | 0.488 | 0.4958 | 157 | ranked better |
| worst | 25 | f1 | closed-set | 5 | 0.9742 | 0.8115 | 0.1627 | 0.1469 | 0.1784 | 12.85 | ranked better |
| worst | 25 | false_positive_rate | closed-set | 5 | 0.00738 | 0.03252 | -0.02514 | -0.0259 | -0.02438 | -40.89 | ranked better |
| worst | 25 | unknown_detection_rate | open-set | 5 | 0.9857 | 0.268 | 0.7176 | 0.5972 | 0.8381 | 7.399 | ranked better |
| worst | 25 | unknown_auroc | open-set | 5 | 0.9943 | 0.8809 | 0.1134 | 0.1088 | 0.118 | 30.9 | ranked better |
| worst | 20 | f1 | closed-set | 5 | 0.9688 | 0.5448 | 0.4241 | 0.4179 | 0.4302 | 85.63 | ranked better |
| worst | 20 | false_positive_rate | closed-set | 5 | 0.00726 | 0.1965 | -0.1893 | -0.1903 | -0.1882 | -231.6 | ranked better |
| worst | 20 | unknown_detection_rate | open-set | 5 | 0.9022 | 0.0819 | 0.8203 | 0.7216 | 0.919 | 10.32 | ranked better |
| worst | 20 | unknown_auroc | open-set | 5 | 0.9778 | 0.8255 | 0.1523 | 0.1441 | 0.1606 | 22.92 | ranked better |
| worst | 15 | f1 | closed-set | 5 | 0.9772 | 0.3446 | 0.6325 | 0.6269 | 0.6382 | 138.6 | ranked better |
| worst | 15 | false_positive_rate | closed-set | 5 | 0.00742 | 0.2941 | -0.2867 | -0.2874 | -0.286 | -521.7 | ranked better |
| worst | 15 | unknown_detection_rate | open-set | 5 | 0.7832 | 0 | 0.7832 | 0.5661 | 1 | 4.479 | ranked better |
| worst | 15 | unknown_auroc | open-set | 5 | 0.9524 | 0.7741 | 0.1784 | 0.1455 | 0.2112 | 6.748 | ranked better |

## Error tracking: Normal → Portscan (share of Normal test flows called Portscan)

| arm | tier | n_seeds | rate |
|---|---|---|---|
| A_decorr | 58 | 5 | 0.0043 ± 0.0023 (med 0.0034; 0.0031–0.0084) |
| A_decorr | 40 | 5 | 0.0043 ± 0.0023 (med 0.0034; 0.0032–0.0084) |
| A_decorr | 30 | 5 | 0.0044 ± 0.0023 (med 0.0034; 0.0032–0.0084) |
| A_decorr | 25 | 5 | 0.0073 ± 0.0007 (med 0.0070; 0.0070–0.0085) |
| A_decorr | 20 | 5 | 0.0072 ± 0.0007 (med 0.0070; 0.0069–0.0084) |
| A_decorr | 15 | 5 | 0.0073 ± 0.0007 (med 0.0070; 0.0069–0.0085) |
| C_no_dst_port | 57 | 5 | 0.0038 ± 0.0024 (med 0.0032; 0.0021–0.0080) |
| C_no_dst_port | 40 | 5 | 0.0038 ± 0.0024 (med 0.0032; 0.0021–0.0080) |
| C_no_dst_port | 30 | 5 | 0.0040 ± 0.0015 (med 0.0034; 0.0032–0.0066) |
| C_no_dst_port | 25 | 5 | 0.0072 ± 0.0007 (med 0.0069; 0.0069–0.0084) |
| C_no_dst_port | 20 | 5 | 0.0072 ± 0.0007 (med 0.0070; 0.0069–0.0084) |
| C_no_dst_port | 15 | 5 | 0.0073 ± 0.0007 (med 0.0070; 0.0069–0.0085) |
| D_original83 | 83 | 5 | 0.0042 ± 0.0021 (med 0.0033; 0.0031–0.0080) |
| D_original83 | 40 | 5 | 0.0044 ± 0.0023 (med 0.0034; 0.0032–0.0085) |
| D_original83 | 30 | 5 | 0.0072 ± 0.0007 (med 0.0069; 0.0068–0.0084) |
| D_original83 | 25 | 5 | 0.0069 ± 0.0011 (med 0.0069; 0.0054–0.0084) |
| D_original83 | 20 | 5 | 0.0072 ± 0.0007 (med 0.0069; 0.0069–0.0084) |
| D_original83 | 15 | 5 | 0.0072 ± 0.0007 (med 0.0069; 0.0069–0.0085) |

## Per-class precision / recall / F1 (arm A, ranked; all classes and arms are in report/per_class_metrics.csv)

| class | tier | precision | recall | F1 |
|---|---|---|---|---|
| Normal | 58 | 0.9991 ± 0.0001 (med 0.9991; 0.9991–0.9992) | 0.9957 ± 0.0023 (med 0.9966; 0.9915–0.9969) | 0.9974 ± 0.0012 (med 0.9979; 0.9953–0.9980) |
| Normal | 40 | 0.9991 ± 0.0000 (med 0.9991; 0.9991–0.9992) | 0.9957 ± 0.0023 (med 0.9966; 0.9916–0.9968) | 0.9974 ± 0.0012 (med 0.9979; 0.9953–0.9980) |
| Normal | 30 | 0.9993 ± 0.0001 (med 0.9994; 0.9992–0.9994) | 0.9956 ± 0.0023 (med 0.9965; 0.9915–0.9968) | 0.9974 ± 0.0012 (med 0.9979; 0.9953–0.9980) |
| Normal | 25 | 0.9989 ± 0.0003 (med 0.9988; 0.9985–0.9992) | 0.9926 ± 0.0006 (med 0.9929; 0.9915–0.9930) | 0.9958 ± 0.0003 (med 0.9958; 0.9953–0.9960) |
| Normal | 20 | 0.9985 ± 0.0002 (med 0.9984; 0.9984–0.9989) | 0.9927 ± 0.0006 (med 0.9930; 0.9916–0.9931) | 0.9956 ± 0.0003 (med 0.9957; 0.9950–0.9959) |
| Normal | 15 | 0.9990 ± 0.0002 (med 0.9990; 0.9987–0.9991) | 0.9926 ± 0.0007 (med 0.9929; 0.9914–0.9929) | 0.9958 ± 0.0004 (med 0.9959; 0.9951–0.9960) |
| Portscan | 58 | 0.9542 ± 0.0229 (med 0.9634; 0.9133–0.9659) | 0.9977 ± 0.0000 (med 0.9977; 0.9976–0.9977) | 0.9753 ± 0.0122 (med 0.9802; 0.9536–0.9816) |
| Portscan | 40 | 0.9541 ± 0.0230 (med 0.9634; 0.9131–0.9655) | 0.9972 ± 0.0002 (med 0.9971; 0.9971–0.9976) | 0.9751 ± 0.0122 (med 0.9800; 0.9532–0.9813) |
| Portscan | 30 | 0.9532 ± 0.0224 (med 0.9624; 0.9131–0.9652) | 0.9982 ± 0.0006 (med 0.9983; 0.9972–0.9988) | 0.9750 ± 0.0119 (med 0.9800; 0.9538–0.9809) |
| Portscan | 25 | 0.9233 ± 0.0063 (med 0.9264; 0.9121–0.9267) | 0.9978 ± 0.0007 (med 0.9976; 0.9972–0.9988) | 0.9591 ± 0.0033 (med 0.9606; 0.9532–0.9613) |
| Portscan | 20 | 0.9245 ± 0.0063 (med 0.9272; 0.9132–0.9276) | 0.9974 ± 0.0002 (med 0.9974; 0.9972–0.9977) | 0.9595 ± 0.0034 (med 0.9611; 0.9534–0.9612) |
| Portscan | 15 | 0.9241 ± 0.0064 (med 0.9269; 0.9126–0.9273) | 0.9974 ± 0.0003 (med 0.9974; 0.9971–0.9977) | 0.9593 ± 0.0034 (med 0.9608; 0.9532–0.9610) |

## Paired comparisons (first minus second; effect sizes first; Holm-corrected p within each family)

| family | metric | set | tier | n_pairs | mean_diff | ci95_low | ci95_high | cohens_dz | share_first_larger | wilcoxon_p_holm | min_attainable_p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A_decorr: tier vs whole pool | f1 | closed-set | 40 | 5 | 0.00034 | -0.0004183 | 0.001098 | 0.5567 | 0.4 | 1 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 30 | 5 | 0.0006 | -0.001047 | 0.002247 | 0.4523 | 0.6 | 1 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 25 | 5 | -0.0088 | -0.01728 | -0.0003202 | -1.289 | 0.2 | 0.375 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 20 | 5 | -0.01416 | -0.01752 | -0.0108 | -5.231 | 0 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 15 | 5 | -0.00584 | -0.007407 | -0.004273 | -4.627 | 0 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 40 | 5 | -1.735e-19 | -8.78e-05 | 8.78e-05 | -2.453e-15 | 0.2 | 1 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 30 | 5 | 0.0001 | -5.207e-05 | 0.0002521 | 0.8165 | 0.6 | 0.5 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 25 | 5 | 0.00306 | 0.0009245 | 0.005196 | 1.779 | 0.8 | 0.5 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 20 | 5 | 0.00294 | 0.0008208 | 0.005059 | 1.723 | 0.8 | 0.5 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 15 | 5 | 0.0031 | 0.001013 | 0.005187 | 1.844 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 40 | 5 | -0.03252 | -0.08491 | 0.01987 | -0.7707 | 0.2 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 30 | 5 | -0.04118 | -0.09198 | 0.009621 | -1.007 | 0 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 25 | 5 | -0.01092 | -0.02278 | 0.0009447 | -1.143 | 0 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 20 | 5 | -0.0944 | -0.1948 | 0.005951 | -1.168 | 0 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 15 | 5 | -0.2134 | -0.4316 | 0.004773 | -1.215 | 0 | 0.3125 | 0.0625 |
| C_no_dst_port: tier vs whole pool | f1 | closed-set | 40 | 5 | -0.00106 | -0.004626 | 0.002506 | -0.3691 | 0.4 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | f1 | closed-set | 30 | 5 | -0.0028 | -0.006435 | 0.0008349 | -0.9565 | 0 | 0.3125 | 0.0625 |
| C_no_dst_port: tier vs whole pool | f1 | closed-set | 25 | 5 | 0.00084 | -0.009748 | 0.01143 | 0.09851 | 0.2 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | f1 | closed-set | 20 | 5 | -0.01122 | -0.02111 | -0.001334 | -1.409 | 0.2 | 0.5 | 0.0625 |
| C_no_dst_port: tier vs whole pool | f1 | closed-set | 15 | 5 | -0.0029 | -0.009917 | 0.004117 | -0.5131 | 0.2 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | false_positive_rate | closed-set | 40 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | false_positive_rate | closed-set | 30 | 5 | 0.00022 | -0.00102 | 0.00146 | 0.2203 | 0.6 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | false_positive_rate | closed-set | 25 | 5 | 0.00344 | 0.001304 | 0.005576 | 2 | 1 | 0.3125 | 0.0625 |
| C_no_dst_port: tier vs whole pool | false_positive_rate | closed-set | 20 | 5 | 0.00344 | 0.001246 | 0.005634 | 1.947 | 1 | 0.3125 | 0.0625 |
| C_no_dst_port: tier vs whole pool | false_positive_rate | closed-set | 15 | 5 | 0.0036 | 0.001448 | 0.005752 | 2.077 | 1 | 0.3125 | 0.0625 |
| C_no_dst_port: tier vs whole pool | unknown_detection_rate | open-set | 40 | 5 | -0.01866 | -0.07024 | 0.03292 | -0.4492 | 0.2 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | unknown_detection_rate | open-set | 30 | 5 | 0.00158 | -0.0308 | 0.03396 | 0.06058 | 0.4 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | unknown_detection_rate | open-set | 25 | 5 | -0.00208 | -0.02887 | 0.02471 | -0.09639 | 0.6 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | unknown_detection_rate | open-set | 20 | 5 | -0.05528 | -0.1643 | 0.05377 | -0.6294 | 0.2 | 0.5 | 0.0625 |
| C_no_dst_port: tier vs whole pool | unknown_detection_rate | open-set | 15 | 5 | -0.1743 | -0.4034 | 0.05482 | -0.9446 | 0 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | f1 | closed-set | 40 | 5 | 0.00172 | -0.007148 | 0.01059 | 0.2408 | 0.8 | 0.9375 | 0.0625 |
| D_original83: tier vs whole pool | f1 | closed-set | 30 | 5 | -0.0041 | -0.01585 | 0.007655 | -0.4331 | 0.2 | 0.9375 | 0.0625 |
| D_original83: tier vs whole pool | f1 | closed-set | 25 | 5 | -0.00632 | -0.01909 | 0.006452 | -0.6144 | 0.2 | 0.9375 | 0.0625 |
| D_original83: tier vs whole pool | f1 | closed-set | 20 | 5 | -0.0095 | -0.01844 | -0.0005643 | -1.32 | 0 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | f1 | closed-set | 15 | 5 | -0.01386 | -0.02439 | -0.003327 | -1.634 | 0 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | false_positive_rate | closed-set | 40 | 5 | 0.0002 | -6.34e-05 | 0.0004634 | 0.9428 | 0.6 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | false_positive_rate | closed-set | 30 | 5 | 0.00298 | 0.001184 | 0.004776 | 2.06 | 1 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | false_positive_rate | closed-set | 25 | 5 | 0.0027 | 0.000955 | 0.004445 | 1.921 | 1 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | false_positive_rate | closed-set | 20 | 5 | 0.00312 | 0.001294 | 0.004946 | 2.122 | 1 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | false_positive_rate | closed-set | 15 | 5 | 0.00316 | 0.001374 | 0.004946 | 2.197 | 1 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | unknown_detection_rate | open-set | 40 | 5 | -0.03252 | -0.08498 | 0.01994 | -0.7697 | 0.2 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | unknown_detection_rate | open-set | 30 | 5 | -0.09352 | -0.1748 | -0.0122 | -1.428 | 0.2 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | unknown_detection_rate | open-set | 25 | 5 | -0.09942 | -0.1812 | -0.0176 | -1.509 | 0 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | unknown_detection_rate | open-set | 20 | 5 | -0.5222 | -0.9932 | -0.05117 | -1.377 | 0 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | unknown_detection_rate | open-set | 15 | 5 | -0.8446 | -0.9043 | -0.7849 | -17.56 | 0 | 0.3125 | 0.0625 |
| A ranked vs random subset | f1 | closed-set | 15 | 5 | 0.00576 | -0.0002557 | 0.01178 | 1.189 | 1 | 0.3125 | 0.0625 |
| A ranked vs random subset | f1 | closed-set | 20 | 5 | -0.013 | -0.02046 | -0.005535 | -2.162 | 0 | 0.3125 | 0.0625 |
| A ranked vs random subset | f1 | closed-set | 25 | 5 | -0.00256 | -0.02023 | 0.01511 | -0.1799 | 0.4 | 1 | 0.0625 |
| A ranked vs random subset | f1 | closed-set | 30 | 5 | -0.00064 | -0.005067 | 0.003787 | -0.1795 | 0.6 | 1 | 0.0625 |
| A ranked vs random subset | f1 | closed-set | 40 | 5 | -0.00206 | -0.006178 | 0.002058 | -0.6212 | 0.2 | 0.9375 | 0.0625 |
| A ranked vs random subset | false_positive_rate | closed-set | 15 | 5 | 0.00042 | -0.00156 | 0.0024 | 0.2634 | 0.6 | 1 | 0.0625 |
| A ranked vs random subset | false_positive_rate | closed-set | 20 | 5 | 0.00292 | 0.0008847 | 0.004955 | 1.781 | 0.8 | 0.5 | 0.0625 |
| A ranked vs random subset | false_positive_rate | closed-set | 25 | 5 | 0.00134 | -0.0004282 | 0.003108 | 0.941 | 1 | 0.3125 | 0.0625 |
| A ranked vs random subset | false_positive_rate | closed-set | 30 | 5 | -0.00096 | -0.002903 | 0.0009827 | -0.6136 | 0 | 1 | 0.0625 |
| A ranked vs random subset | false_positive_rate | closed-set | 40 | 5 | 4e-05 | -2.801e-05 | 0.000108 | 0.7303 | 0.4 | 1 | 0.0625 |
| A ranked vs random subset | unknown_detection_rate | open-set | 15 | 5 | 0.124 | -0.4402 | 0.6882 | 0.2729 | 0.6 | 0.9375 | 0.0625 |
| A ranked vs random subset | unknown_detection_rate | open-set | 20 | 5 | 0.1775 | -0.2675 | 0.6225 | 0.4953 | 0.8 | 0.9375 | 0.0625 |
| A ranked vs random subset | unknown_detection_rate | open-set | 25 | 5 | 0.4819 | 0.04822 | 0.9156 | 1.38 | 1 | 0.3125 | 0.0625 |
| A ranked vs random subset | unknown_detection_rate | open-set | 30 | 5 | -0.02708 | -0.05532 | 0.001163 | -1.191 | 0.2 | 0.5 | 0.0625 |
| A ranked vs random subset | unknown_detection_rate | open-set | 40 | 5 | -0.01022 | -0.02639 | 0.005949 | -0.7848 | 0.4 | 0.9375 | 0.0625 |
| A ranked vs worst-N | f1 | closed-set | 15 | 5 | 0.6325 | 0.6269 | 0.6382 | 138.6 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | f1 | closed-set | 20 | 5 | 0.4241 | 0.4179 | 0.4302 | 85.63 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | f1 | closed-set | 25 | 5 | 0.1627 | 0.1469 | 0.1784 | 12.85 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | f1 | closed-set | 30 | 5 | 0.6865 | 0.5093 | 0.8637 | 4.811 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | f1 | closed-set | 40 | 5 | -0.00384 | -0.008904 | 0.001224 | -0.9416 | 0.2 | 0.3125 | 0.0625 |
| A ranked vs worst-N | false_positive_rate | closed-set | 15 | 5 | -0.2867 | -0.2874 | -0.286 | -521.7 | 0 | 0.3125 | 0.0625 |
| A ranked vs worst-N | false_positive_rate | closed-set | 20 | 5 | -0.1893 | -0.1903 | -0.1882 | -231.6 | 0 | 0.3125 | 0.0625 |
| A ranked vs worst-N | false_positive_rate | closed-set | 25 | 5 | -0.02514 | -0.0259 | -0.02438 | -40.89 | 0 | 0.3125 | 0.0625 |
| A ranked vs worst-N | false_positive_rate | closed-set | 30 | 5 | -0.4763 | -0.8634 | -0.08921 | -1.528 | 0 | 0.3125 | 0.0625 |
| A ranked vs worst-N | false_positive_rate | closed-set | 40 | 5 | 0.00096 | -0.001241 | 0.003161 | 0.5415 | 0.6 | 0.3125 | 0.0625 |
| A ranked vs worst-N | unknown_detection_rate | open-set | 15 | 5 | 0.7832 | 0.5661 | 1 | 4.479 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | unknown_detection_rate | open-set | 20 | 5 | 0.8203 | 0.7216 | 0.919 | 10.32 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | unknown_detection_rate | open-set | 25 | 5 | 0.7176 | 0.5972 | 0.8381 | 7.399 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | unknown_detection_rate | open-set | 30 | 5 | 0.9552 | 0.9033 | 1.007 | 22.86 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | unknown_detection_rate | open-set | 40 | 5 | 0.01868 | -0.03332 | 0.07068 | 0.446 | 0.6 | 0.4375 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | f1 | closed-set | 15 | 5 | 0.01002 | 0.003449 | 0.01659 | 1.894 | 1 | 0.3125 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | f1 | closed-set | 20 | 5 | -0.00266 | -0.009745 | 0.004425 | -0.4661 | 0.4 | 1 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | f1 | closed-set | 25 | 5 | -0.00048 | -0.005556 | 0.004596 | -0.1174 | 0.8 | 1 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | f1 | closed-set | 30 | 5 | 0.0067 | -0.000191 | 0.01359 | 1.207 | 1 | 0.3125 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | f1 | closed-set | 40 | 5 | 0.00062 | -0.002404 | 0.003644 | 0.2546 | 0.2 | 1 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | false_positive_rate | closed-set | 15 | 5 | 4e-05 | -0.0001016 | 0.0001816 | 0.3508 | 0.4 | 0.5 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | false_positive_rate | closed-set | 20 | 5 | -8e-05 | -0.0001355 | -2.447e-05 | -1.789 | 0 | 0.5 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | false_positive_rate | closed-set | 25 | 5 | 0.00046 | -0.0004029 | 0.001323 | 0.6619 | 1 | 0.3125 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | false_positive_rate | closed-set | 30 | 5 | -0.00278 | -0.004781 | -0.000779 | -1.725 | 0.2 | 0.5 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | false_positive_rate | closed-set | 40 | 5 | -0.0001 | -0.0002521 | 5.207e-05 | -0.8165 | 0 | 0.5 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | unknown_detection_rate | open-set | 15 | 5 | 0.6355 | 0.3762 | 0.8948 | 3.044 | 1 | 0.3125 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | unknown_detection_rate | open-set | 20 | 5 | 0.4321 | -0.01909 | 0.8833 | 1.189 | 1 | 0.3125 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | unknown_detection_rate | open-set | 25 | 5 | 0.09282 | 0.008295 | 0.1773 | 1.364 | 1 | 0.3125 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | unknown_detection_rate | open-set | 30 | 5 | 0.05666 | -0.02474 | 0.1381 | 0.8643 | 0.8 | 0.3125 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | unknown_detection_rate | open-set | 40 | 5 | 0.00432 | -0.08941 | 0.09805 | 0.05723 | 0.6 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | f1 | closed-set | 15 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | f1 | closed-set | 20 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | f1 | closed-set | 25 | 5 | -0.0067 | -0.01385 | 0.0004506 | -1.163 | 0 | 0.3125 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | f1 | closed-set | 30 | 5 | 0.00634 | -0.0002913 | 0.01297 | 1.187 | 1 | 0.3125 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | f1 | closed-set | 40 | 5 | 0.00434 | -0.003256 | 0.01194 | 0.7094 | 0.8 | 0.5625 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | false_positive_rate | closed-set | 15 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | false_positive_rate | closed-set | 20 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | false_positive_rate | closed-set | 25 | 5 | 0.00012 | 1.611e-05 | 0.0002239 | 1.434 | 0.8 | 0.625 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | false_positive_rate | closed-set | 30 | 5 | 0.00038 | -0.0006071 | 0.001367 | 0.478 | 0.4 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | false_positive_rate | closed-set | 40 | 5 | 0.0005 | -0.0001208 | 0.001121 | 1 | 0.8 | 0.625 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | unknown_detection_rate | open-set | 15 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | unknown_detection_rate | open-set | 20 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | unknown_detection_rate | open-set | 25 | 5 | 0.03028 | 0.001328 | 0.05923 | 1.299 | 1 | 0.3125 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | unknown_detection_rate | open-set | 30 | 5 | -0.00364 | -0.05444 | 0.04716 | -0.08898 | 0.6 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | unknown_detection_rate | open-set | 40 | 5 | 0.02526 | -0.05556 | 0.1061 | 0.3881 | 0.6 | 1 | 0.0625 |

## Explanation stability

| arm | tier | n_seeds | spearman_vs_full_mean | spearman_cross_seed_mean | top10_jaccard_vs_full_mean | dst_port_share_of_importance_mean |
|---|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 1.000 | 0.958 | 1.000 | 0.068 |
| A_decorr | 40 | 5 | 0.971 | 0.900 | 0.927 | 0.068 |
| A_decorr | 30 | 5 | 0.847 | 0.906 | 0.646 | 0.066 |
| A_decorr | 25 | 5 | 0.799 | 0.894 | 0.495 | 0.070 |
| A_decorr | 20 | 5 | 0.776 | 0.929 | 0.371 | nan |
| A_decorr | 15 | 5 | 0.813 | 0.931 | 0.333 | nan |
| C_no_dst_port | 57 | 5 | 1.000 | 0.947 | 1.000 | nan |
| C_no_dst_port | 40 | 5 | 0.973 | 0.908 | 0.855 | nan |
| C_no_dst_port | 30 | 5 | 0.875 | 0.900 | 0.568 | nan |
| C_no_dst_port | 25 | 5 | 0.803 | 0.917 | 0.520 | nan |
| C_no_dst_port | 20 | 5 | 0.827 | 0.929 | 0.412 | nan |
| C_no_dst_port | 15 | 5 | 0.849 | 0.931 | 0.371 | nan |
| D_original83 | 83 | 5 | 1.000 | 0.953 | 1.000 | 0.071 |
| D_original83 | 40 | 5 | 0.877 | 0.904 | 0.593 | 0.069 |
| D_original83 | 30 | 5 | 0.766 | 0.874 | 0.495 | nan |
| D_original83 | 25 | 5 | 0.717 | 0.864 | 0.475 | nan |
| D_original83 | 20 | 5 | 0.604 | 0.905 | 0.317 | nan |
| D_original83 | 15 | 5 | 0.652 | 0.880 | 0.235 | nan |

## Open-set threshold: validation-only selection

The threshold is the 5% quantile of the max-probability of the KNOWN VALIDATION flows. The study asserts, for every fit, that it equals that quantile recomputed independently from the validation probabilities (a fit that disagrees aborts the run). Below: the false-Unknown rate this threshold gives on validation (target 0.05) and on the known test flows (it rises under the train-to-test shift).

| arm | method | tier | n_fits | val_false_unknown_mean | val_false_unknown_min | val_false_unknown_max | test_false_unknown_mean | test_false_unknown_max |
|---|---|---|---|---|---|---|---|---|
| A_decorr | random | 40 | 5 | 0.0238 | 0.0206 | 0.0272 | 0.0506 | 0.0559 |
| A_decorr | random | 30 | 5 | 0.0226 | 0.0203 | 0.0244 | 0.0514 | 0.0549 |
| A_decorr | random | 25 | 5 | 0.0242 | 0.0174 | 0.0313 | 0.0499 | 0.0530 |
| A_decorr | random | 20 | 5 | 0.0284 | 0.0193 | 0.0368 | 0.0511 | 0.0599 |
| A_decorr | random | 15 | 5 | 0.0402 | 0.0291 | 0.0684 | 0.0562 | 0.0698 |
| A_decorr | ranked | 58 | 5 | 0.0215 | 0.0170 | 0.0271 | 0.0498 | 0.0537 |
| A_decorr | ranked | 40 | 5 | 0.0222 | 0.0175 | 0.0267 | 0.0516 | 0.0560 |
| A_decorr | ranked | 30 | 5 | 0.0217 | 0.0160 | 0.0271 | 0.0506 | 0.0555 |
| A_decorr | ranked | 25 | 5 | 0.0227 | 0.0172 | 0.0291 | 0.0473 | 0.0522 |
| A_decorr | ranked | 20 | 5 | 0.0225 | 0.0176 | 0.0287 | 0.0482 | 0.0564 |
| A_decorr | ranked | 15 | 5 | 0.0275 | 0.0243 | 0.0309 | 0.0497 | 0.0548 |
| C_no_dst_port | ranked | 57 | 5 | 0.0228 | 0.0172 | 0.0297 | 0.0495 | 0.0548 |
| C_no_dst_port | ranked | 40 | 5 | 0.0224 | 0.0163 | 0.0301 | 0.0490 | 0.0523 |
| C_no_dst_port | ranked | 30 | 5 | 0.0232 | 0.0184 | 0.0287 | 0.0494 | 0.0521 |
| C_no_dst_port | ranked | 25 | 5 | 0.0231 | 0.0177 | 0.0288 | 0.0499 | 0.0561 |
| C_no_dst_port | ranked | 20 | 5 | 0.0225 | 0.0176 | 0.0287 | 0.0482 | 0.0564 |
| C_no_dst_port | ranked | 15 | 5 | 0.0275 | 0.0243 | 0.0309 | 0.0497 | 0.0548 |
| D_original83 | ranked | 83 | 5 | 0.0225 | 0.0172 | 0.0271 | 0.0503 | 0.0521 |
| D_original83 | ranked | 40 | 5 | 0.0215 | 0.0157 | 0.0258 | 0.0500 | 0.0583 |
| D_original83 | ranked | 30 | 5 | 0.0226 | 0.0169 | 0.0288 | 0.0503 | 0.0606 |
| D_original83 | ranked | 25 | 5 | 0.0219 | 0.0161 | 0.0288 | 0.0492 | 0.0549 |
| D_original83 | ranked | 20 | 5 | 0.0213 | 0.0178 | 0.0292 | 0.0429 | 0.0503 |
| D_original83 | ranked | 15 | 5 | 0.0281 | 0.0214 | 0.0360 | 0.0428 | 0.0457 |

## Reproducibility of the original experiment (arm D, same seeds, vs the preserved baseline files)

| tier | metric | n_seeds | max_abs_difference | mean_original | mean_new |
|---|---|---|---|---|---|
| 15 | accuracy | 5 | 0.001800 | 0.992420 | 0.992960 |
| 15 | f1 | 5 | 0.103600 | 0.908760 | 0.967140 |
| 15 | detection_rate | 5 | 0.002100 | 0.995640 | 0.994400 |
| 15 | false_positive_rate | 5 | 0.001300 | 0.007800 | 0.007380 |
| 15 | ece | 5 | 0.001000 | 0.006820 | 0.006760 |
| 15 | unknown_detection_rate | 5 | 0.800900 | 0.495560 | 0.147660 |
| 15 | unknown_auroc | 5 | 0.185100 | 0.894440 | 0.775820 |
| 20 | accuracy | 5 | 0.001800 | 0.992460 | 0.993180 |
| 20 | f1 | 5 | 0.092200 | 0.917720 | 0.971500 |
| 20 | detection_rate | 5 | 0.001500 | 0.994600 | 0.995180 |
| 20 | false_positive_rate | 5 | 0.001200 | 0.007740 | 0.007340 |
| 20 | ece | 5 | 0.001000 | 0.006820 | 0.006660 |
| 20 | unknown_detection_rate | 5 | 0.692800 | 0.506720 | 0.470080 |
| 20 | unknown_auroc | 5 | 0.090800 | 0.893480 | 0.921080 |
| 30 | accuracy | 5 | 0.001000 | 0.992720 | 0.993520 |
| 30 | f1 | 5 | 0.064800 | 0.918860 | 0.976900 |
| 30 | detection_rate | 5 | 0.002400 | 0.996300 | 0.996260 |
| 30 | false_positive_rate | 5 | 0.000600 | 0.007540 | 0.007200 |
| 30 | ece | 5 | 0.000600 | 0.006380 | 0.006220 |
| 30 | unknown_detection_rate | 5 | 0.146700 | 0.969960 | 0.898740 |
| 30 | unknown_auroc | 5 | 0.005400 | 0.985840 | 0.983640 |
| 40 | accuracy | 5 | 0.002400 | 0.994820 | 0.995840 |
| 40 | f1 | 5 | 0.090900 | 0.911840 | 0.982720 |
| 40 | detection_rate | 5 | 0.000700 | 0.997120 | 0.997100 |
| 40 | false_positive_rate | 5 | 0.001800 | 0.004880 | 0.004420 |
| 40 | ece | 5 | 0.001400 | 0.004580 | 0.004000 |
| 40 | unknown_detection_rate | 5 | 0.109200 | 0.994760 | 0.959740 |
| 40 | unknown_auroc | 5 | 0.004500 | 0.991100 | 0.990580 |
| 83 | accuracy | 5 | 0.003700 | 0.994560 | 0.995860 |
| 83 | f1 | 5 | 0.089500 | 0.911580 | 0.981000 |
| 83 | detection_rate | 5 | 0.002200 | 0.997200 | 0.996400 |
| 83 | false_positive_rate | 5 | 0.003800 | 0.005140 | 0.004220 |
| 83 | ece | 5 | 0.002900 | 0.004640 | 0.003980 |
| 83 | unknown_detection_rate | 5 | 0.027300 | 0.999540 | 0.992260 |
| 83 | unknown_auroc | 5 | 0.003100 | 0.990420 | 0.991740 |

## Integrity checks

| arm | method | n_fits |
|---|---|---|
| ALL | test_hash distinct values (must be 1) | 1 |
| ALL | unknown_hash distinct values (must be 1) | 1 |
| ALL | fits whose validation false-Unknown rate is within 2-6% of the 5% target | 104 |
| ALL | all fits | 140 |
| A_decorr | random | 25 |
| A_decorr | ranked | 30 |
| A_decorr | worst | 25 |
| C_no_dst_port | ranked | 30 |
| D_original83 | ranked | 30 |
