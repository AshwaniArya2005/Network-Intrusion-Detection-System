# Feature-reduction study: results (5 seeds)

Cells: mean ± std over seeds (median; min–max). Unit of replication = seed. Closed-set and open-set results are reported separately. See EXPERIMENT.md for the procedure and deviations.

## Closed-set results (known classes, test split)

### ranked

| arm | tier | seeds | Accuracy | Macro F1 | Normal false-positive rate | ECE (calibration error) |
|---|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 0.9943 ± 0.0016 (med 0.9946; 0.9921–0.9961) | 0.9208 ± 0.0105 (med 0.9183; 0.9089–0.9325) | 0.0056 ± 0.0020 (med 0.0053; 0.0032–0.0082) | 0.0049 ± 0.0016 (med 0.0039; 0.0036–0.0071) |
| A_decorr | 40 | 5 | 0.9946 ± 0.0017 (med 0.9945; 0.9927–0.9965) | 0.9196 ± 0.0108 (med 0.9186; 0.9080–0.9314) | 0.0052 ± 0.0021 (med 0.0054; 0.0029–0.0074) | 0.0048 ± 0.0016 (med 0.0042; 0.0029–0.0070) |
| A_decorr | 30 | 5 | 0.9954 ± 0.0018 (med 0.9962; 0.9921–0.9965) | 0.9274 ± 0.0084 (med 0.9312; 0.9156–0.9345) | 0.0045 ± 0.0023 (med 0.0034; 0.0032–0.0085) | 0.0046 ± 0.0015 (med 0.0042; 0.0032–0.0072) |
| A_decorr | 25 | 5 | 0.9926 ± 0.0004 (med 0.9925; 0.9920–0.9931) | 0.9179 ± 0.0076 (med 0.9159; 0.9114–0.9298) | 0.0079 ± 0.0006 (med 0.0078; 0.0071–0.0086) | 0.0068 ± 0.0006 (med 0.0068; 0.0062–0.0077) |
| A_decorr | 20 | 5 | 0.9926 ± 0.0006 (med 0.9929; 0.9919–0.9931) | 0.9097 ± 0.0139 (med 0.9109; 0.8876–0.9261) | 0.0075 ± 0.0007 (med 0.0072; 0.0069–0.0085) | 0.0067 ± 0.0006 (med 0.0064; 0.0062–0.0078) |
| A_decorr | 15 | 5 | 0.9926 ± 0.0006 (med 0.9929; 0.9919–0.9931) | 0.9102 ± 0.0133 (med 0.9126; 0.8886–0.9251) | 0.0076 ± 0.0007 (med 0.0072; 0.0070–0.0086) | 0.0066 ± 0.0006 (med 0.0065; 0.0060–0.0075) |
| C_no_dst_port | 57 | 5 | 0.9953 ± 0.0022 (med 0.9961; 0.9927–0.9973) | 0.9195 ± 0.0070 (med 0.9167; 0.9129–0.9310) | 0.0043 ± 0.0027 (med 0.0032; 0.0019–0.0074) | 0.0043 ± 0.0016 (med 0.0034; 0.0028–0.0066) |
| C_no_dst_port | 40 | 5 | 0.9952 ± 0.0022 (med 0.9959; 0.9926–0.9973) | 0.9173 ± 0.0085 (med 0.9150; 0.9101–0.9315) | 0.0043 ± 0.0027 (med 0.0033; 0.0018–0.0074) | 0.0045 ± 0.0017 (med 0.0034; 0.0029–0.0067) |
| C_no_dst_port | 30 | 5 | 0.9951 ± 0.0018 (med 0.9958; 0.9919–0.9960) | 0.9099 ± 0.0058 (med 0.9103; 0.9006–0.9165) | 0.0044 ± 0.0022 (med 0.0035; 0.0033–0.0084) | 0.0041 ± 0.0014 (med 0.0035; 0.0032–0.0067) |
| C_no_dst_port | 25 | 5 | 0.9929 ± 0.0006 (med 0.9930; 0.9920–0.9934) | 0.9246 ± 0.0094 (med 0.9293; 0.9087–0.9317) | 0.0075 ± 0.0006 (med 0.0074; 0.0070–0.0085) | 0.0065 ± 0.0005 (med 0.0063; 0.0062–0.0074) |
| C_no_dst_port | 20 | 5 | 0.9926 ± 0.0006 (med 0.9929; 0.9919–0.9931) | 0.9097 ± 0.0139 (med 0.9109; 0.8876–0.9261) | 0.0075 ± 0.0007 (med 0.0072; 0.0069–0.0085) | 0.0067 ± 0.0006 (med 0.0064; 0.0062–0.0078) |
| C_no_dst_port | 15 | 5 | 0.9926 ± 0.0006 (med 0.9929; 0.9919–0.9931) | 0.9102 ± 0.0133 (med 0.9126; 0.8886–0.9251) | 0.0076 ± 0.0007 (med 0.0072; 0.0070–0.0086) | 0.0066 ± 0.0006 (med 0.0065; 0.0060–0.0075) |
| D_original83 | 83 | 5 | 0.9946 ± 0.0021 (med 0.9944; 0.9922–0.9971) | 0.9116 ± 0.0107 (med 0.9155; 0.8927–0.9182) | 0.0051 ± 0.0026 (med 0.0053; 0.0020–0.0082) | 0.0046 ± 0.0019 (med 0.0039; 0.0024–0.0071) |
| D_original83 | 40 | 5 | 0.9948 ± 0.0017 (med 0.9958; 0.9920–0.9960) | 0.9118 ± 0.0103 (med 0.9141; 0.8946–0.9209) | 0.0049 ± 0.0022 (med 0.0038; 0.0033–0.0085) | 0.0046 ± 0.0018 (med 0.0040; 0.0033–0.0076) |
| D_original83 | 30 | 5 | 0.9927 ± 0.0005 (med 0.9928; 0.9920–0.9933) | 0.9189 ± 0.0064 (med 0.9163; 0.9134–0.9290) | 0.0075 ± 0.0005 (med 0.0075; 0.0069–0.0084) | 0.0064 ± 0.0007 (med 0.0062; 0.0058–0.0075) |
| D_original83 | 25 | 5 | 0.9927 ± 0.0005 (med 0.9926; 0.9919–0.9933) | 0.9149 ± 0.0025 (med 0.9148; 0.9113–0.9172) | 0.0076 ± 0.0006 (med 0.0077; 0.0069–0.0084) | 0.0065 ± 0.0006 (med 0.0062; 0.0059–0.0075) |
| D_original83 | 20 | 5 | 0.9925 ± 0.0006 (med 0.9926; 0.9918–0.9931) | 0.9177 ± 0.0198 (med 0.9269; 0.8841–0.9319) | 0.0077 ± 0.0006 (med 0.0076; 0.0070–0.0085) | 0.0068 ± 0.0006 (med 0.0066; 0.0062–0.0077) |
| D_original83 | 15 | 5 | 0.9924 ± 0.0005 (med 0.9926; 0.9918–0.9930) | 0.9088 ± 0.0207 (med 0.9132; 0.8740–0.9296) | 0.0078 ± 0.0006 (med 0.0076; 0.0071–0.0086) | 0.0068 ± 0.0006 (med 0.0067; 0.0063–0.0077) |

### random

| arm | tier | seeds | Accuracy | Macro F1 | Normal false-positive rate | ECE (calibration error) |
|---|---|---|---|---|---|---|
| A_decorr | 40 | 5 | 0.9945 ± 0.0018 (med 0.9940; 0.9922–0.9966) | 0.9200 ± 0.0178 (med 0.9286; 0.8949–0.9352) | 0.0053 ± 0.0022 (med 0.0058; 0.0029–0.0084) | 0.0045 ± 0.0017 (med 0.0047; 0.0028–0.0070) |
| A_decorr | 30 | 5 | 0.9944 ± 0.0016 (med 0.9940; 0.9929–0.9963) | 0.9248 ± 0.0207 (med 0.9380; 0.8942–0.9405) | 0.0055 ± 0.0021 (med 0.0065; 0.0032–0.0075) | 0.0048 ± 0.0015 (med 0.0052; 0.0032–0.0067) |
| A_decorr | 25 | 5 | 0.9937 ± 0.0014 (med 0.9932; 0.9926–0.9962) | 0.9325 ± 0.0058 (med 0.9320; 0.9239–0.9400) | 0.0064 ± 0.0017 (med 0.0070; 0.0035–0.0075) | 0.0055 ± 0.0014 (med 0.0058; 0.0032–0.0068) |
| A_decorr | 20 | 5 | 0.9935 ± 0.0013 (med 0.9931; 0.9923–0.9958) | 0.9217 ± 0.0135 (med 0.9167; 0.9092–0.9364) | 0.0066 ± 0.0018 (med 0.0069; 0.0037–0.0085) | 0.0053 ± 0.0014 (med 0.0057; 0.0033–0.0071) |
| A_decorr | 15 | 5 | 0.9925 ± 0.0017 (med 0.9925; 0.9903–0.9950) | 0.9163 ± 0.0121 (med 0.9171; 0.9039–0.9333) | 0.0075 ± 0.0016 (med 0.0079; 0.0049–0.0090) | 0.0064 ± 0.0015 (med 0.0066; 0.0039–0.0076) |

