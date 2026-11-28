# Datasets

Source URLs, sizes, checksums and the exact preprocessing configuration of every dataset the project uses. **Data files are never committed** (`data/raw/*` is git-ignored); this page tells you how to obtain and verify them.

## 1. Primary dataset: corrected CIC-IDS2017 (in use)

| | |
|---|---|
| What | CIC-IDS2017 with the labelling errors and flow-construction errors corrected, regenerated from the original PCAPs |
| Paper | L. Liu, G. Engelen, T. Lynar, D. Essam, W. Joosen, *Error Prevalence in NIDS Datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018*, IEEE CNS 2022 |
| Project page (labelling logic, documentation) | https://intrusion-detection.distrinet-research.be/CNS2022/index.html |
| Download | https://intrusion-detection.distrinet-research.be/CNS2022/Datasets/CICIDS2017_improved.zip (343,549,013 bytes, 328 MB) |
| Where to put it | `data/raw/cic2017_improved/` (extract the five CSVs there; the zip may be deleted afterwards) |
| Obtained | 2026-11-27 |

```
mkdir -p data/raw/cic2017_improved
curl -L -o data/raw/cic2017_improved/CICIDS2017_improved.zip https://intrusion-detection.distrinet-research.be/CNS2022/Datasets/CICIDS2017_improved.zip
python -m zipfile -e data/raw/cic2017_improved/CICIDS2017_improved.zip data/raw/cic2017_improved/
python handoff/verify_data.py            # checks every file against handoff/data/checksums.sha256
```

### Files and SHA-256 (`handoff/data/checksums.sha256`, standard `sha256sum -c` format)
| File | Bytes | Rows | SHA-256 |
|---|---|---|---|
| `CICIDS2017_improved.zip` | 343,549,013 | | `97fdb91d339e2d8cf5627f981b831e5e7e400b981c58181c451a38fd03c48883` |
| `monday.csv` | 207,875,155 | 371,624 | `51fe5dc962626efb4ae70dce0303072fb780da0932822b651202ee9c2fbc1aff` |
| `tuesday.csv` | 178,397,720 | 322,078 | `e2a0a5b631dfc6b455cc9f9a88b944110637d70a7f74171473925f76f38b6b0c` |
| `wednesday.csv` | 291,290,505 | 496,641 | `bf46c5f3c792e8817381f724511229569606918eaf07ac986d7a2592b6341bc2` |
| `thursday.csv` | 189,519,159 | 362,076 | `78a4d11eaf473d099e30e71ddb01e0f38218e844c0a9cdd36602145d674af482` |
| `friday.csv` | 285,188,226 | 547,557 | `ebd499e6f23bd59f9cb81bec28178491b02b925fa5640a24215c9437d79482d0` |

2,099,976 flows in total. Each CSV has 91 columns: 83 numeric features (the CICFlowMeter columns, including `Dst Port` and `Protocol`) and 8 identifier / label columns (`id`, `Flow ID`, `Src IP`, `Src Port`, `Dst IP`, `Timestamp`, `Label`, `Attempted Category`).

### The "Attempted" label
The authors flag flows that were *meant* as attacks but show no malicious behaviour (closed port, failed handshake) as `<attack> - Attempted` with an `Attempted Category` (0-6; -1 = not attempted). 11,979 of the 2,099,976 flows carry it. The authors advise never to use it as a class of its own and, when in doubt, to treat the flows as Benign. **The project relabels them Normal (`data.attempted: benign`) and the error analysis reports metrics with and without them** (`results/experiments/error_analysis_v1/ERROR_ANALYSIS.md`). The alternative `data.attempted: drop` removes them.

