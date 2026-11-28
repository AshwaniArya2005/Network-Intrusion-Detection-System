# Pickle security review of the reference checkpoint: findings, and the approved JSON addition

Status: **(a) approved and done:** `handoff/checkpoints/reference/preprocessor_58.json` (8,221 bytes, SHA-256 in `reference_model.json` under `preprocessor_json`) sits next to the pickle; every existing record entry and the pickle itself are unchanged. Verified: the transform is identical to the pickle's (maximum difference 0.0) on all 440,580 test flows, 879 zero-day flows and 305,404 training flows (`scripts/pickle_review.py --full`); `scripts/make_reference_checkpoint.py --check` reproduces the pilot with the pickle AND with the JSON and the two give identical results; `tests/test_reference_checkpoint.py` checks the hash, the bit-identical transform and serving from the JSON alone. **The pickle stays until the owner decides (b) and (c) below.**

## 1. What is in `preprocessor_58.pkl`
A joblib pickle of 5,247 bytes (protocol 5). `scripts/pickle_review.py` reads it **without unpickling** (opcode walk plus a byte-level scan; output `results/experiments/reference_checkpoint/pickle_review.json`). Everything it can import comes from `numpy`, `sklearn.preprocessing` (`StandardScaler`, `LabelEncoder`), `joblib` (the array wrapper) and `src.preprocessing.Preprocessor`; no other module name appears anywhere in the file. Its content is the `Preprocessor` state: the feature list, the scaler's mean / scale / variance arrays, the class names of the target encoder, empty categorical encoders and a provenance dict.

**Risk.** Unpickling executes whatever the file asks for, so a *replaced* `preprocessor_58.pkl` (a poisoned download, a malicious pull request touching `handoff/checkpoints/`) would run code when the dashboard starts. Today's mitigations: the SHA-256 in `reference_model.json` (checked by `scripts/make_reference_checkpoint.py --check`, but **not** by the dashboard itself), documentation and the project rule to load only artifacts the project wrote. The pickle holds nothing that needs to be a pickle.

## 2. Where else pickle / joblib is used
| Place | What | Risk / note |
|---|---|---|
| `dashboard/backend/prediction_service.py` | loads the preprocessor (now JSON first, pickle as the fallback) | the one place a server loads a file at start-up |
| `pipelines/train_pipeline.py` | `joblib.dump(preprocessor)` | writes the pickle |
| `src/models/sklearn_model.py` | RF / LR models saved with joblib | teammates' models are pickles; a separate decision (skops or ONNX) |
| tests and scripts (`dashboard_end_to_end`, `make_reference_checkpoint`, `pickle_review`) | load the project's own artifacts | read only after the hash check where it matters |
| XGBoost model, `open_set_*.json`, `calibration_*.json`, `class_reference_*.npz` | native JSON / `np.load(allow_pickle=False)` | already safe |

## 3. Proposed replacement (implemented additively, not yet applied to the artifact)
`Preprocessor.to_dict / from_dict / save_json / load_json` (`src/preprocessing.py`, format `xai-ids-preprocessor/1`): a plain JSON file of the feature list, the scaler's mean / scale / variance as float64, the encoders' class lists and the metadata (8,221 bytes for the reference model). Loading it never executes code.

Evidence so far:
- Round trip is **bit-identical**, not merely close: `tests/test_preprocessing.py` (numeric, categorical and engineered features, unseen categories) and, for the committed checkpoint, `scripts/pickle_review.py` (pickle vs JSON on the 60 sample flows: identical, maximum difference 0.0; `--full` repeats it on the whole temporal test split, the zero-day flows and the training split).
- The dashboard service **prefers `preprocessor_<set>.json` when present** and falls back to the pickle; `tests/test_reference_checkpoint.py` serves the committed checkpoint from a JSON copy and gets predictions, SHAP values and narratives identical to the pickle's.
- Float64 values survive Python's JSON round trip exactly (shortest round-trip representation), so the transformed matrix, hence every prediction and the reproduction of the pilot, cannot change.

## 4. Compatibility implications of applying it
1. **Reproducibility:** unchanged (identical transform). `make_reference_checkpoint.py --check` would keep reproducing the pilot's numbers to the last digit.
2. **Checkpoint record:** a new file `preprocessor_58.json` (8 KB) next to the pickle and a new `artifacts.preprocessor_json` entry with its SHA-256 in `reference_model.json`; the existing entries stay. Anyone with only the pickle keeps working.
3. **Loader policy:** add `dashboard.allow_pickle` (default `true` during a transition, then `false`): with `false` the service refuses a pickle and requires the JSON. `--check` would also verify the JSON hash.
4. **Training pipeline:** `train_and_evaluate` would write the JSON next to (or instead of) the pickle; a small helper `load_preprocessor(path)` replaces the `joblib.load` calls in the studies and scripts.
5. **Old checkpoints** (pickle only) still load through the fallback until the owner removes it.
6. **Dependency coupling:** the JSON restores a `StandardScaler` by setting its fitted attributes; a future scikit-learn that renames them would need `from_dict` updated (a test fails loudly). Applying `(x - mean) / scale` directly would remove the dependency on scikit-learn internals; it would have to be tested against `StandardScaler.transform` first.
7. **Not covered:** teammates' sklearn models (RF / LR) remain pickles; `skops` or ONNX is a separate decision.

## 5. Decisions requested
(a) Add `preprocessor_58.json` to the committed checkpoint and record its hash (keeps the pickle). (b) Later, switch the default to `allow_pickle: false` and delete the committed pickle. (c) Whether to implement the scaler without scikit-learn internals. Until you decide, nothing in `handoff/checkpoints/` changes.