### worst

| arm | tier | seeds | Accuracy | Macro F1 | Normal false-positive rate | ECE (calibration error) |
|---|---|---|---|---|---|---|
| A_decorr | 40 | 5 | 0.9960 ± 0.0017 (med 0.9964; 0.9931–0.9972) | 0.9304 ± 0.0123 (med 0.9339; 0.9090–0.9391) | 0.0035 ± 0.0020 (med 0.0031; 0.0020–0.0069) | 0.0031 ± 0.0011 (med 0.0027; 0.0022–0.0049) |
| A_decorr | 30 | 5 | 0.9793 ± 0.0005 (med 0.9794; 0.9787–0.9800) | 0.8421 ± 0.0085 (med 0.8385; 0.8356–0.8569) | 0.0236 ± 0.0006 (med 0.0234; 0.0229–0.0244) | 0.0115 ± 0.0005 (med 0.0116; 0.0107–0.0121) |
| A_decorr | 25 | 5 | 0.9561 ± 0.0012 (med 0.9559; 0.9547–0.9573) | 0.7811 ± 0.0033 (med 0.7809; 0.7770–0.7851) | 0.0323 ± 0.0016 (med 0.0321; 0.0305–0.0340) | 0.0186 ± 0.0026 (med 0.0187; 0.0153–0.0213) |
| A_decorr | 20 | 5 | 0.8166 ± 0.0011 (med 0.8161; 0.8158–0.8182) | 0.5151 ± 0.0068 (med 0.5152; 0.5073–0.5256) | 0.1972 ± 0.0016 (med 0.1981; 0.1948–0.1985) | 0.0846 ± 0.0019 (med 0.0838; 0.0828–0.0873) |
| A_decorr | 15 | 5 | 0.6813 ± 0.0006 (med 0.6815; 0.6804–0.6820) | 0.3328 ± 0.0011 (med 0.3325; 0.3317–0.3346) | 0.2970 ± 0.0008 (med 0.2969; 0.2962–0.2981) | 0.0528 ± 0.0048 (med 0.0516; 0.0483–0.0589) |

## Open-set results (held-out zero-day families; threshold fixed on validation at 5% false-Unknown)

### ranked

| arm | tier | seeds | Zero-day detection rate | Zero-day AUROC | False-Unknown alarm rate (known test flows) |
|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 0.9957 ± 0.0097 (med 1.0000; 0.9784–1.0000) | 0.9907 ± 0.0025 (med 0.9900; 0.9878–0.9944) | 0.0772 ± 0.0094 (med 0.0752; 0.0680–0.0925) |
| A_decorr | 40 | 5 | 0.9954 ± 0.0102 (med 1.0000; 0.9772–1.0000) | 0.9885 ± 0.0032 (med 0.9885; 0.9847–0.9933) | 0.0792 ± 0.0108 (med 0.0760; 0.0700–0.0971) |
| A_decorr | 30 | 5 | 0.9966 ± 0.0070 (med 1.0000; 0.9841–1.0000) | 0.9947 ± 0.0010 (med 0.9944; 0.9935–0.9958) | 0.0881 ± 0.0084 (med 0.0887; 0.0797–0.0988) |
| A_decorr | 25 | 5 | 0.9991 ± 0.0021 (med 1.0000; 0.9954–1.0000) | 0.9939 ± 0.0016 (med 0.9939; 0.9917–0.9962) | 0.0872 ± 0.0074 (med 0.0884; 0.0761–0.0963) |
| A_decorr | 20 | 5 | 0.7693 ± 0.2394 (med 0.9135; 0.4005–0.9488) | 0.9348 ± 0.0228 (med 0.9406; 0.9061–0.9585) | 0.0977 ± 0.0087 (med 0.0971; 0.0847–0.1074) |
| A_decorr | 15 | 5 | 0.8683 ± 0.1081 (med 0.9238; 0.6780–0.9295) | 0.9474 ± 0.0154 (med 0.9531; 0.9212–0.9606) | 0.0948 ± 0.0074 (med 0.0951; 0.0846–0.1022) |
| C_no_dst_port | 57 | 5 | 0.9934 ± 0.0049 (med 0.9943; 0.9863–0.9977) | 0.9713 ± 0.0037 (med 0.9699; 0.9670–0.9765) | 0.0906 ± 0.0105 (med 0.0921; 0.0751–0.1037) |
| C_no_dst_port | 40 | 5 | 0.9904 ± 0.0055 (med 0.9920; 0.9841–0.9966) | 0.9721 ± 0.0050 (med 0.9730; 0.9668–0.9793) | 0.0918 ± 0.0113 (med 0.0899; 0.0755–0.1056) |
| C_no_dst_port | 30 | 5 | 0.9918 ± 0.0064 (med 0.9943; 0.9807–0.9966) | 0.9820 ± 0.0021 (med 0.9818; 0.9796–0.9852) | 0.0999 ± 0.0104 (med 0.1018; 0.0835–0.1090) |
| C_no_dst_port | 25 | 5 | 0.9936 ± 0.0013 (med 0.9932; 0.9920–0.9954) | 0.9859 ± 0.0033 (med 0.9854; 0.9826–0.9907) | 0.0976 ± 0.0083 (med 0.0992; 0.0833–0.1038) |
| C_no_dst_port | 20 | 5 | 0.7693 ± 0.2394 (med 0.9135; 0.4005–0.9488) | 0.9348 ± 0.0228 (med 0.9406; 0.9061–0.9585) | 0.0977 ± 0.0087 (med 0.0971; 0.0847–0.1074) |
| C_no_dst_port | 15 | 5 | 0.8683 ± 0.1081 (med 0.9238; 0.6780–0.9295) | 0.9474 ± 0.0154 (med 0.9531; 0.9212–0.9606) | 0.0948 ± 0.0074 (med 0.0951; 0.0846–0.1022) |
| D_original83 | 83 | 5 | 0.9995 ± 0.0010 (med 1.0000; 0.9977–1.0000) | 0.9904 ± 0.0014 (med 0.9900; 0.9890–0.9928) | 0.0784 ± 0.0098 (med 0.0764; 0.0687–0.0944) |
| D_original83 | 40 | 5 | 0.9948 ± 0.0105 (med 1.0000; 0.9761–1.0000) | 0.9911 ± 0.0017 (med 0.9904; 0.9894–0.9937) | 0.0857 ± 0.0104 (med 0.0832; 0.0721–0.1003) |
| D_original83 | 30 | 5 | 0.9700 ± 0.0438 (med 0.9943; 0.8942–0.9966) | 0.9858 ± 0.0042 (med 0.9876; 0.9785–0.9887) | 0.0930 ± 0.0076 (med 0.0922; 0.0853–0.1056) |
| D_original83 | 25 | 5 | 0.9675 ± 0.0343 (med 0.9716; 0.9124–0.9966) | 0.9853 ± 0.0031 (med 0.9866; 0.9808–0.9878) | 0.0947 ± 0.0104 (med 0.0902; 0.0866–0.1116) |
| D_original83 | 20 | 5 | 0.5067 ± 0.3635 (med 0.2981; 0.2150–0.9397) | 0.8935 ± 0.0317 (med 0.8775; 0.8643–0.9303) | 0.0936 ± 0.0130 (med 0.0941; 0.0776–0.1075) |
| D_original83 | 15 | 5 | 0.4956 ± 0.3883 (med 0.2503; 0.1900–0.9647) | 0.8944 ± 0.0497 (med 0.8909; 0.8168–0.9452) | 0.0830 ± 0.0171 (med 0.0858; 0.0553–0.0989) |

### random

| arm | tier | seeds | Zero-day detection rate | Zero-day AUROC | False-Unknown alarm rate (known test flows) |
|---|---|---|---|---|---|
| A_decorr | 40 | 5 | 0.9957 ± 0.0084 (med 0.9989; 0.9807–1.0000) | 0.9903 ± 0.0023 (med 0.9894; 0.9877–0.9939) | 0.0778 ± 0.0085 (med 0.0740; 0.0691–0.0905) |
| A_decorr | 30 | 5 | 0.9966 ± 0.0048 (med 0.9989; 0.9886–1.0000) | 0.9914 ± 0.0018 (med 0.9913; 0.9892–0.9932) | 0.0822 ± 0.0106 (med 0.0843; 0.0702–0.0945) |
| A_decorr | 25 | 5 | 0.4376 ± 0.3357 (med 0.3015; 0.1729–0.9989) | 0.8743 ± 0.0997 (med 0.8952; 0.7127–0.9870) | 0.0858 ± 0.0146 (med 0.0920; 0.0685–0.1015) |
| A_decorr | 20 | 5 | 0.8391 ± 0.2065 (med 0.9078; 0.4767–0.9818) | 0.9528 ± 0.0298 (med 0.9680; 0.9032–0.9773) | 0.0774 ± 0.0104 (med 0.0768; 0.0630–0.0887) |
| A_decorr | 15 | 5 | 0.8710 ± 0.1463 (med 0.9181; 0.6257–1.0000) | 0.9673 ± 0.0243 (med 0.9747; 0.9243–0.9827) | 0.0761 ± 0.0087 (med 0.0735; 0.0658–0.0884) |

