"""Error analysis, step 2: diagnose the three classification problems of the baseline from the saved per-flow predictions.

    python scripts/error_analysis_report.py        # after: python pipelines/run_error_analysis.py --step fit

Problems: E1 Normal -> Portscan (false positives), E2 Slowhttptest -> Normal (missed attacks), E3 Slowloris <-> Slowhttptest (E3a Slowloris called Slowhttptest, E3b the reverse).
Baseline models: arm A of the pilot with 58 features (A58) and its top-20 tier (A20), seeds 42-46. The test set and the test labels are never modified; this script only reads.

What it does (each result is a CSV under results/experiments/error_analysis_v1/diagnosis/, with figures and a DIAGNOSIS.md of the numbers):
  inventory          error counts and rates per config and seed; the merged "slow DoS" view
  persistence        are the SAME flows misclassified in every seed? (observed vs the overlap expected if errors were independent across seeds), and the list of misclassified flows with
                     probabilities and raw identifiers (misclassified_flows_A58.csv)
  probabilities      how confident are the wrong predictions, can the probability separate errors from correct flows (diagnostic view: NOT used to choose any fix)
  feature effects    per feature, AUC of the error group against correctly classified flows (what makes an error look like its predicted class, what separates it from it), position of the
                     feature in the ranking, and the Slowloris-vs-Slowhttptest separability and train-to-test drift of every feature
  metadata           time, source-IP concentration, destination ports, "Attempted" markers of the error flows against the correct ones
  knn                label ambiguity: what the nearest TRAINING flows (standardised features) of an error flow are labelled, incl. the share of "Attempted" flows among them
  imbalance          class counts, effective training weights, the time window of every class in train and test
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import ks_2samp, rankdata  # noqa: E402
from sklearn.neighbors import NearestNeighbors  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

from pipelines.run_error_analysis import seed_data_meta  # noqa: E402
from pipelines.run_feature_reduction_study import load_rankings  # noqa: E402
from src.utils.config_loader import load_config, load_feature_sets, resolve_path  # noqa: E402

OUT = resolve_path("results/experiments/error_analysis_v1")
DIAG = OUT / "diagnosis"
N, P, SH, SL = "Normal", "Portscan", "DoS Slowhttptest", "DoS Slowloris"
ERR = {"E1 Normal->Portscan": (N, P), "E2 Slowhttptest->Normal": (SH, N), "E3a Slowloris->Slowhttptest": (SL, SH), "E3b Slowhttptest->Slowloris": (SH, SL)}
CONFIGS = {"A58": 58, "A20": 20}
RNG = np.random.default_rng(0)


def auc_u(a: np.ndarray, b: np.ndarray) -> float:
    """P(a > b) + 0.5 P(a = b): the AUC of separating group a (high) from group b (low), via the rank-sum statistic."""
    r = rankdata(np.concatenate([a, b]))
    return float((r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b)))


def sample(mask: np.ndarray, n: int) -> np.ndarray:
    idx = np.flatnonzero(mask)
    return idx if len(idx) <= n else np.sort(RNG.choice(idx, n, replace=False))


class Data:
    def __init__(self):
        config, feature_sets = load_config(), load_feature_sets()
        fr = config["feature_reduction"]
        self.seeds = fr["pilot_seeds"]
        self.classes = json.loads((OUT / "class_mapping.json").read_text())["classes"]
        self.idx = {c: i for i, c in enumerate(self.classes)}
        self.ranking = load_rankings(resolve_path(fr["out_dir"]))["A_decorr"]
        self.preds = {(n, s): pd.read_parquet(OUT / "_predictions" / f"pred_{n}_seed{s}.parquet") for n in CONFIGS for s in self.seeds}
        _, _, splits = seed_data_meta(config, feature_sets, fr["ranking_seed"])
        self.train, self.test = splits.train.reset_index(drop=True), splits.test.reset_index(drop=True)
        meta = pd.read_parquet(OUT / "test_meta.parquet")
        if len(meta) != len(self.test) or not (meta.attack_cat.to_numpy() == self.test.attack_cat.to_numpy()).all():
            raise RuntimeError("the reloaded test frame differs from the one the predictions were made on")
        for key, p in self.preds.items():
            if len(p) != len(self.test) or not (p["true"].to_numpy() == self.test.attack_cat.map(self.idx).to_numpy()).all():
                raise RuntimeError(f"predictions {key} are not aligned with the test frame")

    def y(self, cfg="A58", seed=42):
        p = self.preds[(cfg, seed)]
        return p["true"].to_numpy(), p["pred"].to_numpy()

    def probs(self, cfg="A58", seed=42):
        return self.preds[(cfg, seed)][[f"p_{c}" for c in self.classes]].to_numpy(dtype=np.float64)

    def wrong(self, typ, cfg="A58", seed=42):
        t, p = ERR[typ]
        y, yp = self.y(cfg, seed)
        return (y == self.idx[t]) & (yp == self.idx[p])


# ------------------------------------------------------------------ inventory, persistence
def inventory(d: Data) -> pd.DataFrame:
    rows = []
    for (cfg, seed), p in d.preds.items():
        y, yp = p["true"].to_numpy(), p["pred"].to_numpy()
        for typ, (t, pr) in ERR.items():
            n_class = int((y == d.idx[t]).sum())
            n = int(((y == d.idx[t]) & (yp == d.idx[pr])).sum())
            rows.append({"config": cfg, "seed": seed, "error": typ, "n_wrong": n, "n_true_class": n_class, "rate": n / n_class})
        slow = np.isin(y, [d.idx[SH], d.idx[SL]])
        rows.append({"config": cfg, "seed": seed, "error": "slow-DoS merged: called neither slow class", "n_wrong": int((slow & ~np.isin(yp, [d.idx[SH], d.idx[SL]])).sum()), "n_true_class": int(slow.sum()),
                     "rate": float((slow & ~np.isin(yp, [d.idx[SH], d.idx[SL]])).sum() / slow.sum())})
    return pd.DataFrame(rows)


def persistence(d: Data) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, flows = [], []
    meta_cols = [c for c in d.test.columns if c.startswith("meta_") and c != "meta_id"]
    for typ, (t, pr) in ERR.items():
        W = np.stack([d.wrong(typ, "A58", s) for s in d.seeds])
        count = W.sum(axis=0)
        in_class = (d.y("A58", d.seeds[0])[0] == d.idx[t])
        n_class = int(in_class.sum())
        rates = W.sum(axis=1) / n_class
        any_wrong = int((count >= 1).sum())
        all_wrong = int((count == len(d.seeds)).sum())
        expected_all = n_class * float(np.prod(rates))
        jac = [(W[a] & W[b]).sum() / max((W[a] | W[b]).sum(), 1) for a, b in itertools.combinations(range(len(d.seeds)), 2)]
        rows.append({"error": typ, "true_class_flows": n_class, "wrong_per_seed_mean": float(W.sum(axis=1).mean()), "flows_wrong_in_at_least_1_seed": any_wrong, "flows_wrong_in_all_seeds": all_wrong,
                     **{f"flows_wrong_in_{k}_seeds": int((count == k).sum()) for k in range(1, len(d.seeds) + 1)}, "expected_wrong_in_all_seeds_if_independent": expected_all,
                     "observed_over_expected": all_wrong / expected_all if expected_all > 0 else float("nan"), "mean_pairwise_jaccard_between_seeds": float(np.mean(jac)),
                     "share_of_a_seeds_errors_that_are_persistent": all_wrong / max(float(W.sum(axis=1).mean()), 1)})
        sel = np.flatnonzero(count >= 1)
        P_true = np.mean([d.probs("A58", s)[:, d.idx[t]] for s in d.seeds], axis=0)
        P_pred = np.mean([d.probs("A58", s)[:, d.idx[pr]] for s in d.seeds], axis=0)
        f = d.test.loc[sel, meta_cols + ["attack_cat"]].copy()
        f.insert(0, "test_row", sel)
        f.insert(1, "error", typ)
        f["n_seeds_wrong"] = count[sel]
        f["mean_p_true_class"], f["mean_p_predicted_class"] = P_true[sel], P_pred[sel]
        for c in d.classes:
            f[f"p_{c}_seed42"] = d.probs("A58", 42)[sel, d.idx[c]]
        flows.append(f)
    # does the 20-feature tier repeat the 58-feature errors?
    extra = []
    for typ in ERR:
        a58 = np.stack([d.wrong(typ, "A58", s) for s in d.seeds]).any(axis=0)
        a20 = np.stack([d.wrong(typ, "A20", s) for s in d.seeds]).any(axis=0)
        extra.append({"error": typ, "A58_flows_wrong_in_any_seed": int(a58.sum()), "A20_flows_wrong_in_any_seed": int(a20.sum()), "both": int((a58 & a20).sum()),
                      "share_of_A20_errors_also_wrong_in_A58": float((a58 & a20).sum() / max(a20.sum(), 1))})
    return pd.DataFrame(rows).merge(pd.DataFrame(extra), on="error"), pd.concat(flows, ignore_index=True)


# ------------------------------------------------------------------ probabilities
def probabilities(d: Data) -> tuple[pd.DataFrame, pd.DataFrame]:
    summ, trade = [], []
    fig, axes = plt.subplots(1, 4, figsize=(20, 4.2), facecolor="#fcfcfb")
    for ax, (typ, (t, pr)) in zip(axes, ERR.items()):
        err_p, ok_pred_p, err_t, ok_true_p = [], [], [], []
        for s in d.seeds:
            y, yp = d.y("A58", s)
            pb = d.probs("A58", s)
            w = d.wrong(typ, "A58", s)
            err_p.append(pb[w, d.idx[pr]])
            err_t.append(pb[w, d.idx[t]])
            ok_pred_p.append(pb[(y == d.idx[pr]) & (yp == d.idx[pr]), d.idx[pr]])
            ok_true_p.append(pb[(y == d.idx[t]) & (yp == d.idx[t]), d.idx[t]])
        err_p, ok_pred_p, err_t, ok_true_p = (np.concatenate(x) for x in (err_p, ok_pred_p, err_t, ok_true_p))
        q = lambda a: np.quantile(a, [0.1, 0.5, 0.9])
        summ.append({"error": typ, "n_error_flows_all_seeds": len(err_p), "p_predicted_class_of_errors_q10_q50_q90": " / ".join(f"{v:.3f}" for v in q(err_p)),
                     f"p_{pr}_of_correct_{pr}_flows_q10_q50_q90": " / ".join(f"{v:.3f}" for v in q(ok_pred_p)), "p_true_class_of_errors_q10_q50_q90": " / ".join(f"{v:.3f}" for v in q(err_t)),
                     "share_of_errors_with_p_predicted_above_0.9": float((err_p > 0.9).mean()), "share_of_errors_with_p_predicted_above_0.99": float((err_p > 0.99).mean()),
                     "auc_p_predicted_errors_vs_correct_predicted_class": auc_u(ok_pred_p[:200000], err_p) if len(err_p) else float("nan")})
        for tau in (0.5, 0.7, 0.8, 0.9, 0.95, 0.99, 0.999):
            trade.append({"error": typ, "threshold_on_p_predicted_class": tau, "errors_removed_share": float((err_p < tau).mean()), "correct_predicted_class_flows_lost_share": float((ok_pred_p < tau).mean())})
        bins = np.linspace(0, 1, 41)
        ax.hist(ok_pred_p, bins=bins, density=True, alpha=0.5, color="#2a78d6", label=f"correct {pr} flows")
        ax.hist(err_p, bins=bins, density=True, alpha=0.6, color="#e34948", label=f"{typ} errors")
        ax.set_yscale("log")
        ax.set_xlabel(f"probability of the (wrong) predicted class {pr}")
        ax.set_title(typ, fontsize=10, fontweight="bold")
        ax.legend(frameon=False, fontsize=7)
        ax.set_facecolor("#fcfcfb")
    fig.tight_layout()
    fig.savefig(DIAG / "probabilities.png", dpi=150)
    plt.close(fig)
    return pd.DataFrame(summ), pd.DataFrame(trade)


# ------------------------------------------------------------------ feature effects
def feature_effects(d: Data) -> dict[str, pd.DataFrame]:
    feats = d.ranking
    X = d.test[feats].fillna(0.0).to_numpy(dtype=np.float64)
    y, yp = d.y("A58", 42)
    ix = d.idx
    groups = {"E1 Normal->Portscan": ((y == ix[N]) & (yp == ix[P]), (y == ix[N]) & (yp == ix[N]), (y == ix[P]) & (yp == ix[P]), "correct Normal", "correct Portscan"),
              "E2 Slowhttptest->Normal": ((y == ix[SH]) & (yp == ix[N]), (y == ix[SH]) & (yp == ix[SH]), (y == ix[N]) & (yp == ix[N]), "correct Slowhttptest", "correct Normal"),
              "E3a Slowloris->Slowhttptest": ((y == ix[SL]) & (yp == ix[SH]), (y == ix[SL]) & (yp == ix[SL]), (y == ix[SH]) & (yp == ix[SH]), "correct Slowloris", "correct Slowhttptest"),
              "E3b Slowhttptest->Slowloris": ((y == ix[SH]) & (yp == ix[SL]), (y == ix[SH]) & (yp == ix[SH]), (y == ix[SL]) & (yp == ix[SL]), "correct Slowhttptest", "correct Slowloris")}
    out, ecdf_top = {}, {}
    for typ, (err, ref1, ref2, n1, n2) in groups.items():
        e, r1, r2 = X[err], X[sample(ref1, 40000)], X[sample(ref2, 40000)]
        rows = []
        for j, f in enumerate(feats):
            rows.append({"feature": f, "rank_in_A_ranking": j + 1, f"auc_error_vs_{n1}": auc_u(e[:, j], r1[:, j]), f"auc_error_vs_{n2}": auc_u(e[:, j], r2[:, j]),
                         "median_error": float(np.median(e[:, j])), f"median_{n1}": float(np.median(r1[:, j])), f"median_{n2}": float(np.median(r2[:, j]))})
        df = pd.DataFrame(rows)
        c1, c2 = f"auc_error_vs_{n1}", f"auc_error_vs_{n2}"
        df["separation_from_own_class"] = (df[c1] - 0.5).abs() * 2
        df["separation_from_predicted_class"] = (df[c2] - 0.5).abs() * 2
        out[typ] = df.sort_values("separation_from_own_class", ascending=False)
        ecdf_top[typ] = (list(out[typ].feature[:4]), e, r1, r2, n1, n2, [feats.index(f) for f in out[typ].feature[:4]])
    # Slowloris vs Slowhttptest: separability and train-to-test drift of every feature
    Xtr = d.train[feats].fillna(0.0).to_numpy(dtype=np.float64)
    tr_sl, tr_sh = Xtr[(d.train.attack_cat == SL).to_numpy()], Xtr[(d.train.attack_cat == SH).to_numpy()]
    te_sl, te_sh = X[(d.test.attack_cat == SL).to_numpy()], X[(d.test.attack_cat == SH).to_numpy()]
    rows = []
    for j, f in enumerate(feats):
        rows.append({"feature": f, "rank_in_A_ranking": j + 1, "auc_Slowloris_vs_Slowhttptest_train": auc_u(tr_sl[:, j], tr_sh[:, j]), "auc_Slowloris_vs_Slowhttptest_test": auc_u(te_sl[:, j], te_sh[:, j]),
                     "drift_ks_Slowloris_train_vs_test": ks_2samp(tr_sl[:, j], te_sl[:, j]).statistic, "drift_ks_Slowhttptest_train_vs_test": ks_2samp(tr_sh[:, j], te_sh[:, j]).statistic})
    pair = pd.DataFrame(rows)
    pair["separation_train"] = (pair.auc_Slowloris_vs_Slowhttptest_train - 0.5).abs() * 2
    pair["separation_test"] = (pair.auc_Slowloris_vs_Slowhttptest_test - 0.5).abs() * 2
    out["slow_pair"] = pair.sort_values("separation_train", ascending=False)
    # figure: ECDFs of the 4 most separating features per error type
    fig, axes = plt.subplots(len(ecdf_top), 4, figsize=(18, 3.6 * len(ecdf_top)), facecolor="#fcfcfb")
    for r, (typ, (names, e, r1, r2, n1, n2, cols)) in enumerate(ecdf_top.items()):
        for c, (f, j) in enumerate(zip(names, cols)):
            ax = axes[r, c]
            for arr, lab, col in ((e[:, j], f"{typ} (errors)", "#e34948"), (r1[:, j], n1, "#2a78d6"), (r2[:, j], n2, "#1baf7a")):
                v = np.sort(arr)
                ax.plot(v, np.arange(1, len(v) + 1) / len(v), label=lab, color=col)
            ax.set_xscale("symlog", linthresh=1.0)
            ax.set_title(f, fontsize=9, fontweight="bold")
            ax.set_facecolor("#fcfcfb")
            if c == 0:
                ax.legend(frameon=False, fontsize=6)
    fig.suptitle("Most separating features of each error group (ECDF, A58 seed 42)", fontsize=11)
    fig.tight_layout()
    fig.savefig(DIAG / "feature_ecdf.png", dpi=130)
    plt.close(fig)
    return out


# ------------------------------------------------------------------ metadata
def metadata(d: Data) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    y, yp = d.y("A58", 42)
    ix, T = d.idx, d.test
    ts = pd.to_datetime(T["meta_timestamp"])
    attackers = set(pd.concat([d.train.loc[d.train.attack_cat == P, "meta_src_ip"], T.loc[T.attack_cat == P, "meta_src_ip"]]))
    p_window = (ts[T.attack_cat == P].min(), ts[T.attack_cat == P].max())
    sets = {"E1 FP (Normal->Portscan)": (y == ix[N]) & (yp == ix[P]), "E1 ref: correct Normal": (y == ix[N]) & (yp == ix[N]), "E1 ref: correct Portscan": (y == ix[P]) & (yp == ix[P]),
            "E2 FN (Slowhttptest->Normal)": (y == ix[SH]) & (yp == ix[N]), "E2 ref: correct Slowhttptest": (y == ix[SH]) & (yp == ix[SH]),
            "E3a Slowloris->Slowhttptest": (y == ix[SL]) & (yp == ix[SH]), "E3a ref: correct Slowloris": (y == ix[SL]) & (yp == ix[SL]),
            "E3b Slowhttptest->Slowloris": (y == ix[SH]) & (yp == ix[SL])}
    rows, tops = [], {}
    for name, m in sets.items():
        sub = T[m]
        t = ts[m]
        ip_counts = sub.meta_src_ip.value_counts()
        port_counts = sub.dst_port.value_counts()
        rows.append({"group": name, "n_flows": int(m.sum()), "unique_src_ips": int(ip_counts.size), "top1_src_ip_share": float(ip_counts.iloc[0] / m.sum()), "top5_src_ip_share": float(ip_counts.iloc[:5].sum() / m.sum()),
                     "share_src_ip_is_a_Portscan_attacker": float(sub.meta_src_ip.isin(attackers).mean()), "share_inside_the_Portscan_test_time_window": float(((t >= p_window[0]) & (t <= p_window[1])).mean()),
                     "share_attempted_marker": float(sub.meta_attempted.mean()), "top3_dst_ports": "; ".join(f"{int(k)}:{v / m.sum():.2f}" for k, v in port_counts.iloc[:3].items()),
                     "time_first": str(t.min()), "time_median": str(t.median()), "time_last": str(t.max())})
        tops[name] = pd.DataFrame({"src_ip": ip_counts.index[:15], "flows": ip_counts.iloc[:15].to_numpy(), "share": ip_counts.iloc[:15].to_numpy() / m.sum()})
    return pd.DataFrame(rows), tops


# ------------------------------------------------------------------ nearest-neighbour label ambiguity
def knn_ambiguity(d: Data) -> pd.DataFrame:
    feats = d.ranking
    scaler = StandardScaler().fit(d.train[feats].fillna(0.0).to_numpy(dtype=np.float32))
    Xtr = scaler.transform(d.train[feats].fillna(0.0).to_numpy(dtype=np.float32)).astype(np.float32)
    labels = d.train.attack_cat.to_numpy()
    attempted = d.train.meta_attempted.to_numpy()
    nn = NearestNeighbors(n_neighbors=10, algorithm="brute", n_jobs=-1).fit(Xtr)
    Xte = scaler.transform(d.test[feats].fillna(0.0).to_numpy(dtype=np.float32)).astype(np.float32)
    y, yp = d.y("A58", 42)
    ix = d.idx
    groups = {"E1 FP Normal->Portscan": ((y == ix[N]) & (yp == ix[P]), N, P), "ref: correct Normal": ((y == ix[N]) & (yp == ix[N]), N, N), "ref: correct Portscan": ((y == ix[P]) & (yp == ix[P]), P, P),
              "E2 FN Slowhttptest->Normal": ((y == ix[SH]) & (yp == ix[N]), SH, N), "ref: correct Slowhttptest": ((y == ix[SH]) & (yp == ix[SH]), SH, SH),
              "E3a Slowloris->Slowhttptest": ((y == ix[SL]) & (yp == ix[SH]), SL, SH), "ref: correct Slowloris": ((y == ix[SL]) & (yp == ix[SL]), SL, SL),
              "E3b Slowhttptest->Slowloris": ((y == ix[SH]) & (yp == ix[SL]), SH, SL)}
    rows = []
    for name, (mask, true, pred) in groups.items():
        q = sample(mask, 1500)
        dist, nb = nn.kneighbors(Xte[q])
        lab = labels[nb]
        att = attempted[nb]
        maj = np.array([pd.Series(r).mode().iloc[0] for r in lab])
        rows.append({"group": name, "true_label": true, "model_predicted_label": pred, "n_flows_queried": len(q), "median_distance_to_nearest_train_flow": float(np.median(dist[:, 0])),
                     "share_neighbours_with_true_label": float((lab == true).mean()), "share_neighbours_with_predicted_label": float((lab == pred).mean()) if pred != true else float("nan"),
                     "share_neighbours_labelled_Normal": float((lab == N).mean()), "share_neighbours_that_are_Attempted_flows": float(att.mean()),
                     "share_flows_where_majority_neighbour_label_equals_true": float((maj == true).mean()), "share_flows_where_majority_neighbour_label_equals_model_prediction": float((maj == pred).mean()) if pred != true else float("nan"),
                     "share_with_a_near_identical_train_flow_(distance<0.01)": float((dist[:, 0] < 0.01).mean()),
                     "share_near_identical_train_flow_has_a_different_label_than_true": float(((dist[:, 0] < 0.01) & (lab[:, 0] != true)).mean())})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ imbalance and time windows
def imbalance(d: Data) -> tuple[pd.DataFrame, pd.DataFrame]:
    n_train = d.train.attack_cat.value_counts()
    n_test = d.test.attack_cat.value_counts()
    K, total = len(d.classes), int(n_train.sum())
    rows = []
    w = {c: (total / (K * n_train[c])) ** 0.5 for c in d.classes}           # class_weight_power 0.5, as in the baseline
    tw = sum(n_train[c] * w[c] for c in d.classes)
    for c in d.classes:
        rows.append({"class": c, "train_flows": int(n_train[c]), "test_flows": int(n_test[c]), "train_share": n_train[c] / total, "test_share": n_test[c] / n_test.sum(), "sample_weight_each": w[c],
                     "share_of_total_training_weight": n_train[c] * w[c] / tw})
    wins = []
    for c in d.classes:
        tr = pd.to_datetime(d.train.loc[d.train.attack_cat == c, "meta_timestamp"])
        te = pd.to_datetime(d.test.loc[d.test.attack_cat == c, "meta_timestamp"])
        wins.append({"class": c, "train_first": str(tr.min()), "train_last": str(tr.max()), "test_first": str(te.min()), "test_last": str(te.max()),
                     "train_span_minutes": (tr.max() - tr.min()).total_seconds() / 60, "test_span_minutes": (te.max() - te.min()).total_seconds() / 60})
    return pd.DataFrame(rows), pd.DataFrame(wins)


def main() -> None:
    DIAG.mkdir(parents=True, exist_ok=True)
    d = Data()
    inv = inventory(d)
    inv.to_csv(DIAG / "error_inventory.csv", index=False)
    pers, flows = persistence(d)
    pers.to_csv(DIAG / "persistence.csv", index=False)
    flows.to_csv(DIAG / "misclassified_flows_A58.csv", index=False)
    summ, trade = probabilities(d)
    summ.to_csv(DIAG / "probability_summary.csv", index=False)
    trade.to_csv(DIAG / "threshold_tradeoff_diagnostic_test_view.csv", index=False)
    fe = feature_effects(d)
    for typ, df in fe.items():
        df.to_csv(DIAG / f"feature_effects_{typ.split()[0] if typ != 'slow_pair' else 'slow_pair'}.csv", index=False)
    md, tops = metadata(d)
    md.to_csv(DIAG / "metadata_summary.csv", index=False)
    pd.concat([df.assign(group=name) for name, df in tops.items()], ignore_index=True).to_csv(DIAG / "top_src_ips.csv", index=False)
    kn = knn_ambiguity(d)
    kn.to_csv(DIAG / "knn_ambiguity.csv", index=False)
    imb, wins = imbalance(d)
    imb.to_csv(DIAG / "imbalance.csv", index=False)
    wins.to_csv(DIAG / "class_time_windows.csv", index=False)
    write_diagnosis(inv, pers, summ, trade, fe, md, kn, imb, wins)
    print("diagnosis written to", DIAG)


def md_table(df: pd.DataFrame, cols=None, fmt="{:.4g}") -> str:
    cols = cols or list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(fmt.format(r[c]) if isinstance(r[c], (float, np.floating)) else str(r[c]) for c in cols) + " |")
    return "\n".join(lines)


def write_diagnosis(inv, pers, summ, trade, fe, md, kn, imb, wins) -> None:
    out = ["# Error analysis: diagnosis numbers", "", "Generated by `scripts/error_analysis_report.py` from the refitted pilot models (arm A; A58 = 58 features, A20 = 20 features; seeds 42-46). Test labels are never modified.", ""]
    mean_inv = inv.groupby(["config", "error"]).agg(n_wrong=("n_wrong", "mean"), n_true_class=("n_true_class", "first"), rate=("rate", "mean"), rate_std=("rate", "std")).reset_index()
    out += ["## 1. Error inventory (mean over 5 seeds)", "", md_table(mean_inv), ""]
    out += ["## 2. Are the same flows misclassified in every seed? (A58)", "", md_table(pers), ""]
    out += ["## 3. Probabilities of the wrong predictions (A58, pooled over seeds)", "", md_table(summ), "", "Diagnostic view of the test set (a hint at whether thresholds could help); not used to choose any fix.", "",
            md_table(trade[trade.error.isin(["E1 Normal->Portscan", "E3a Slowloris->Slowhttptest"])]), ""]
    for typ, df in fe.items():
        out += [f"## 4. Feature effects: {typ}", "", md_table(df.head(10)), ""]
    out += ["## 5. Metadata of the error flows (A58 seed 42)", "", md_table(md), ""]
    out += ["## 6. Nearest-neighbour label ambiguity (nearest 10 training flows, standardised features)", "", md_table(kn), ""]
    out += ["## 7. Class imbalance and effective training weights (class_weight_power 0.5)", "", md_table(imb), "", "## 8. Time windows of the classes", "", md_table(wins), ""]
    (DIAG / "DIAGNOSIS.md").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    main()