### Preprocessing configuration (`configs/config.yaml`, section `data`; code: `src/data_loader.py::load_cic_improved`)
| Step | Setting |
|---|---|
| Columns dropped as features | `id`, `Flow ID`, `Src IP`, `Dst IP`, `Src Port`, `Timestamp`, `Label`, `Attempted Category` (identifiers and bookkeeping; they are only kept as `meta_*` columns when `data.include_meta: true`, for error analysis) |
| Feature names | lower-case snake_case (`Flow Duration` -> `flow_duration`); **83 numeric features** listed in `configs/feature_sets.yaml` (`feature_pool`) |
| Non-finite values | +-inf -> NaN -> 0.0 in the preprocessor |
| Label map | `Infiltration - Portscan` -> `Portscan`; `Web Attack - Brute Force / XSS / SQL Injection` -> `Web Attack` |
| Attempted flows | relabelled Normal (`data.attempted: benign`) |
| Duplicates | exact duplicates (all features + label) dropped: 2,099,976 -> 1,836,615 rows (12.5%) |
| Split protocol | `data.split_protocol: temporal`: per class, in capture-time order, first 75% train, 1% gap, last 24% test. Independent of the seed. Alternatives: `daynormal`, `random` |
| Per-class training cap | `data.max_train_per_class: 100000` (random, seeded; the test split is never subsampled) |
| Zero-day (open-set) families | Botnet (729 flows), Web Attack (103), Infiltration (36), Heartbleed (11): never trained on or used for validation; scored as unknown |
| Known classes (9) | DDoS, DoS GoldenEye, DoS Hulk, DoS Slowhttptest, DoS Slowloris, FTP-Patator, Normal, Portscan, SSH-Patator |
| Test split | 440,580 known flows (Normal 344,301; Portscan 30,584; DoS Hulk 38,033; DDoS 22,835; GoldenEye 1,817; Slowloris 927; FTP-Patator 954; SSH-Patator 711; Slowhttptest 418). One hash of the test set is recorded in every experiment (`test_hash` in `fits.csv`) so a change would be detected |
| Validation | block-grouped from the training part (`tier_study.block_size` 1000, `buffer` 200, `data.val_size` 0.15); the open-set threshold is chosen on it (never on test or zero-day flows) |

Class mapping (alphabetical, = the probability-column order of every model): `results/experiments/feature_reduction_v1/class_mapping.json`, copied to `handoff/checkpoints/class_mapping.json`.

## 2. Corrected CSE-CIC-IDS2018 (cross-dataset experiment; **not downloaded yet**)

| | |
|---|---|
| Download | https://intrusion-detection.distrinet-research.be/CNS2022/Datasets/CSECICIDS2018_improved.zip |
| Size | **10.43 GB** compressed (the page's "9.7G" is GiB), about 36 GB uncompressed, 10 daily CSVs of 3-4 GB (`Wednesday-14-02-2018.csv` ... `Friday-02-03-2018.csv`) |
| Columns | 91 per CSV; **all 83 features of the 2017 pool exist with identical names**; the 8 extras are `id`, `flow_id`, `src_ip`, `src_port`, `dst_ip`, `timestamp`, `label`, `attempted_category` (checked 2026-11-28 by reading the zip's central directory and the first CSV header with HTTP range requests, 0.01 MB fetched) |
| Same "Attempted" scheme | yes (documentation: https://intrusion-detection.distrinet-research.be/CNS2022/CSECICIDS2018.html) |
| Disk | the machine this was developed on had 14.6 GB free, so the archive cannot be stored and extracted: the cross-dataset step **streams** it from the website, keeps the 83 features plus label, timestamp and Attempted marker, and writes a compact file (see HANDOFF.md, Phase 5) |

Label harmonisation decided for the cross-dataset study (approved): FTP-Patator <-> FTP-BruteForce and SSH-Patator <-> SSH-Bruteforce merged; the three DDoS tools (LOIC-HTTP, LOIC-UDP, HOIC) -> DDoS; **Portscan stays a 2017-only class** (not mapped to 2018's Infiltration); Heartbleed <-> Heartleech merged only after verifying they are the same attack; Attempted -> Normal in both datasets, with metrics reported with and without Attempted-marked flows. Source URLs, checksums and the preprocessing configuration of the compact file are recorded here when it is produced.

## 3. Legacy datasets (not used any more)
UNSW-NB15 (train 32,293,018 B, SHA-256 `bec7dd5ec88dc2a0ccc7a07879d338395ed7421750f675fd0339e07dfe0648fa`; test 15,380,800 B, `734fe6642edf758f7c94d7d9149426b49d202fe8e7bf0bef47392489c3c0a559`) and the uncorrected CIC-IDS2017 combined CSV (966,204,433 B, `a11606a4f2f653c43a3a0f50e94bf81ca9b0f61e62f5fe7eed5100e3331999ef`) were used by the first version of the project. The UNSW official split is shifted between train and test (Normal-vs-Normal AUC 0.81-0.84 even block-grouped, 34-42% duplicate rows, best-possible accuracy 0.91), which capped accuracy at 0.74; that is why the project moved to the corrected CIC-IDS2017. Their code and results are recoverable from git tag `pre-cic-switch`.