### worst

| arm | tier | seeds | Zero-day detection rate | Zero-day AUROC | False-Unknown alarm rate (known test flows) |
|---|---|---|---|---|---|
| A_decorr | 40 | 5 | 0.9943 ± 0.0127 (med 1.0000; 0.9716–1.0000) | 0.9843 ± 0.0020 (med 0.9845; 0.9813–0.9863) | 0.0666 ± 0.0063 (med 0.0650; 0.0612–0.0769) |
| A_decorr | 30 | 5 | 0.0774 ± 0.0215 (med 0.0785; 0.0432–0.1024) | 0.8466 ± 0.0057 (med 0.8477; 0.8391–0.8526) | 0.0537 ± 0.0052 (med 0.0548; 0.0462–0.0604) |
| A_decorr | 25 | 5 | 0.1199 ± 0.0068 (med 0.1183; 0.1115–0.1297) | 0.8848 ± 0.0033 (med 0.8860; 0.8811–0.8889) | 0.0258 ± 0.0019 (med 0.0258; 0.0234–0.0286) |
| A_decorr | 20 | 5 | 0.1975 ± 0.0661 (med 0.2332; 0.0819–0.2366) | 0.8321 ± 0.0072 (med 0.8334; 0.8252–0.8425) | 0.0572 ± 0.0128 (med 0.0612; 0.0350–0.0674) |
| A_decorr | 15 | 5 | 0.0000 ± 0.0000 (med 0.0000; 0.0000–0.0000) | 0.7837 ± 0.0009 (med 0.7833; 0.7829–0.7850) | 0.0000 ± 0.0000 (med 0.0000; 0.0000–0.0000) |

### Zero-day reliability: share of seeds with detection >= 80%

| arm | tier | n_seeds | share_of_seeds | unknown_detection_rate_min | unknown_detection_rate_max |
|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 1.0000 | 0.9784 | 1.0000 |
| A_decorr | 40 | 5 | 1.0000 | 0.9772 | 1.0000 |
| A_decorr | 30 | 5 | 1.0000 | 0.9841 | 1.0000 |
| A_decorr | 25 | 5 | 1.0000 | 0.9954 | 1.0000 |
| A_decorr | 20 | 5 | 0.6000 | 0.4005 | 0.9488 |
| A_decorr | 15 | 5 | 0.8000 | 0.6780 | 0.9295 |
| C_no_dst_port | 57 | 5 | 1.0000 | 0.9863 | 0.9977 |
| C_no_dst_port | 40 | 5 | 1.0000 | 0.9841 | 0.9966 |
| C_no_dst_port | 30 | 5 | 1.0000 | 0.9807 | 0.9966 |
| C_no_dst_port | 25 | 5 | 1.0000 | 0.9920 | 0.9954 |
| C_no_dst_port | 20 | 5 | 0.6000 | 0.4005 | 0.9488 |
| C_no_dst_port | 15 | 5 | 0.8000 | 0.6780 | 0.9295 |
| D_original83 | 83 | 5 | 1.0000 | 0.9977 | 1.0000 |
| D_original83 | 40 | 5 | 1.0000 | 0.9761 | 1.0000 |
| D_original83 | 30 | 5 | 1.0000 | 0.8942 | 0.9966 |
| D_original83 | 25 | 5 | 1.0000 | 0.9124 | 0.9966 |
| D_original83 | 20 | 5 | 0.4000 | 0.2150 | 0.9397 |
| D_original83 | 15 | 5 | 0.4000 | 0.1900 | 0.9647 |

## Does the ranked selection beat random and worst-N?

Paired by seed, ranked minus baseline; verdict = whether the 95% interval of the difference excludes 0 (with 5 seeds treat as indicative).

| baseline | tier | metric | set | n_pairs | ranked_mean | baseline_mean | mean_diff_ranked_minus_baseline | ci95_low | ci95_high | cohens_dz | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| random | 40 | f1 | closed-set | 5 | 0.9196 | 0.92 | -0.00036 | -0.02019 | 0.01947 | -0.02254 | not distinguishable |
| random | 40 | false_positive_rate | closed-set | 5 | 0.00518 | 0.00534 | -0.00016 | -0.002335 | 0.002015 | -0.09135 | not distinguishable |
| random | 40 | unknown_detection_rate | open-set | 5 | 0.9954 | 0.9957 | -0.00026 | -0.00261 | 0.00209 | -0.1374 | not distinguishable |
| random | 40 | unknown_auroc | open-set | 5 | 0.9885 | 0.9903 | -0.00174 | -0.00495 | 0.00147 | -0.6731 | not distinguishable |
| random | 30 | f1 | closed-set | 5 | 0.9274 | 0.9248 | 0.00262 | -0.02395 | 0.02919 | 0.1224 | not distinguishable |
| random | 30 | false_positive_rate | closed-set | 5 | 0.0045 | 0.00554 | -0.00104 | -0.003429 | 0.001349 | -0.5405 | not distinguishable |
| random | 30 | unknown_detection_rate | open-set | 5 | 0.9966 | 0.9966 | 2e-05 | -0.009992 | 0.01003 | 0.00248 | not distinguishable |
| random | 30 | unknown_auroc | open-set | 5 | 0.9947 | 0.9914 | 0.00324 | 0.0007326 | 0.005747 | 1.604 | ranked better |
| random | 25 | f1 | closed-set | 5 | 0.9179 | 0.9325 | -0.01462 | -0.03095 | 0.001707 | -1.112 | not distinguishable |
| random | 25 | false_positive_rate | closed-set | 5 | 0.00786 | 0.00644 | 0.00142 | -0.0001343 | 0.002974 | 1.134 | not distinguishable |
| random | 25 | unknown_detection_rate | open-set | 5 | 0.9991 | 0.4376 | 0.5615 | 0.1456 | 0.9775 | 1.676 | ranked better |
| random | 25 | unknown_auroc | open-set | 5 | 0.9939 | 0.8743 | 0.1196 | -0.004034 | 0.2433 | 1.201 | not distinguishable |
| random | 20 | f1 | closed-set | 5 | 0.9097 | 0.9217 | -0.01202 | -0.0385 | 0.01446 | -0.5636 | not distinguishable |
| random | 20 | false_positive_rate | closed-set | 5 | 0.00752 | 0.00662 | 0.0009 | -0.001018 | 0.002818 | 0.5828 | not distinguishable |
| random | 20 | unknown_detection_rate | open-set | 5 | 0.7693 | 0.8391 | -0.06986 | -0.2634 | 0.1237 | -0.4482 | not distinguishable |
| random | 20 | unknown_auroc | open-set | 5 | 0.9348 | 0.9528 | -0.018 | -0.05205 | 0.01605 | -0.6564 | not distinguishable |
| random | 15 | f1 | closed-set | 5 | 0.9102 | 0.9163 | -0.0061 | -0.0366 | 0.0244 | -0.2484 | not distinguishable |
| random | 15 | false_positive_rate | closed-set | 5 | 0.0076 | 0.0075 | 0.0001 | -0.002248 | 0.002448 | 0.05289 | not distinguishable |
| random | 15 | unknown_detection_rate | open-set | 5 | 0.8683 | 0.871 | -0.00274 | -0.2607 | 0.2553 | -0.01319 | not distinguishable |
| random | 15 | unknown_auroc | open-set | 5 | 0.9474 | 0.9673 | -0.01988 | -0.06327 | 0.02351 | -0.5689 | not distinguishable |
| worst | 40 | f1 | closed-set | 5 | 0.9196 | 0.9304 | -0.01078 | -0.02636 | 0.004803 | -0.8589 | not distinguishable |
| worst | 40 | false_positive_rate | closed-set | 5 | 0.00518 | 0.00348 | 0.0017 | -0.0003721 | 0.003772 | 1.019 | not distinguishable |
| worst | 40 | unknown_detection_rate | open-set | 5 | 0.9954 | 0.9943 | 0.00112 | -0.00199 | 0.00423 | 0.4472 | not distinguishable |
| worst | 40 | unknown_auroc | open-set | 5 | 0.9885 | 0.9843 | 0.0042 | 0.0003041 | 0.008096 | 1.339 | ranked better |
| worst | 30 | f1 | closed-set | 5 | 0.9274 | 0.8421 | 0.08532 | 0.06557 | 0.1051 | 5.364 | ranked better |
| worst | 30 | false_positive_rate | closed-set | 5 | 0.0045 | 0.02362 | -0.01912 | -0.0215 | -0.01674 | -9.991 | ranked better |
| worst | 30 | unknown_detection_rate | open-set | 5 | 0.9966 | 0.07736 | 0.9192 | 0.8897 | 0.9488 | 38.68 | ranked better |
| worst | 30 | unknown_auroc | open-set | 5 | 0.9947 | 0.8466 | 0.1481 | 0.1412 | 0.1549 | 26.89 | ranked better |
| worst | 25 | f1 | closed-set | 5 | 0.9179 | 0.7811 | 0.1368 | 0.1248 | 0.1487 | 14.17 | ranked better |
| worst | 25 | false_positive_rate | closed-set | 5 | 0.00786 | 0.03226 | -0.0244 | -0.02584 | -0.02296 | -21.08 | ranked better |
| worst | 25 | unknown_detection_rate | open-set | 5 | 0.9991 | 0.1199 | 0.8792 | 0.8685 | 0.8898 | 102.8 | ranked better |
| worst | 25 | unknown_auroc | open-set | 5 | 0.9939 | 0.8848 | 0.1091 | 0.1052 | 0.113 | 34.35 | ranked better |
| worst | 20 | f1 | closed-set | 5 | 0.9097 | 0.5151 | 0.3946 | 0.3728 | 0.4165 | 22.43 | ranked better |
| worst | 20 | false_positive_rate | closed-set | 5 | 0.00752 | 0.1972 | -0.1897 | -0.1914 | -0.188 | -140.4 | ranked better |
| worst | 20 | unknown_detection_rate | open-set | 5 | 0.7693 | 0.1975 | 0.5718 | 0.3354 | 0.8082 | 3.003 | ranked better |
| worst | 20 | unknown_auroc | open-set | 5 | 0.9348 | 0.8321 | 0.1027 | 0.07221 | 0.1332 | 4.184 | ranked better |
| worst | 15 | f1 | closed-set | 5 | 0.9102 | 0.3328 | 0.5774 | 0.5598 | 0.595 | 40.79 | ranked better |
| worst | 15 | false_positive_rate | closed-set | 5 | 0.0076 | 0.297 | -0.2894 | -0.2907 | -0.2881 | -271.4 | ranked better |
| worst | 15 | unknown_detection_rate | open-set | 5 | 0.8683 | 0 | 0.8683 | 0.7341 | 1.002 | 8.034 | ranked better |
| worst | 15 | unknown_auroc | open-set | 5 | 0.9474 | 0.7837 | 0.1637 | 0.1441 | 0.1833 | 10.36 | ranked better |

