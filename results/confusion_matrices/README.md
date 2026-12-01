# Confusion matrices: closed set and deployed (open set)

Test split of the corrected CIC-IDS2017 (440,580 known flows, 879 zero-day flows), reference model of seed 42. Every figure is written by
`scripts/open_set_confusion.py` (rows = true class, counts and row %, class sizes on the row labels) and checked against the stored reports
(`checks.csv` in the source folder, all checks pass). Full tables are in `results/experiments/open_set_confusion_v1*/`.

| model (what differs) | closed set (no Unknown; every flow forced into a known class) | deployed / open set (low confidence = Unknown, zero-day rows shown) |
|---|---|---|
| **default 9-class**, original threshold (5% of all validation flows) | `default_9class/closed_set.png` | `default_9class/open_set.png` |
| 9-class, threshold calibrated on Normal flows, 5% budget (`normal5`) | `9class_normal5/closed_set.png` | `9class_normal5/open_set.png` |
| merged Slowhttptest + Slowloris = "Slow DoS" (`slow_dos`), original threshold | `slow_dos/closed_set.png` | `slow_dos/open_set.png` |
| merged `slow_dos` + Normal-5% threshold (`slow_dos_normal5`) | `slow_dos_normal5/closed_set.png` | `slow_dos_normal5/open_set.png` |

The closed-set matrix of a threshold variant equals the default's (same model, only the threshold differs); it is kept per model so each pair can be read side by side.
The frozen baseline plots stay in `results/plots/` (unchanged). Regenerate: `XAI_IDS_CONFIG=configs/<name>.yaml python scripts/open_set_confusion.py` (no config = default).
