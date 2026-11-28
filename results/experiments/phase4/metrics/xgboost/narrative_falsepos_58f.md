# Narrative study Step 2: explanations of false-positive flows (official test, 5 seeds, 300 flows per group and model, mean +/- std)

FP-attack = true Normal predicted as an attack; FP-<class> = true Normal predicted as <class> (the class most often wrongly predicted for Normal flows, the false-positive "sink"); TN = true Normal predicted Normal; TP-<class> = true <class> predicted <class>.

## 58f

### (a) Deletion faithfulness: probability drop at k = 5, top SHAP minus random removal (median baseline; random-row baseline in brackets)

| group | flows in test | top SHAP drop | random drop | difference (std over seeds) | seeds with interval above 0 and difference >= 0.05 | top: class flips |
|---|---|---|---|---|---|---|
| TN | 342364 | 0.065 +/- 0.018 | 0.001 +/- 0.002 | 0.064 +/- 0.016 (0.175 +/- 0.032) | 4 of 5 | 0.032 +/- 0.016 |
| FP-attack | 1937 | 0.857 +/- 0.123 | 0.043 +/- 0.017 | 0.815 +/- 0.120 (0.609 +/- 0.081) | 5 of 5 | 1.000 +/- 0.000 |
| FP-Portscan | 1930 | 0.861 +/- 0.128 | 0.041 +/- 0.019 | 0.820 +/- 0.124 (0.612 +/- 0.085) | 5 of 5 | 1.000 +/- 0.000 |
| TP-Portscan | 30509 | 0.949 +/- 0.022 | 0.003 +/- 0.002 | 0.946 +/- 0.024 (0.698 +/- 0.028) | 5 of 5 | 0.999 +/- 0.001 |

### (c) Confidence on these flows

| group | raw confidence | calibrated confidence | raw >= 0.90 | calibrated >= 0.90 | flagged Unknown | features cited (class-relative) | class-atypicality of cited features |
|---|---|---|---|---|---|---|---|
| TN | 0.999 +/- 0.001 | 0.999 +/- 0.001 | 0.998 +/- 0.003 | 0.997 +/- 0.003 | 0.079 +/- 0.019 | 2.90 +/- 0.29 | 0.233 +/- 0.026 |
| FP-attack | 0.869 +/- 0.122 | 0.853 +/- 0.119 | 0.628 +/- 0.294 | 0.603 +/- 0.306 | 0.973 +/- 0.061 | 2.79 +/- 0.23 | 0.008 |
| FP-Portscan | 0.873 +/- 0.126 | 0.856 +/- 0.124 | 0.637 +/- 0.310 | 0.612 +/- 0.324 | 0.971 +/- 0.064 | 2.81 +/- 0.22 | 0.000 |
| TP-Portscan | 1.000 +/- 0.000 | 1.000 +/- 0.001 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.029 +/- 0.014 | 2.42 +/- 0.04 | 0.081 +/- 0.010 |

### (c) Does anything separate a false positive from a correct flow? (AUROC; 0.5 = nothing; positive = the false-positive group)

| false positives | compared with | score | AUROC |
|---|---|---|---|
| FP-Portscan | TP-Portscan | 1 - raw confidence | 0.994 +/- 0.006 |
| FP-Portscan | TP-Portscan | 1 - calibrated confidence | 0.994 +/- 0.006 |
| FP-Portscan | TP-Portscan | class-atypicality of the cited features | 0.395 |
| FP-attack | TN | 1 - raw confidence | 0.983 +/- 0.021 |
| FP-attack | TN | 1 - calibrated confidence | 0.983 +/- 0.019 |
| FP-attack | TN | class-atypicality of the cited features | 0.241 |

### (b) Features the classic narrative cites most often (share of narratives, mean over seeds)

| group | top cited features |
|---|---|
| TN | rst_flag_count (91%), fwd_seg_size_min (85%), bwd_init_win_bytes (69%), packet_length_std (57%), dst_port (48%) |
| FP-attack | flow_bytes_s (98%), dst_port (98%), packet_length_std (91%), fwd_packet_length_max (89%), total_tcp_flow_time (32%) |
| FP-Portscan | flow_bytes_s (99%), dst_port (98%), packet_length_std (92%), fwd_packet_length_max (91%), total_tcp_flow_time (33%) |
| TP-Portscan | fwd_packet_length_max (100%), packet_length_std (99%), flow_bytes_s (99%), total_tcp_flow_time (99%), dst_port (91%) |