## Error tracking: Normal → Portscan (share of Normal test flows called Portscan)

| arm | tier | n_seeds | rate |
|---|---|---|---|
| A_decorr | 58 | 5 | 0.0056 ± 0.0020 (med 0.0053; 0.0032–0.0082) |
| A_decorr | 40 | 5 | 0.0052 ± 0.0021 (med 0.0054; 0.0029–0.0074) |
| A_decorr | 30 | 5 | 0.0045 ± 0.0022 (med 0.0034; 0.0032–0.0084) |
| A_decorr | 25 | 5 | 0.0078 ± 0.0006 (med 0.0078; 0.0070–0.0085) |
| A_decorr | 20 | 5 | 0.0075 ± 0.0007 (med 0.0071; 0.0069–0.0084) |
| A_decorr | 15 | 5 | 0.0075 ± 0.0007 (med 0.0071; 0.0069–0.0085) |
| C_no_dst_port | 57 | 5 | 0.0043 ± 0.0027 (med 0.0032; 0.0018–0.0074) |
| C_no_dst_port | 40 | 5 | 0.0043 ± 0.0027 (med 0.0032; 0.0018–0.0074) |
| C_no_dst_port | 30 | 5 | 0.0044 ± 0.0023 (med 0.0034; 0.0032–0.0084) |
| C_no_dst_port | 25 | 5 | 0.0075 ± 0.0006 (med 0.0074; 0.0069–0.0084) |
| C_no_dst_port | 20 | 5 | 0.0075 ± 0.0007 (med 0.0071; 0.0069–0.0084) |
| C_no_dst_port | 15 | 5 | 0.0075 ± 0.0007 (med 0.0071; 0.0069–0.0085) |
| D_original83 | 83 | 5 | 0.0051 ± 0.0026 (med 0.0053; 0.0020–0.0081) |
| D_original83 | 40 | 5 | 0.0048 ± 0.0022 (med 0.0037; 0.0032–0.0085) |
| D_original83 | 30 | 5 | 0.0075 ± 0.0006 (med 0.0074; 0.0068–0.0084) |
| D_original83 | 25 | 5 | 0.0076 ± 0.0006 (med 0.0076; 0.0069–0.0084) |
| D_original83 | 20 | 5 | 0.0076 ± 0.0006 (med 0.0075; 0.0069–0.0084) |
| D_original83 | 15 | 5 | 0.0077 ± 0.0006 (med 0.0075; 0.0070–0.0084) |

## Error tracking: Slowhttptest and Slowloris (arm A, ranked; share of the class's test flows, confusions of at least 0.5%)

| true | tier | predicted_as | rate |
|---|---|---|---|
| DoS Slowhttptest | 58 | DoS Hulk | 0.0397 ± 0.0013 (med 0.0407; 0.0383–0.0407) |
| DoS Slowhttptest | 58 | DoS Slowhttptest | 0.6522 ± 0.1494 (med 0.6172; 0.5000–0.8158) |
| DoS Slowhttptest | 58 | DoS Slowloris | 0.1531 ± 0.0883 (med 0.1124; 0.1100–0.3110) |
| DoS Slowhttptest | 58 | Normal | 0.1550 ± 0.1613 (med 0.0478; 0.0311–0.3421) |
| DoS Slowhttptest | 40 | DoS Hulk | 0.0407 ± 0.0000 (med 0.0407; 0.0407–0.0407) |
| DoS Slowhttptest | 40 | DoS Slowhttptest | 0.6316 ± 0.1481 (med 0.6148; 0.4880–0.7895) |
| DoS Slowhttptest | 40 | DoS Slowloris | 0.1560 ± 0.0881 (med 0.1196; 0.1124–0.3134) |
| DoS Slowhttptest | 40 | Normal | 0.1718 ± 0.1670 (med 0.0694; 0.0311–0.3565) |
| DoS Slowhttptest | 30 | DoS Hulk | 0.0388 ± 0.0011 (med 0.0383; 0.0383–0.0407) |
| DoS Slowhttptest | 30 | DoS Slowhttptest | 0.7416 ± 0.1120 (med 0.7919; 0.5981–0.8373) |
| DoS Slowhttptest | 30 | DoS Slowloris | 0.1584 ± 0.0867 (med 0.1196; 0.1196–0.3134) |
| DoS Slowhttptest | 30 | Normal | 0.0612 ± 0.1041 (med 0.0072; 0.0024–0.2440) |
| DoS Slowhttptest | 25 | DoS Hulk | 0.0311 ± 0.0160 (med 0.0383; 0.0024–0.0383) |
| DoS Slowhttptest | 25 | DoS Slowhttptest | 0.5349 ± 0.0484 (med 0.5215; 0.4904–0.5861) |
| DoS Slowhttptest | 25 | DoS Slowloris | 0.1584 ± 0.0867 (med 0.1196; 0.1196–0.3134) |
| DoS Slowhttptest | 25 | Normal | 0.2751 ± 0.1275 (med 0.3517; 0.0598–0.3565) |
| DoS Slowhttptest | 20 | DoS Hulk | 0.0306 ± 0.0171 (med 0.0383; 0.0000–0.0383) |
| DoS Slowhttptest | 20 | DoS Slowhttptest | 0.4402 ± 0.0968 (med 0.4761; 0.2703–0.5144) |
| DoS Slowhttptest | 20 | DoS Slowloris | 0.1584 ± 0.0867 (med 0.1196; 0.1196–0.3134) |
| DoS Slowhttptest | 20 | Normal | 0.3708 ± 0.0066 (med 0.3660; 0.3660–0.3780) |
| DoS Slowhttptest | 15 | DoS GoldenEye | 0.0081 ± 0.0077 (med 0.0120; 0.0000–0.0167) |
| DoS Slowhttptest | 15 | DoS Hulk | 0.0268 ± 0.0171 (med 0.0383; 0.0000–0.0383) |
| DoS Slowhttptest | 15 | DoS Slowhttptest | 0.4402 ± 0.0989 (med 0.4737; 0.2656–0.5024) |
| DoS Slowhttptest | 15 | DoS Slowloris | 0.1392 ± 0.0995 (med 0.1148; 0.0718–0.3134) |
| DoS Slowhttptest | 15 | Normal | 0.3856 ± 0.0237 (med 0.3708; 0.3660–0.4139) |
| DoS Slowloris | 58 | DoS Slowhttptest | 0.2809 ± 0.0316 (med 0.2956; 0.2244–0.2956) |
| DoS Slowloris | 58 | DoS Slowloris | 0.6941 ± 0.0010 (med 0.6947; 0.6926–0.6947) |
| DoS Slowloris | 58 | Normal | 0.0227 ± 0.0327 (med 0.0108; 0.0032–0.0809) |
| DoS Slowloris | 40 | DoS Slowhttptest | 0.2805 ± 0.0314 (med 0.2934; 0.2244–0.2967) |
| DoS Slowloris | 40 | DoS Slowloris | 0.6941 ± 0.0010 (med 0.6947; 0.6926–0.6947) |
| DoS Slowloris | 40 | Normal | 0.0237 ± 0.0322 (med 0.0108; 0.0043–0.0809) |
| DoS Slowloris | 30 | DoS Slowhttptest | 0.2796 ± 0.0309 (med 0.2934; 0.2244–0.2956) |
| DoS Slowloris | 30 | DoS Slowloris | 0.6945 ± 0.0005 (med 0.6947; 0.6936–0.6947) |
| DoS Slowloris | 30 | Normal | 0.0183 ± 0.0221 (med 0.0108; 0.0022–0.0572) |
| DoS Slowloris | 25 | DoS Slowhttptest | 0.1985 ± 0.1142 (med 0.2330; 0.0000–0.2934) |
| DoS Slowloris | 25 | DoS Slowloris | 0.7059 ± 0.0028 (med 0.7044; 0.7044–0.7109) |
| DoS Slowloris | 25 | Normal | 0.0956 ± 0.1148 (med 0.0561; 0.0022–0.2956) |
| DoS Slowloris | 20 | DoS Slowhttptest | 0.1713 ± 0.0971 (med 0.2233; 0.0000–0.2233) |
| DoS Slowloris | 20 | DoS Slowloris | 0.6947 ± 0.0000 (med 0.6947; 0.6947–0.6947) |
| DoS Slowloris | 20 | Normal | 0.1340 ± 0.0971 (med 0.0820; 0.0820–0.3053) |
| DoS Slowloris | 15 | DoS Slowhttptest | 0.2117 ± 0.0896 (med 0.2535; 0.0539–0.2632) |
| DoS Slowloris | 15 | DoS Slowloris | 0.7381 ± 0.0043 (med 0.7389; 0.7335–0.7422) |
| DoS Slowloris | 15 | Normal | 0.0503 ± 0.0886 (med 0.0043; 0.0032–0.2071) |

