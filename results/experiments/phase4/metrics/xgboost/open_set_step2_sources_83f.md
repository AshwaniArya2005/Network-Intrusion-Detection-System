# Open-set study Step 2 (continued): known classes behind the false-Unknown alarms

## 83f: where the false-Unknown alarms come from (Botnet+Heartbleed+Infiltration+Web Attack held out, threshold at 5%, mean over 5 seeds)

`flagged` = share of the class's known flows flagged Unknown; `of alarms` = the class's share of all false alarms. thr / cal = the two validation halves, test = temporal test.

**margin**

| known class | flows (test) | flagged: thr | cal | test | of alarms: thr | cal | test |
|---|---|---|---|---|---|---|---|
| DDoS | 22835 | 0.023 | 0.025 | 0.026 | 0.082 | 0.074 | 0.014 |
| DoS GoldenEye | 1817 | 0.561 | 0.622 | 0.371 | 0.116 | 0.307 | 0.017 |
| DoS Hulk | 38033 | 0.025 | 0.019 | 0.024 | 0.145 | 0.070 | 0.022 |
| DoS Slowhttptest | 418 | nan | 1.000 | 1.000 | nan | 0.150 | 0.011 |
| DoS Slowloris | 927 | 0.530 | nan | 0.861 | 0.085 | nan | 0.020 |
| FTP-Patator | 954 | 0.190 | 0.345 | 0.453 | 0.041 | 0.030 | 0.010 |
| Normal | 344301 | 0.091 | 0.099 | 0.102 | 0.491 | 0.365 | 0.866 |
| Portscan | 30584 | 0.037 | 0.030 | 0.033 | 0.193 | 0.151 | 0.027 |
| SSH-Patator | 711 | 0.151 | 0.190 | 0.848 | 0.041 | 0.110 | 0.014 |

**msp**

| known class | flows (test) | flagged: thr | cal | test | of alarms: thr | cal | test |
|---|---|---|---|---|---|---|---|
| DDoS | 22835 | 0.023 | 0.026 | 0.027 | 0.084 | 0.080 | 0.016 |
| DoS GoldenEye | 1817 | 0.536 | 0.615 | 0.370 | 0.111 | 0.307 | 0.017 |
| DoS Hulk | 38033 | 0.027 | 0.020 | 0.025 | 0.154 | 0.075 | 0.024 |
| DoS Slowhttptest | 418 | nan | 1.000 | 1.000 | nan | 0.155 | 0.011 |
| DoS Slowloris | 927 | 0.620 | nan | 0.897 | 0.099 | nan | 0.021 |
| FTP-Patator | 954 | 0.507 | 0.825 | 0.700 | 0.101 | 0.060 | 0.016 |
| Normal | 344301 | 0.085 | 0.091 | 0.096 | 0.461 | 0.348 | 0.856 |
| Portscan | 30584 | 0.033 | 0.027 | 0.028 | 0.170 | 0.143 | 0.024 |
| SSH-Patator | 711 | 0.151 | 0.190 | 0.848 | 0.041 | 0.114 | 0.015 |

