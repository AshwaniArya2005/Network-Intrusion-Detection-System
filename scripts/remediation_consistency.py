"""Is the remediation advice consistent with the features that actually drove each decision?

    XAI_IDS_CONFIG=configs/phase4.yaml python scripts/remediation_consistency.py [--narratives <xai_audit_58f_narratives.csv>] [--out-dir ...]

Each remediation text in `narrative.suggested_actions` makes a claim about the attack (Hulk floods a web server with requests, Slowloris holds connections open, the Patator tools
cause repeated login failures, DDoS comes from many sources, a scan is reconnaissance ...). The claim should be visible in the features the narrative cites as the reasons for the
decision. DECLARED BEFORE ANY RESULT WAS LOOKED AT (committed first), JUSTIFYING maps every known attack class to the feature families (`shift.feature_groups` of the config) in which the
claim would show up. **This mapping is a domain assumption of the author, not ground truth**: the check measures internal coherence between the advice and the model's reasons, it does not
show that the advice is operationally right.

Per predicted class (audited narratives of known attack classes, not Normal / Unknown): the share of narratives that cite at least one feature of a justifying family ("supported"),
next to the share expected if the same number of features were cited at random from the model's features ("chance", exact hypergeometric). A class is read as coherent when supported
is clearly above chance; a class at or below chance is reported as incoherent: its advice is not backed by its explanations.
"""
from __future__ import annotations

import argparse
import sys
from math import ceil, comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
from scipy.stats import hypergeom

from src.utils.config_loader import load_config, resolve_path
from src.xai.narrative_audit import parse_narrative

JUSTIFYING = {
    "DoS Hulk": ["rate_load", "volume_size"],                       # a flood of unique requests: request / byte rates and volumes
    "DoS GoldenEye": ["rate_load", "timing"],                       # a keep-alive flood: rates and connection timing
    "DoS Slowloris": ["timing"],                                    # half-open connections held open: durations, inter-arrival gaps, idle / active times
    "DoS Slowhttptest": ["timing"],                                 # a slow HTTP attack keeping connections open: the same
    "DDoS": ["rate_load", "volume_size"],                           # a flood: rates and volumes
    "Portscan": ["service_identity", "tcp_flags", "volume_size"],   # reconnaissance: many ports, SYN / RST patterns, tiny flows
    "FTP-Patator": ["service_identity", "volume_size", "tcp_flags"],  # repeated login attempts to one service: port, small repeated exchanges, flag patterns
    "SSH-Patator": ["service_identity", "volume_size", "tcp_flags"],
}


def chance_hit(n_features: int, n_family: int, k: int) -> float:
    """P(at least one of k features drawn without replacement from n_features lies in a family of n_family features)."""
    k = min(k, n_features)
    return 1.0 - comb(n_features - n_family, k) / comb(n_features, k) if k > 0 else 0.0


def chance_majority(n_features: int, n_family: int, k: int) -> float:
    """P(at least ceil(k / 2) of k features drawn at random lie in the family): the chance level of the stricter, exploratory 'majority supported' measure."""
    k = min(k, n_features)
    return float(hypergeom.sf(ceil(k / 2) - 1, n_features, n_family, k)) if k > 0 else 0.0


def consistency(narratives: pd.DataFrame, features: list[str], groups: dict[str, list[str]]) -> pd.DataFrame:
    rows = []
    for cls, families in JUSTIFYING.items():
        family = {f for fam in families for f in groups[fam]} & set(features)
        sub = narratives[(narratives["predicted"] == cls) & (~narratives["is_unknown"])]
        if sub.empty:
            continue
        cited = [[f for f, _, _ in parse_narrative(t, features)["reasons"] if f] for t in sub["narrative"]]
        has = [len(c) > 0 for c in cited]
        supported = [any(f in family for f in c) for c in cited]
        chance = [chance_hit(len(features), len(family), len(c)) for c in cited]
        n_with = max(sum(has), 1)
        # EXPLORATORY, added after the declared measure turned out to saturate (every class 100% supported, chance already 86-96%): the first-cited feature (the top SHAP reason) and
        # a majority of the cited features must lie in a justifying family; the chance levels are exact.
        top1 = [bool(c) and c[0] in family for c in cited]
        major = [bool(c) and sum(f in family for f in c) >= ceil(len(c) / 2) for c in cited]
        rows.append({"top1_supported": sum(top1) / n_with, "top1_chance": len(family) / len(features), "majority_supported": sum(major) / n_with,
                     "majority_chance": sum(chance_majority(len(features), len(family), len(c)) for c, h in zip(cited, has) if h) / n_with,
                     **{"class": cls, "justifying_families": "+".join(families), "features_in_those_families": len(family), "narratives": len(sub), "with_cited_features": sum(has),
                     "supported": sum(supported) / n_with, "chance": sum(c for c, h in zip(chance, has) if h) / n_with,
                     "mean_cited": sum(len(c) for c in cited) / max(len(cited), 1)}})
    out = pd.DataFrame(rows)
    out["lift_over_chance"] = out["supported"] - out["chance"]
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--narratives", default="results/experiments/phase4/metrics/xgboost/xai_audit_58f_narratives.csv")
    ap.add_argument("--out-dir", default="results/experiments/phase4/metrics/xgboost")
    args = ap.parse_args()
    cfg = load_config()
    from pipelines.run_xai_study import reference_features
    features = reference_features(cfg)
    n = pd.read_csv(resolve_path(args.narratives))
    table = consistency(n, features, cfg["shift"]["feature_groups"])
    out = resolve_path(args.out_dir)
    table.to_csv(out / "remediation_consistency_58f.csv", index=False)
    print(table.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