## Per-class precision / recall / F1 (arm A, ranked; all classes and arms are in report/per_class_metrics.csv)

| class | tier | precision | recall | F1 |
|---|---|---|---|---|
| DoS Slowhttptest | 58 | 0.4996 ± 0.0611 (med 0.5420; 0.4274–0.5474) | 0.6521 ± 0.1494 (med 0.6172; 0.5000–0.8158) | 0.5638 ± 0.0914 (med 0.5772; 0.4609–0.6551) |
| DoS Slowhttptest | 40 | 0.4916 ± 0.0652 (med 0.5363; 0.4189–0.5422) | 0.6316 ± 0.1481 (med 0.6148; 0.4880–0.7895) | 0.5510 ± 0.0942 (med 0.5762; 0.4508–0.6408) |
| DoS Slowhttptest | 30 | 0.5355 ± 0.0363 (med 0.5544; 0.4717–0.5566) | 0.7416 ± 0.1120 (med 0.7919; 0.5981–0.8373) | 0.6203 ± 0.0595 (med 0.6421; 0.5274–0.6679) |
| DoS Slowhttptest | 25 | 0.5846 ± 0.2147 (med 0.5224; 0.4386–0.9624) | 0.5349 ± 0.0484 (med 0.5215; 0.4904–0.5861) | 0.5430 ± 0.0713 (med 0.5524; 0.4765–0.6498) |
| DoS Slowhttptest | 20 | 0.5634 ± 0.2318 (med 0.4830; 0.3844–0.9700) | 0.4402 ± 0.0969 (med 0.4761; 0.2703–0.5144) | 0.4819 ± 0.1107 (med 0.4795; 0.3174–0.6278) |
| DoS Slowhttptest | 15 | 0.4893 ± 0.1626 (med 0.4481; 0.3374–0.7674) | 0.4402 ± 0.0988 (med 0.4737; 0.2656–0.5024) | 0.4564 ± 0.1033 (med 0.4705; 0.2972–0.5858) |
| DoS Slowloris | 58 | 0.9012 ± 0.0412 (med 0.9198; 0.8278–0.9225) | 0.6941 ± 0.0009 (med 0.6947; 0.6926–0.6947) | 0.7839 ± 0.0159 (med 0.7902; 0.7554–0.7921) |
| DoS Slowloris | 40 | 0.9000 ± 0.0411 (med 0.9173; 0.8267–0.9213) | 0.6941 ± 0.0009 (med 0.6947; 0.6926–0.6947) | 0.7834 ± 0.0159 (med 0.7899; 0.7550–0.7921) |
| DoS Slowloris | 30 | 0.9003 ± 0.0412 (med 0.9173; 0.8267–0.9213) | 0.6945 ± 0.0005 (med 0.6947; 0.6936–0.6947) | 0.7838 ± 0.0161 (med 0.7899; 0.7550–0.7921) |
| DoS Slowloris | 25 | 0.9086 ± 0.0429 (med 0.9276; 0.8318–0.9282) | 0.7059 ± 0.0028 (med 0.7044; 0.7044–0.7109) | 0.7942 ± 0.0176 (med 0.8007; 0.7629–0.8051) |
| DoS Slowloris | 20 | 0.8944 ± 0.0451 (med 0.9148; 0.8142–0.9200) | 0.6947 ± 0.0000 (med 0.6947; 0.6947–0.6947) | 0.7816 ± 0.0179 (med 0.7897; 0.7497–0.7916) |
| DoS Slowloris | 15 | 0.9186 ± 0.0505 (med 0.9315; 0.8309–0.9569) | 0.7381 ± 0.0044 (med 0.7389; 0.7335–0.7422) | 0.8180 ± 0.0202 (med 0.8208; 0.7840–0.8360) |
| Normal | 58 | 0.9994 ± 0.0002 (med 0.9994; 0.9992–0.9996) | 0.9944 ± 0.0020 (med 0.9947; 0.9918–0.9968) | 0.9969 ± 0.0010 (med 0.9971; 0.9955–0.9980) |
| Normal | 40 | 0.9993 ± 0.0002 (med 0.9994; 0.9991–0.9995) | 0.9948 ± 0.0021 (med 0.9946; 0.9926–0.9971) | 0.9971 ± 0.0011 (med 0.9971; 0.9959–0.9983) |
| Normal | 30 | 0.9996 ± 0.0001 (med 0.9997; 0.9994–0.9997) | 0.9955 ± 0.0023 (med 0.9966; 0.9915–0.9968) | 0.9976 ± 0.0012 (med 0.9981; 0.9955–0.9983) |
| Normal | 25 | 0.9991 ± 0.0004 (med 0.9992; 0.9985–0.9995) | 0.9921 ± 0.0006 (med 0.9922; 0.9914–0.9929) | 0.9956 ± 0.0004 (med 0.9956; 0.9950–0.9961) |
| Normal | 20 | 0.9988 ± 0.0003 (med 0.9989; 0.9983–0.9989) | 0.9925 ± 0.0007 (med 0.9928; 0.9915–0.9931) | 0.9956 ± 0.0005 (med 0.9958; 0.9949–0.9960) |
| Normal | 15 | 0.9990 ± 0.0002 (med 0.9991; 0.9986–0.9991) | 0.9924 ± 0.0007 (med 0.9928; 0.9914–0.9930) | 0.9957 ± 0.0004 (med 0.9959; 0.9950–0.9960) |
| Portscan | 58 | 0.9408 ± 0.0197 (med 0.9432; 0.9155–0.9653) | 0.9976 ± 0.0002 (med 0.9977; 0.9973–0.9977) | 0.9683 ± 0.0104 (med 0.9695; 0.9548–0.9812) |
| Portscan | 40 | 0.9453 ± 0.0210 (med 0.9430; 0.9230–0.9684) | 0.9971 ± 0.0003 (med 0.9970; 0.9969–0.9976) | 0.9704 ± 0.0110 (med 0.9692; 0.9586–0.9824) |
| Portscan | 30 | 0.9523 ± 0.0221 (med 0.9628; 0.9131–0.9653) | 0.9988 ± 0.0002 (med 0.9989; 0.9984–0.9990) | 0.9749 ± 0.0117 (med 0.9803; 0.9541–0.9818) |
| Portscan | 25 | 0.9192 ± 0.0053 (med 0.9193; 0.9126–0.9264) | 0.9985 ± 0.0007 (med 0.9989; 0.9977–0.9990) | 0.9572 ± 0.0027 (med 0.9570; 0.9538–0.9607) |
| Portscan | 20 | 0.9224 ± 0.0065 (med 0.9257; 0.9131–0.9278) | 0.9973 ± 0.0003 (med 0.9971; 0.9971–0.9977) | 0.9584 ± 0.0034 (med 0.9601; 0.9535–0.9612) |
| Portscan | 15 | 0.9222 ± 0.0066 (med 0.9258; 0.9128–0.9275) | 0.9976 ± 0.0005 (med 0.9977; 0.9971–0.9983) | 0.9584 ± 0.0034 (med 0.9602; 0.9536–0.9612) |

