# Explanation study Steps 1 and 3: narrative audit through the dashboard path (XGBoost, temporal split, 5 seeds, stratified sample per pool)

| check | 58f |
|---|---|
| quoted confidence = model probability | 1.000 +/- 0.000 |
| JSON confidence = model probability | 1.000 +/- 0.000 |
| (a) cited features are positive top-5 SHAP features | 1.000 +/- 0.000 |
| (b) cue exact vs training z-score (per cited feature) | 1.000 +/- 0.000 |
| (b) cue direction (per cited feature) | 1.000 +/- 0.000 |
| (c) categorical named by category (per cited feature) | n/a |
| (d) action matches the label | 1.000 +/- 0.000 |
| (e) no false statement about the label | 1.000 +/- 0.000 |
| (f) cue direction agrees with the SHAP-vs-value relation (determined cases) | 0.823 +/- 0.027 |

58f: of the cited numeric features 34.1% carry the cue "typical" (no direction claimed), 0.7% have no monotone SHAP-vs-value relation, and in 0.0% of the narratives no cited numeric feature carries a direction at all; 0.0% of narratives say the decision was diffuse.

## Per predicted class (mean over seeds; all deterministic checks a-e must be 1.000)

| pool | stratum | narratives | (a) | (b) exact | (d) | (e) | (f) consistent |
|---|---|---|---|---|---|---|---|
| 58f | DDoS | 125 | 1.000 | 1.000 | 1.000 | 1.000 | 0.748 |
| 58f | DoS GoldenEye | 125 | 1.000 | 1.000 | 1.000 | 1.000 | 0.478 |
| 58f | DoS Hulk | 125 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 58f | DoS Slowloris | 125 | 1.000 | 1.000 | 1.000 | 1.000 | 0.910 |
| 58f | FTP-Patator | 125 | 1.000 | 1.000 | 1.000 | 1.000 | 0.430 |
| 58f | Normal | 125 | 1.000 | 1.000 | 1.000 | 1.000 | 0.974 |
| 58f | Portscan | 125 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 58f | Unknown | 250 | 1.000 | 1.000 | 1.000 | 1.000 | 0.883 |
| 58f | SSH-Patator | 100 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

## Failures

| pool | f_direction |
|---|---|
| 58f | 664 |

Most frequent reasons:

- f_direction: bwd_iat_std: cue 'elevated' but SHAP for DoS GoldenEye falls as the value rises (rho -0.25 on training rows) (50)
- f_direction: bwd_iat_std: cue 'elevated' but SHAP for DoS GoldenEye falls as the value rises (rho -0.18 on training rows) (50)
- f_direction: bwd_iat_std: cue 'elevated' but SHAP for DoS GoldenEye falls as the value rises (rho -0.20 on training rows) (26)
- f_direction: fwd_packet_length_max: cue 'reduced' but SHAP for DDoS rises as the value rises (rho 0.23 on training rows) (26)
- f_direction: fwd_packet_length_max: cue 'reduced' but SHAP for DDoS rises as the value rises (rho 0.30 on training rows) (26)
- f_direction: fwd_packet_length_max: cue 'reduced' but SHAP for DDoS rises as the value rises (rho 0.27 on training rows) (26)
- f_direction: bwd_rst_flags: cue 'extremely high' but SHAP for FTP-Patator falls as the value rises (rho -0.11 on training rows) (25)
- f_direction: bwd_iat_std: cue 'extremely high' but SHAP for DoS Slowloris falls as the value rises (rho -0.60 on training rows) (25)
