"""The deployed (open-set) confusion matrix of the reference model, next to its closed-set matrix, with a reconciliation against every stored report.

    python scripts/open_set_confusion.py          # needs the dataset; no arguments; retrains nothing, tunes nothing

Reference model = the committed checkpoint (handoff/checkpoints/reference/, SHA-256 checked against handoff/checkpoints/reference_model.json: XGBoost, seed 42, 58 features) and its FROZEN
open-set threshold (open_set_58.json, the 5% quantile of the validation max probability). A flow is Unknown when its max probability is below it. Both views are scored from the checkpoint:
the 440,580 known test flows and the 879 zero-day flows (their per-flow predictions are not stored anywhere else). The stored per-flow predictions of the pilot refit
(results/experiments/error_analysis_v1/_predictions/, git-ignored) are used as an independent cross-check when present.
Writes results/experiments/open_set_confusion_v1/: confusion_open_{known,zero_day}_{counts,rownorm}.csv, per_class_summary.csv, zero_day_summary.csv, checks.csv, RESULTS.md, figures/open_set_confusion.png.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score

from pipelines.run_feature_reduction_study import seed_data
from scripts.make_reference_checkpoint import SEED, TIER, artifact_paths, record_path, sha256
from scripts.open_set_thresholds_report import md
from src.evaluation.metrics import confusion_matrix_tables, open_set_confusion_tables
from src.evaluation.plots import PRIMARY_POOL, plot_confusion_matrix, plot_confusion_matrix_for_scheme, plot_open_set_confusion, plot_roc_curve, tier_plot_paths
from src.models.model_factory import create_model
from src.preprocessing import Preprocessor
from src.utils.config_loader import get_label_scheme, load_config, load_feature_sets, load_yaml, resolve_path, scheme_tag

EXP = resolve_path("results/experiments")
OUT = EXP / f"open_set_confusion_v1{scheme_tag(load_config())}"       # a non-default label scheme (XAI_IDS_CONFIG=configs/slow_dos.yaml) writes next to it, never over it
UNKNOWN = "Unknown"


def main() -> int:
    config = load_config()
    config["dashboard"]["feature_set"] = str(TIER)
    cfg, _, splits = seed_data(config, load_feature_sets(), SEED)
    cfg["dashboard"]["feature_set"] = str(TIER)
    paths = artifact_paths(cfg)
    tag, rec_path = scheme_tag(cfg), record_path(cfg)
    expected = json.loads(rec_path.read_text())["artifacts"]
    bad = [k for k, p in paths.items() if p.exists() and sha256(p) != expected[k]["sha256"]]
    if bad:
        raise SystemExit(f"SHA-256 mismatch with {rec_path} for {bad}: these are not the committed checkpoint files")
    pre = Preprocessor.load_json(paths["preprocessor_json"])
    model = create_model(cfg["model"]["type"], cfg["model"]["params"])
    model.load(str(paths["model"]))
    threshold = float(json.loads(paths["open_set_threshold"].read_text())["confidence_threshold"])
    classes = [str(c) for c in pre.target_encoder.classes_]
    X, y = pre.transform(splits.test)
    proba = model.predict_proba(X)
    zero_proba = model.predict_proba(pre.transform_features(splits.unknown))
    true = np.array(classes)[y]
    fam_col = cfg["data"]["fine_grained_target_column"]
    families = sorted(splits.unknown[fam_col].unique())
    zfam = splits.unknown[fam_col].to_numpy()

    known, known_share = open_set_confusion_tables(true, proba, classes, threshold)
    zero, zero_share = open_set_confusion_tables(zfam, zero_proba, classes, threshold, row_names=families)
    closed, _ = confusion_matrix_tables(true, np.array(classes)[proba.argmax(1)], classes)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "figures").mkdir(exist_ok=True)
    for name, t in (("known_counts", known), ("known_rownorm", known_share), ("zero_day_counts", zero), ("zero_day_rownorm", zero_share)):
        t.to_csv(OUT / f"confusion_open_{name}.csv")

    # ---- summaries
    k, z = known.to_numpy(), zero.to_numpy()
    support = k.sum(1)
    mean5 = None
    if not tag:                                       # the 5-seed reference of the 9-class scheme (open_set_thresholds_v1)
        ref = pd.read_csv(EXP / "open_set_thresholds_v1" / "per_class.csv")
        ref = ref[(ref["rule"] == "A_global") & np.isclose(ref["param"], 0.05)]
        seed42 = ref[ref["seed"] == SEED].set_index("class")
        mean5 = ref.groupby("class")["false_unknown"].mean()
    per_class = pd.DataFrame({
        "class": classes, "support": support, "assigned_correct": np.diag(k[:, :-1]), "assigned_other_known_class": support - np.diag(k[:, :-1]) - k[:, -1], "rejected_as_Unknown": k[:, -1],
        "rejection_rate": (k[:, -1] / support).round(4), "closed_set_recall": (np.diag(closed.to_numpy()) / support).round(4), "open_set_recall": (np.diag(k[:, :-1]) / support).round(4),
        **({"rejection_rate_5_seed_mean": [round(float(mean5[c]), 4) for c in classes]} if mean5 is not None else {})})
    per_class.to_csv(OUT / "per_class_summary.csv", index=False)
    zsum = pd.DataFrame({"family": families, "n": z.sum(1), "rejected_as_Unknown (detected)": z[:, -1], "assigned_a_known_class (missed)": z.sum(1) - z[:, -1],
                         "detection_rate": (z[:, -1] / z.sum(1)).round(4)})
    zsum["most_common_known_class_when_missed"] = [classes[int(np.argmax(r[:-1]))] if r[:-1].sum() else "-" for r in z]
    zsum.to_csv(OUT / "zero_day_summary.csv", index=False)

    # ---- reconciliation
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str) -> None:
        checks.append((name, bool(ok), detail))

    called = np.where(proba.max(1) < threshold, len(classes), proba.argmax(1))
    rejected_argmax = np.zeros((len(classes), len(classes)), dtype=int)
    np.add.at(rejected_argmax, (y[called == len(classes)], proba.argmax(1)[called == len(classes)]), 1)
    check("known test flows: counts sum to the evaluated flows", k.sum() == len(splits.test) == 440580, f"{k.sum()} = {len(splits.test)} test flows")
    check("zero-day flows: counts sum to the zero-day set", z.sum() == len(splits.unknown) == 879, f"{z.sum()} = {len(splits.unknown)} zero-day flows; families {families}")
    check("axes: rows = known classes, columns = known classes + Unknown last, same sorted order as the encoder", list(known.index) == classes and list(known.columns) == classes + [UNKNOWN] and classes == sorted(classes),
          str(list(known.columns)))
    check("row sums = class support in the test frame", (support == np.bincount(y, minlength=len(classes))).all() and (support == splits.test[cfg["data"]["target_column"]].value_counts().reindex(classes).to_numpy()).all(), str(support.tolist()))
    pred_counts = np.bincount(called, minlength=len(classes) + 1)
    check("column sums = number of flows called each class / Unknown (recomputed separately)", (k.sum(0) == pred_counts).all(), str(k.sum(0).tolist()))
    check("closed-set matrix = open-set matrix + the rejected flows put back in their argmax class", (k[:, :-1] + rejected_argmax == closed.to_numpy()).all(), "0 differing cells of 81")
    rate = dict(zip(classes, per_class["rejection_rate"]))
    n_rej, n_zd = int(k[:, -1].sum()), int(z[:, -1].sum())
    if not tag:                                       # checks against the reports and the pilot that exist for the 9-class scheme
        pilot = pd.read_csv(EXP / "feature_reduction_v1" / "confusion_long.csv", keep_default_na=False, na_values=[""])
        pilot = pilot[(pilot.arm == "A_decorr") & (pilot.method == "ranked") & (pilot.tier == TIER) & (pilot.seed == SEED) & (pilot.draw == 0)]
        piv = pilot.pivot_table(index="true", columns="pred", values="count", aggfunc="sum", fill_value=0).reindex(index=classes, columns=classes, fill_value=0).to_numpy()
        check("closed-set matrix of the checkpoint = the pilot's stored seed-42 matrix (feature_reduction_v1/confusion_long.csv)", (piv == closed.to_numpy()).all(), f"{int((piv != closed.to_numpy()).sum())} differing cells of 81")
        stored = EXP / "error_analysis_v1" / "_predictions" / f"pred_A{TIER}_seed{SEED}.parquet"
        if stored.exists():
            sp = pd.read_parquet(stored)
            sproba = sp[[f"p_{c}" for c in classes]].to_numpy().astype(float)
            scalled = np.where(sproba.max(1) < threshold, len(classes), sproba.argmax(1))
            check("stored per-flow predictions (pilot refit): same true labels", (sp["true"].to_numpy() == y).all(), f"{len(sp)} flows")
            check("stored per-flow predictions: same argmax class", (sp["pred"].to_numpy() == proba.argmax(1)).all(), f"{int((sp['pred'].to_numpy() != proba.argmax(1)).sum())} flows differ")
            d = int((scalled != called).sum())
            check("stored per-flow predictions: same open-set decision (float32 probabilities near the threshold may flip a flow)", d <= 5, f"{d} of {len(y)} flows differ")
        else:
            check("stored per-flow predictions present", False, f"{stored} not found: regenerate with pipelines/run_error_analysis.py --step fit")
        thr_ref = pd.read_csv(EXP / "open_set_thresholds_v1" / "thresholds.csv")
        thr_ref = float(thr_ref[(thr_ref.seed == SEED) & (thr_ref.rule == "A_global") & np.isclose(thr_ref.param, 0.05)]["threshold"].iloc[0])
        rec = json.loads(rec_path.read_text())["reproduces_pilot_seed_42"]
        check("threshold = frozen open_set_58.json = reference_model.json = open_set_thresholds_v1 (seed 42, 5%)", abs(threshold - thr_ref) < 1e-6 and abs(threshold - rec["open_set_threshold"]) < 1e-12, f"{threshold:.10f} vs {thr_ref:.6f}")
        rate = dict(zip(classes, per_class["rejection_rate"]))
        check("per-class rejection rate = reference_model.json false_unknown_by_class", all(abs(rate[c] - rec["false_unknown_by_class"][c]) < 1e-4 for c in classes), str({c: rate[c] for c in classes}))
        check("per-class rejection rate = open_set_thresholds_v1/per_class.csv (seed 42)", all(abs(k[i, -1] / support[i] - seed42.loc[c, "false_unknown"]) < 1e-6 for i, c in enumerate(classes)), "max difference < 1e-6")
        ov = pd.read_csv(EXP / "open_set_thresholds_v1" / "overall.csv")
        ov = ov[(ov.seed == SEED) & (ov.rule == "A_global") & np.isclose(ov.param, 0.05)].iloc[0]
        n_rej, n_zd = int(k[:, -1].sum()), int(z[:, -1].sum())
        check("overall false-Unknown on known test flows = overall.csv", abs(n_rej / k.sum() - ov["false_unknown_known_test"]) < 1e-6 and abs(n_rej / k.sum() - rec["false_unknown_overall"]) < 1e-4, f"{n_rej} of {k.sum()} = {n_rej / k.sum():.6f}")
        check("open-set accuracy (rejection counts as wrong) = overall.csv", abs(np.trace(k[:, :-1]) / k.sum() - ov["open_accuracy"]) < 1e-6, f"{np.trace(k[:, :-1]) / k.sum():.6f}")
        check("zero-day detection (overall and per family) = overall.csv and reference_model.json", abs(n_zd / z.sum() - ov["zero_day_detection"]) < 1e-6 and abs(n_zd / z.sum() - rec["unknown_detection_rate"]["checkpoint"]) < 1e-4
              and all(abs(zsum.set_index("family").loc[f, "detection_rate"] - ov[f"zd_{f}"]) < 1e-4 for f in families), f"{n_zd} of {z.sum()}; " + str(dict(zip(zsum["family"], zsum["detection_rate"]))))
        check("precision of Unknown (zero-day rejected / all rejected) = overall.csv", abs(n_zd / (n_rej + n_zd) - ov["unknown_precision"]) < 1e-6, f"{n_zd} / ({n_rej} + {n_zd}) = {n_zd / (n_rej + n_zd):.6f}")
        pc = seed42
        check("per-class open recall = per_class.csv (seed 42)", all(abs(per_class.loc[i, "open_set_recall"] - pc.loc[c, "open_recall"]) < 1e-4 for i, c in enumerate(classes)), "max difference < 1e-4")
        check("per-class open precision (known test flows only) = per_class.csv (seed 42)",
              all(abs(k[i, i] / max(k[:, i].sum(), 1) - pc.loc[c, "open_precision"]) < 1e-4 for i, c in enumerate(classes)), "max difference < 1e-4")
    else:                                             # a new scheme has no pilot or earlier report: the checkpoint record written in the same run is the reference
        rec_all = json.loads(rec_path.read_text())
        rec = rec_all.get("reproduces_this_scheme") or rec_all[f"reproduces_pilot_seed_{SEED}"]       # a variant of the default scheme (another seed, another calibration) records under the pilot key
        check("threshold = the record's frozen open-set threshold", abs(threshold - rec["open_set_threshold"]) < 1e-12, f"{threshold:.10f}")
        check("per-class rejection rate = the record's false_unknown_by_class", all(abs(rate[c] - rec["false_unknown_by_class"][c]) < 1e-4 for c in classes), str(rate))
        check("overall false-Unknown on known test flows = the record's", abs(n_rej / k.sum() - rec["false_unknown_overall"]) < 1e-4, f"{n_rej} of {k.sum()}")
        check("zero-day detection = the record's unknown_detection_rate", abs(n_zd / z.sum() - rec["unknown_detection_rate"]["checkpoint"]) < 1e-4, f"{n_zd} of {z.sum()}")
    pd.DataFrame(checks, columns=["check", "pass", "detail"]).assign(result=lambda d: d["pass"].map({True: "PASS", False: "FAIL"})).drop(columns="pass").to_csv(OUT / "checks.csv", index=False)

    plot_open_set_confusion(known, zero, OUT / "figures" / "open_set_confusion.png",
                            f"Deployed (open-set) confusion matrix, reference model{tag} (seed {SEED}, {TIER} features), frozen threshold {threshold:.6f}. Known: {k.sum():,} test flows. Zero-day: {z.sum()} flows")
    plot_confusion_matrix(y, proba.argmax(1), classes, OUT / "figures" / "confusion_closed_set.png",
                          f"Closed-set confusion matrix (no Unknown), reference model{tag} (seed {SEED}, {TIER} features). Known: {k.sum():,} test flows")
    dest = resolve_path("results/confusion_matrices") / (tag.lstrip("_") or "current") / cfg["model"]["type"]      # the main results folder: <variant>/<model.type>/{closed_set,open_set}.png
    dest.mkdir(parents=True, exist_ok=True)
    for src, name in (("confusion_closed_set.png", "closed_set.png"), ("open_set_confusion.png", "open_set.png")):
        shutil.copy(OUT / "figures" / src, dest / name)
    if tag == scheme_tag(load_yaml("configs/config.yaml")):           # the default model also is the 58f entry of the main tier plots (results/plots/<model>/, next to the 83/40/30/20-feature tier-study models)
        scheme_name, merge_groups = get_label_scheme(cfg)[:2]
        cm_path, roc_path = tier_plot_paths(resolve_path("results/plots") / cfg["model"]["type"], PRIMARY_POOL, str(TIER), scheme_name)
        prefix = f"{cfg['model']['type']}, default model ({TIER} decorrelated features, seed {SEED}): "
        plot_confusion_matrix_for_scheme(y, proba.argmax(1), classes, cm_path, scheme_name, merge_groups, cfg["data"]["normal_category"], title_prefix=prefix)
        plot_roc_curve(y, proba, classes, roc_path, cfg["data"]["normal_category"], title_prefix=prefix)
    write_results(per_class, zsum, known, zero, checks, threshold, classes, float((proba.argmax(1) == y).mean()), float(f1_score(y, proba.argmax(1), average="macro")))
    failed = [c for c, ok, _ in checks if not ok]
    print(f"{len(checks) - len(failed)} of {len(checks)} checks pass" + (f"; FAILED: {failed}" if failed else ""))
    return 1 if failed else 0


def write_results(per_class, zsum, known, zero, checks, threshold, classes, closed_acc, closed_f1) -> None:
    known_unknown, zd_unknown = int(per_class["rejected_as_Unknown"].sum()), int(zsum["rejected_as_Unknown (detected)"].sum())
    out =["# Deployed (open-set) confusion matrix of the reference model", "",
           "## 1. Closed-set performance and deployed performance are two different things (read first)",
           f"- **Closed-set** (`figures/confusion_closed_set.png`, accuracy {closed_acc:.3f}, macro F1 {closed_f1:.3f}): every known test flow is forced into one of the {len(classes)} known classes. There is no Unknown and no zero-day flow.",
           f"- **Deployed / open-set** (this folder): a flow whose max probability is below the frozen threshold ({threshold:.6f}, the 5% quantile of the validation max probability) is called **Unknown** instead. "
           "A known flow called Unknown is not a missed attack (the alert is raised), but it is not correctly classified either; a Normal flow called Unknown is a false alarm.",
           f"- The rows are the true labels, so the {len(classes)} known rows can be read against the closed-set matrix (rejected flows are the only difference, section 4), and the 4 zero-day rows are a separate evaluation view: "
           "for them **Unknown is the good cell** and any known class is a miss.", "",
           "Limits: one model (seed 42, the committed reference checkpoint). Rejection rates of the small classes vary a lot between seeds (last column of section 2, 5-seed mean of the same rule); "
           "zero-day families are from the same lab and capture as the training data; **Unknown means 'unlike the known classes', not 'confirmed malicious'** " + f"({known_unknown:,} of the {known_unknown + zd_unknown:,} Unknown calls here, {known_unknown / (known_unknown + zd_unknown):.1%}, are known test flows).", "",
           "## 2. Known test flows: where each class goes (counts in `confusion_open_known_counts.csv`, row shares in `..._rownorm.csv`, figure `figures/open_set_confusion.png`)", "", md(per_class), "",
           "`assigned_other_known_class` = called a different known class; `rejection_rate` = share called Unknown; `closed_set_recall` = recall without rejection; `open_set_recall` = recall with rejection (a rejected flow counts as wrong).", "",
           "## 3. Zero-day families (separate view: `confusion_open_zero_day_counts.csv`)", "", md(zsum), "",
           f"Where the zero-day flows go, by predicted column (counts):", "", md(zero.reset_index()), "",
           "## 4. Reconciliation (`checks.csv`)", "", "| check | result | detail |", "|---|---|---|"]
    out += [f"| {c} | {'PASS' if ok else '**FAIL**'} | {d[:150]} |" for c, ok, d in checks]
    out += ["", "No retraining, threshold tuning or model change: the model, preprocessor and threshold are the committed checkpoint files, verified by SHA-256 against `handoff/checkpoints/reference_model.json` before use."]
    (OUT / "RESULTS.md").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