## Paired comparisons (first minus second; effect sizes first; Holm-corrected p within each family)

| family | metric | set | tier | n_pairs | mean_diff | ci95_low | ci95_high | cohens_dz | share_first_larger | wilcoxon_p_holm | min_attainable_p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A_decorr: tier vs whole pool | f1 | closed-set | 40 | 5 | -0.0012 | -0.002766 | 0.0003657 | -0.9517 | 0.2 | 0.5 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 30 | 5 | 0.00658 | -0.003852 | 0.01701 | 0.7832 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 25 | 5 | -0.00294 | -0.02168 | 0.0158 | -0.1948 | 0.2 | 0.625 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 20 | 5 | -0.01112 | -0.03425 | 0.01201 | -0.597 | 0.2 | 0.625 | 0.0625 |
| A_decorr: tier vs whole pool | f1 | closed-set | 15 | 5 | -0.01062 | -0.03298 | 0.01174 | -0.5898 | 0.2 | 0.5625 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 40 | 5 | -0.00042 | -0.001304 | 0.0004641 | -0.5899 | 0.4 | 0.625 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 30 | 5 | -0.0011 | -0.00275 | 0.0005496 | -0.828 | 0.2 | 0.5 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 25 | 5 | 0.00226 | 0.0002054 | 0.004315 | 1.366 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 20 | 5 | 0.00192 | 0.0001435 | 0.003696 | 1.342 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | false_positive_rate | closed-set | 15 | 5 | 0.002 | 0.0002885 | 0.003712 | 1.451 | 1 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 40 | 5 | -0.00024 | -0.0009063 | 0.0004263 | -0.4472 | 0 | 1 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 30 | 5 | 0.00092 | -0.00245 | 0.00429 | 0.339 | 0.2 | 1 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 25 | 5 | 0.0034 | -0.00604 | 0.01284 | 0.4472 | 0.2 | 1 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 20 | 5 | -0.2264 | -0.5288 | 0.07604 | -0.9295 | 0 | 0.3125 | 0.0625 |
| A_decorr: tier vs whole pool | unknown_detection_rate | open-set | 15 | 5 | -0.1274 | -0.2655 | 0.01069 | -1.146 | 0 | 0.3125 | 0.0625 |
| C_no_dst_port: tier vs whole pool | f1 | closed-set | 40 | 5 | -0.00216 | -0.005522 | 0.001202 | -0.7977 | 0.2 | 0.5 | 0.0625 |
| C_no_dst_port: tier vs whole pool | f1 | closed-set | 30 | 5 | -0.00958 | -0.01987 | 0.0007132 | -1.156 | 0 | 0.3125 | 0.0625 |
| C_no_dst_port: tier vs whole pool | f1 | closed-set | 25 | 5 | 0.00514 | -0.003326 | 0.01361 | 0.7539 | 0.8 | 0.5625 | 0.0625 |
| C_no_dst_port: tier vs whole pool | f1 | closed-set | 20 | 5 | -0.0098 | -0.02898 | 0.00938 | -0.6344 | 0.2 | 0.625 | 0.0625 |
| C_no_dst_port: tier vs whole pool | f1 | closed-set | 15 | 5 | -0.0093 | -0.02793 | 0.009326 | -0.62 | 0.2 | 0.625 | 0.0625 |
| C_no_dst_port: tier vs whole pool | false_positive_rate | closed-set | 40 | 5 | 4e-05 | -7.106e-05 | 0.0001511 | 0.4472 | 0.6 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | false_positive_rate | closed-set | 30 | 5 | 0.00014 | -0.002418 | 0.002698 | 0.06797 | 0.8 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | false_positive_rate | closed-set | 25 | 5 | 0.00322 | 0.0005491 | 0.005891 | 1.497 | 1 | 0.3125 | 0.0625 |
| C_no_dst_port: tier vs whole pool | false_positive_rate | closed-set | 20 | 5 | 0.00324 | 0.000762 | 0.005718 | 1.623 | 1 | 0.3125 | 0.0625 |
| C_no_dst_port: tier vs whole pool | false_positive_rate | closed-set | 15 | 5 | 0.00332 | 0.0008516 | 0.005788 | 1.67 | 1 | 0.3125 | 0.0625 |
| C_no_dst_port: tier vs whole pool | unknown_detection_rate | open-set | 40 | 5 | -0.00294 | -0.01025 | 0.004368 | -0.4995 | 0.2 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | unknown_detection_rate | open-set | 30 | 5 | -0.00158 | -0.01019 | 0.007032 | -0.2278 | 0.2 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | unknown_detection_rate | open-set | 25 | 5 | 0.00024 | -0.004826 | 0.005306 | 0.05882 | 0.4 | 1 | 0.0625 |
| C_no_dst_port: tier vs whole pool | unknown_detection_rate | open-set | 20 | 5 | -0.2241 | -0.5214 | 0.07321 | -0.9359 | 0 | 0.3125 | 0.0625 |
| C_no_dst_port: tier vs whole pool | unknown_detection_rate | open-set | 15 | 5 | -0.1251 | -0.2621 | 0.01186 | -1.134 | 0 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | f1 | closed-set | 40 | 5 | 0.00026 | -0.004172 | 0.004692 | 0.07283 | 0.4 | 1 | 0.0625 |
| D_original83: tier vs whole pool | f1 | closed-set | 30 | 5 | 0.00728 | -0.005871 | 0.02043 | 0.6874 | 0.6 | 1 | 0.0625 |
| D_original83: tier vs whole pool | f1 | closed-set | 25 | 5 | 0.0033 | -0.007709 | 0.01431 | 0.3722 | 0.6 | 1 | 0.0625 |
| D_original83: tier vs whole pool | f1 | closed-set | 20 | 5 | 0.00614 | -0.007433 | 0.01971 | 0.5617 | 0.6 | 1 | 0.0625 |
| D_original83: tier vs whole pool | f1 | closed-set | 15 | 5 | -0.00282 | -0.01828 | 0.01264 | -0.2264 | 0.2 | 1 | 0.0625 |
| D_original83: tier vs whole pool | false_positive_rate | closed-set | 40 | 5 | -0.00026 | -0.002136 | 0.001616 | -0.1721 | 0.6 | 1 | 0.0625 |
| D_original83: tier vs whole pool | false_positive_rate | closed-set | 30 | 5 | 0.0024 | -0.000508 | 0.005308 | 1.025 | 1 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | false_positive_rate | closed-set | 25 | 5 | 0.0025 | -0.0006289 | 0.005629 | 0.9921 | 1 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | false_positive_rate | closed-set | 20 | 5 | 0.0026 | -5.728e-05 | 0.005257 | 1.215 | 1 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | false_positive_rate | closed-set | 15 | 5 | 0.00266 | 9.113e-06 | 0.005311 | 1.246 | 1 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | unknown_detection_rate | open-set | 40 | 5 | -0.00478 | -0.01805 | 0.008491 | -0.4472 | 0 | 1 | 0.0625 |
| D_original83: tier vs whole pool | unknown_detection_rate | open-set | 30 | 5 | -0.02958 | -0.08279 | 0.02363 | -0.6903 | 0 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | unknown_detection_rate | open-set | 25 | 5 | -0.03208 | -0.07358 | 0.009416 | -0.9599 | 0 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | unknown_detection_rate | open-set | 20 | 5 | -0.4928 | -0.9436 | -0.04202 | -1.357 | 0 | 0.3125 | 0.0625 |
| D_original83: tier vs whole pool | unknown_detection_rate | open-set | 15 | 5 | -0.504 | -0.9855 | -0.02244 | -1.3 | 0 | 0.3125 | 0.0625 |
| A ranked vs random subset | f1 | closed-set | 15 | 5 | -0.0061 | -0.0366 | 0.0244 | -0.2484 | 0.4 | 1 | 0.0625 |
| A ranked vs random subset | f1 | closed-set | 20 | 5 | -0.01202 | -0.0385 | 0.01446 | -0.5636 | 0.4 | 1 | 0.0625 |
| A ranked vs random subset | f1 | closed-set | 25 | 5 | -0.01462 | -0.03095 | 0.001707 | -1.112 | 0.2 | 0.625 | 0.0625 |
| A ranked vs random subset | f1 | closed-set | 30 | 5 | 0.00262 | -0.02395 | 0.02919 | 0.1224 | 0.4 | 1 | 0.0625 |
| A ranked vs random subset | f1 | closed-set | 40 | 5 | -0.00036 | -0.02019 | 0.01947 | -0.02254 | 0.4 | 1 | 0.0625 |
| A ranked vs random subset | false_positive_rate | closed-set | 15 | 5 | 0.0001 | -0.002248 | 0.002448 | 0.05289 | 0.2 | 1 | 0.0625 |
| A ranked vs random subset | false_positive_rate | closed-set | 20 | 5 | 0.0009 | -0.001018 | 0.002818 | 0.5828 | 0.6 | 1 | 0.0625 |
| A ranked vs random subset | false_positive_rate | closed-set | 25 | 5 | 0.00142 | -0.0001343 | 0.002974 | 1.134 | 1 | 0.3125 | 0.0625 |
| A ranked vs random subset | false_positive_rate | closed-set | 30 | 5 | -0.00104 | -0.003429 | 0.001349 | -0.5405 | 0.2 | 1 | 0.0625 |
| A ranked vs random subset | false_positive_rate | closed-set | 40 | 5 | -0.00016 | -0.002335 | 0.002015 | -0.09135 | 0.4 | 1 | 0.0625 |
| A ranked vs random subset | unknown_detection_rate | open-set | 15 | 5 | -0.00274 | -0.2607 | 0.2553 | -0.01319 | 0.6 | 1 | 0.0625 |
| A ranked vs random subset | unknown_detection_rate | open-set | 20 | 5 | -0.06986 | -0.2634 | 0.1237 | -0.4482 | 0.4 | 1 | 0.0625 |
| A ranked vs random subset | unknown_detection_rate | open-set | 25 | 5 | 0.5615 | 0.1456 | 0.9775 | 1.676 | 1 | 0.3125 | 0.0625 |
| A ranked vs random subset | unknown_detection_rate | open-set | 30 | 5 | 2e-05 | -0.009992 | 0.01003 | 0.00248 | 0.4 | 1 | 0.0625 |
| A ranked vs random subset | unknown_detection_rate | open-set | 40 | 5 | -0.00026 | -0.00261 | 0.00209 | -0.1374 | 0.4 | 1 | 0.0625 |
| A ranked vs worst-N | f1 | closed-set | 15 | 5 | 0.5774 | 0.5598 | 0.595 | 40.79 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | f1 | closed-set | 20 | 5 | 0.3946 | 0.3728 | 0.4165 | 22.43 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | f1 | closed-set | 25 | 5 | 0.1368 | 0.1248 | 0.1487 | 14.17 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | f1 | closed-set | 30 | 5 | 0.08532 | 0.06557 | 0.1051 | 5.364 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | f1 | closed-set | 40 | 5 | -0.01078 | -0.02636 | 0.004803 | -0.8589 | 0 | 0.3125 | 0.0625 |
| A ranked vs worst-N | false_positive_rate | closed-set | 15 | 5 | -0.2894 | -0.2907 | -0.2881 | -271.4 | 0 | 0.3125 | 0.0625 |
| A ranked vs worst-N | false_positive_rate | closed-set | 20 | 5 | -0.1897 | -0.1914 | -0.188 | -140.4 | 0 | 0.3125 | 0.0625 |
| A ranked vs worst-N | false_positive_rate | closed-set | 25 | 5 | -0.0244 | -0.02584 | -0.02296 | -21.08 | 0 | 0.3125 | 0.0625 |
| A ranked vs worst-N | false_positive_rate | closed-set | 30 | 5 | -0.01912 | -0.0215 | -0.01674 | -9.991 | 0 | 0.3125 | 0.0625 |
| A ranked vs worst-N | false_positive_rate | closed-set | 40 | 5 | 0.0017 | -0.0003721 | 0.003772 | 1.019 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | unknown_detection_rate | open-set | 15 | 5 | 0.8683 | 0.7341 | 1.002 | 8.034 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | unknown_detection_rate | open-set | 20 | 5 | 0.5718 | 0.3354 | 0.8082 | 3.003 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | unknown_detection_rate | open-set | 25 | 5 | 0.8792 | 0.8685 | 0.8898 | 102.8 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | unknown_detection_rate | open-set | 30 | 5 | 0.9192 | 0.8897 | 0.9488 | 38.68 | 1 | 0.3125 | 0.0625 |
| A ranked vs worst-N | unknown_detection_rate | open-set | 40 | 5 | 0.00112 | -0.00199 | 0.00423 | 0.4472 | 0.2 | 1 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | f1 | closed-set | 15 | 5 | 0.00142 | -0.007981 | 0.01082 | 0.1876 | 0.4 | 1 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | f1 | closed-set | 20 | 5 | -0.00804 | -0.02098 | 0.004899 | -0.7716 | 0.2 | 0.9375 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | f1 | closed-set | 25 | 5 | 0.00298 | -0.007894 | 0.01385 | 0.3403 | 0.6 | 1 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | f1 | closed-set | 30 | 5 | 0.00852 | -0.007947 | 0.02499 | 0.6424 | 0.8 | 1 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | f1 | closed-set | 40 | 5 | 0.00776 | -0.006878 | 0.0224 | 0.6582 | 0.6 | 1 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | false_positive_rate | closed-set | 15 | 5 | -0.0002 | -0.0004483 | 4.833e-05 | -1 | 0 | 0.625 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | false_positive_rate | closed-set | 20 | 5 | -0.00022 | -0.000424 | -1.597e-05 | -1.339 | 0 | 0.625 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | false_positive_rate | closed-set | 25 | 5 | 0.00022 | -0.0002311 | 0.0006711 | 0.6055 | 0.8 | 0.625 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | false_positive_rate | closed-set | 30 | 5 | -0.00304 | -0.005257 | -0.000823 | -1.703 | 0.2 | 0.625 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | false_positive_rate | closed-set | 40 | 5 | 0.0003 | -0.001465 | 0.002065 | 0.2111 | 0.4 | 0.8125 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | unknown_detection_rate | open-set | 15 | 5 | 0.3727 | -0.05605 | 0.8014 | 1.079 | 0.8 | 0.375 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | unknown_detection_rate | open-set | 20 | 5 | 0.2626 | -0.1083 | 0.6334 | 0.8791 | 0.8 | 0.375 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | unknown_detection_rate | open-set | 25 | 5 | 0.03162 | -0.008743 | 0.07198 | 0.9727 | 1 | 0.3125 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | unknown_detection_rate | open-set | 30 | 5 | 0.02664 | -0.01953 | 0.07281 | 0.7165 | 1 | 0.3125 | 0.0625 |
| A (decorrelated) vs D (original) at equal tier | unknown_detection_rate | open-set | 40 | 5 | 0.00068 | -0.01885 | 0.02021 | 0.04324 | 0.2 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | f1 | closed-set | 15 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | f1 | closed-set | 20 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | f1 | closed-set | 25 | 5 | -0.00676 | -0.02718 | 0.01366 | -0.4111 | 0.2 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | f1 | closed-set | 30 | 5 | 0.01748 | 0.008742 | 0.02622 | 2.484 | 1 | 0.3125 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | f1 | closed-set | 40 | 5 | 0.00228 | -0.006262 | 0.01082 | 0.3314 | 0.6 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | false_positive_rate | closed-set | 15 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | false_positive_rate | closed-set | 20 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | false_positive_rate | closed-set | 25 | 5 | 0.00036 | 4.834e-05 | 0.0006717 | 1.434 | 1 | 0.3125 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | false_positive_rate | closed-set | 30 | 5 | 8e-05 | -0.0002292 | 0.0003892 | 0.3213 | 0.4 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | false_positive_rate | closed-set | 40 | 5 | 0.00086 | -0.001095 | 0.002815 | 0.5463 | 0.4 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | unknown_detection_rate | open-set | 15 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | unknown_detection_rate | open-set | 20 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | unknown_detection_rate | open-set | 25 | 5 | 0.00546 | 0.002706 | 0.008214 | 2.462 | 1 | 0.3125 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | unknown_detection_rate | open-set | 30 | 5 | 0.0048 | -0.008396 | 0.018 | 0.4517 | 0.8 | 1 | 0.0625 |
| A (with dst_port) vs C (without) at equal tier | unknown_detection_rate | open-set | 40 | 5 | 0.005 | -0.01033 | 0.02033 | 0.4049 | 0.8 | 1 | 0.0625 |

## Explanation stability

| arm | tier | n_seeds | spearman_vs_full_mean | spearman_cross_seed_mean | top10_jaccard_vs_full_mean | dst_port_share_of_importance_mean |
|---|---|---|---|---|---|---|
| A_decorr | 58 | 5 | 1.000 | 0.984 | 1.000 | 0.096 |
| A_decorr | 40 | 5 | 0.988 | 0.967 | 0.891 | 0.095 |
| A_decorr | 30 | 5 | 0.945 | 0.970 | 0.727 | 0.093 |
| A_decorr | 25 | 5 | 0.950 | 0.965 | 0.794 | 0.098 |
| A_decorr | 20 | 5 | 0.875 | 0.975 | 0.495 | nan |
| A_decorr | 15 | 5 | 0.853 | 0.970 | 0.473 | nan |
| C_no_dst_port | 57 | 5 | 1.000 | 0.986 | 1.000 | nan |
| C_no_dst_port | 40 | 5 | 0.994 | 0.965 | 0.964 | nan |
| C_no_dst_port | 30 | 5 | 0.940 | 0.970 | 0.758 | nan |
| C_no_dst_port | 25 | 5 | 0.926 | 0.977 | 0.788 | nan |
| C_no_dst_port | 20 | 5 | 0.879 | 0.975 | 0.641 | nan |
| C_no_dst_port | 15 | 5 | 0.831 | 0.970 | 0.516 | nan |
| D_original83 | 83 | 5 | 1.000 | 0.972 | 1.000 | 0.091 |
| D_original83 | 40 | 5 | 0.916 | 0.954 | 0.568 | 0.100 |
| D_original83 | 30 | 5 | 0.878 | 0.979 | 0.429 | nan |
| D_original83 | 25 | 5 | 0.841 | 0.980 | 0.473 | nan |
| D_original83 | 20 | 5 | 0.727 | 0.987 | 0.352 | nan |
| D_original83 | 15 | 5 | 0.798 | 0.966 | 0.283 | nan |

## Open-set threshold: validation-only selection

The threshold is the 5% quantile of the max-probability of the KNOWN VALIDATION flows. The study asserts, for every fit, that it equals that quantile recomputed independently from the validation probabilities (a fit that disagrees aborts the run). Below: the false-Unknown rate this threshold gives on validation (target 0.05) and on the known test flows (it rises under the train-to-test shift).

| arm | method | tier | n_fits | val_false_unknown_mean | val_false_unknown_min | val_false_unknown_max | test_false_unknown_mean | test_false_unknown_max |
|---|---|---|---|---|---|---|---|---|
| A_decorr | random | 40 | 5 | 0.0499 | 0.0498 | 0.0500 | 0.0778 | 0.0905 |
| A_decorr | random | 30 | 5 | 0.0500 | 0.0499 | 0.0500 | 0.0822 | 0.0945 |
| A_decorr | random | 25 | 5 | 0.0498 | 0.0491 | 0.0500 | 0.0858 | 0.1015 |
| A_decorr | random | 20 | 5 | 0.0499 | 0.0499 | 0.0500 | 0.0774 | 0.0887 |
| A_decorr | random | 15 | 5 | 0.0498 | 0.0492 | 0.0500 | 0.0761 | 0.0884 |
| A_decorr | ranked | 58 | 5 | 0.0499 | 0.0499 | 0.0499 | 0.0772 | 0.0925 |
| A_decorr | ranked | 40 | 5 | 0.0499 | 0.0498 | 0.0500 | 0.0792 | 0.0971 |
| A_decorr | ranked | 30 | 5 | 0.0499 | 0.0499 | 0.0500 | 0.0881 | 0.0988 |
| A_decorr | ranked | 25 | 5 | 0.0499 | 0.0497 | 0.0500 | 0.0872 | 0.0963 |
| A_decorr | ranked | 20 | 5 | 0.0499 | 0.0496 | 0.0500 | 0.0977 | 0.1074 |
| A_decorr | ranked | 15 | 5 | 0.0500 | 0.0498 | 0.0500 | 0.0948 | 0.1022 |
| C_no_dst_port | ranked | 57 | 5 | 0.0500 | 0.0499 | 0.0500 | 0.0906 | 0.1037 |
| C_no_dst_port | ranked | 40 | 5 | 0.0499 | 0.0498 | 0.0500 | 0.0918 | 0.1056 |
| C_no_dst_port | ranked | 30 | 5 | 0.0500 | 0.0499 | 0.0500 | 0.0999 | 0.1090 |
| C_no_dst_port | ranked | 25 | 5 | 0.0494 | 0.0473 | 0.0500 | 0.0976 | 0.1038 |
| C_no_dst_port | ranked | 20 | 5 | 0.0499 | 0.0496 | 0.0500 | 0.0977 | 0.1074 |
| C_no_dst_port | ranked | 15 | 5 | 0.0500 | 0.0498 | 0.0500 | 0.0948 | 0.1022 |
| D_original83 | ranked | 83 | 5 | 0.0499 | 0.0499 | 0.0500 | 0.0784 | 0.0944 |
| D_original83 | ranked | 40 | 5 | 0.0499 | 0.0499 | 0.0500 | 0.0857 | 0.1003 |
| D_original83 | ranked | 30 | 5 | 0.0499 | 0.0498 | 0.0500 | 0.0930 | 0.1056 |
| D_original83 | ranked | 25 | 5 | 0.0498 | 0.0491 | 0.0500 | 0.0947 | 0.1116 |
| D_original83 | ranked | 20 | 5 | 0.0500 | 0.0499 | 0.0500 | 0.0936 | 0.1075 |
| D_original83 | ranked | 15 | 5 | 0.0494 | 0.0472 | 0.0500 | 0.0830 | 0.0989 |

## Reproducibility of the original experiment (arm D, same seeds, vs the preserved baseline files)

| tier | metric | n_seeds | max_abs_difference | mean_original | mean_new |
|---|---|---|---|---|---|
| 15 | accuracy | 5 | 0.000000 | 0.992420 | 0.992420 |
| 15 | f1 | 5 | 0.000000 | 0.908760 | 0.908760 |
| 15 | detection_rate | 5 | 0.000000 | 0.995640 | 0.995640 |
| 15 | false_positive_rate | 5 | 0.000000 | 0.007800 | 0.007800 |
| 15 | ece | 5 | 0.000000 | 0.006820 | 0.006820 |
| 15 | unknown_detection_rate | 5 | 0.000000 | 0.495560 | 0.495560 |
| 15 | unknown_auroc | 5 | 0.000000 | 0.894440 | 0.894440 |
| 20 | accuracy | 5 | 0.000000 | 0.992460 | 0.992460 |
| 20 | f1 | 5 | 0.000000 | 0.917720 | 0.917720 |
| 20 | detection_rate | 5 | 0.000000 | 0.994600 | 0.994600 |
| 20 | false_positive_rate | 5 | 0.000000 | 0.007740 | 0.007740 |
| 20 | ece | 5 | 0.000000 | 0.006820 | 0.006820 |
| 20 | unknown_detection_rate | 5 | 0.000000 | 0.506720 | 0.506720 |
| 20 | unknown_auroc | 5 | 0.000000 | 0.893480 | 0.893480 |
| 30 | accuracy | 5 | 0.000000 | 0.992720 | 0.992720 |
| 30 | f1 | 5 | 0.000000 | 0.918860 | 0.918860 |
| 30 | detection_rate | 5 | 0.000000 | 0.996300 | 0.996300 |
| 30 | false_positive_rate | 5 | 0.000000 | 0.007540 | 0.007540 |
| 30 | ece | 5 | 0.000000 | 0.006380 | 0.006380 |
| 30 | unknown_detection_rate | 5 | 0.000000 | 0.969960 | 0.969960 |
| 30 | unknown_auroc | 5 | 0.000000 | 0.985840 | 0.985840 |
| 40 | accuracy | 5 | 0.000000 | 0.994820 | 0.994820 |
| 40 | f1 | 5 | 0.000000 | 0.911840 | 0.911840 |
| 40 | detection_rate | 5 | 0.000000 | 0.997120 | 0.997120 |
| 40 | false_positive_rate | 5 | 0.000000 | 0.004880 | 0.004880 |
| 40 | ece | 5 | 0.000000 | 0.004580 | 0.004580 |
| 40 | unknown_detection_rate | 5 | 0.000000 | 0.994760 | 0.994760 |
| 40 | unknown_auroc | 5 | 0.000000 | 0.991100 | 0.991100 |
| 83 | accuracy | 5 | 0.000000 | 0.994560 | 0.994560 |
| 83 | f1 | 5 | 0.000000 | 0.911580 | 0.911580 |
| 83 | detection_rate | 5 | 0.000000 | 0.997200 | 0.997200 |
| 83 | false_positive_rate | 5 | 0.000000 | 0.005140 | 0.005140 |
| 83 | ece | 5 | 0.000000 | 0.004640 | 0.004640 |
| 83 | unknown_detection_rate | 5 | 0.000000 | 0.999540 | 0.999540 |
| 83 | unknown_auroc | 5 | 0.000000 | 0.990420 | 0.990420 |

## Integrity checks

| arm | method | n_fits |
|---|---|---|
| ALL | test_hash distinct values (must be 1) | 1 |
| ALL | unknown_hash distinct values (must be 1) | 1 |
| ALL | fits whose validation false-Unknown rate is within 2-6% of the 5% target | 146 |
| ALL | all fits | 152 |
| A_decorr | port_only | 1 |
| A_decorr | probe_drop | 1 |
| A_decorr | random | 35 |
| A_decorr | ranked | 30 |
| A_decorr | worst | 25 |
| C_no_dst_port | ranked | 30 |
| D_original83 | ranked | 30 |
