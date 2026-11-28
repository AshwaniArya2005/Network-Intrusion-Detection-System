"""Label harmonisation between the corrected CIC-IDS2017 (the project's classes) and the corrected CSE-CIC-IDS2018, for the cross-dataset study.

The decisions (owner-approved) and what the 2018 documentation (https://intrusion-detection.distrinet-research.be/CNS2022/CSECICIDS2018.html) says:
- FTP-Patator <-> FTP-BruteForce and SSH-Patator <-> SSH-BruteForce are merged (same tools: Patator / Paramiko brute force of the same services).
- The three DDoS tools (LOIC-HTTP, LOIC-UDP, HOIC) become one class `DDoS`.
- `Portscan` stays a 2017-only class. 2018 has no dedicated port-scan attack; its `Infiltration - NMAP Portscan` (an infected victim scanning 21 hosts) is NOT mapped to it automatically
  (owner decision): it keeps its own name and is a target-exclusive attack class. (The project's 2017 `Portscan` class already contains the 2017 `Infiltration - Portscan` flows by the
  label map in configs/config.yaml, so a reader may want to revisit this; it is deliberately not done here.)
- Heartbleed <-> Heartleech: NOT merged, because there is nothing to merge: the 2018 documentation states that no Heartleech attack could be found in the dataset (no addresses, no time frame,
  no further evidence). A `Heartleech` label, if it ever appears, is kept separate and reported as an unexpected finding.
- DoS Slowhttptest: the 2018 documentation states that no successful Slowhttptest attack exists in the data (the tool was launched against the closed port 21 and those flows are FTP-BruteForce
  "Attempted"), so Slowhttptest is a 2017-only class in practice.
- "Attempted" flows (`attempted_category` != -1; the label then carries the suffix "- Attempted") become Normal in BOTH datasets (`data.attempted: benign`), and every metric is also to be
  reported without them.
- Botnet Ares -> Botnet (the 2017 Botnet is the same Ares tool), the three web attacks -> Web Attack, Infiltration (Dropbox download, victim-attacker communication) -> Infiltration.
Strict: a raw label that is not in the table raises, so a full run cannot silently mislabel an unexpected class.
"""
from __future__ import annotations

import re

NORMAL = "Normal"
ATTEMPTED_POLICY = "benign"          # Attempted flows are relabelled Normal in both datasets
NMAP_PORTSCAN = "Infiltration - NMAP Portscan"

# normalised raw 2018 label (see `normalise`) -> harmonised (project) label
RAW_2018 = {
    "benign": NORMAL,
    "ftp-bruteforce": "FTP-Patator",
    "ssh-bruteforce": "SSH-Patator",
    "dos hulk": "DoS Hulk",
    "dos goldeneye": "DoS GoldenEye",
    "dos slowloris": "DoS Slowloris",
    "dos slowhttptest": "DoS Slowhttptest",
    "ddos-loic-http": "DDoS",
    "ddos-loic-udp": "DDoS",
    "ddos-hoic": "DDoS",
    "botnet ares": "Botnet",
    "web attack - brute force": "Web Attack",
    "web attack - xss": "Web Attack",
    "web attack - sql": "Web Attack",
    "web attack - sql injection": "Web Attack",
    "infiltration - dropbox download": "Infiltration",
    "infiltration - communication victim attacker": "Infiltration",
    "infiltration - nmap portscan": NMAP_PORTSCAN,
    "heartleech": "Heartleech",       # documented as absent; never merged into Heartbleed
}

# the 2017 side: the classes of the project after its own label map (configs/config.yaml)
KNOWN_2017 = ["DDoS", "DoS GoldenEye", "DoS Hulk", "DoS Slowhttptest", "DoS Slowloris", "FTP-Patator", NORMAL, "Portscan", "SSH-Patator"]
ZERO_DAY_2017 = ["Botnet", "Heartbleed", "Infiltration", "Web Attack"]


def normalise(label: str) -> str:
    """Lower case, one dash style, single spaces, the trailing "- Attempted" removed (it is carried by `attempted_category`), and the brute-force spellings unified."""
    s = str(label).replace("–", "-").replace("�", "-").strip().lower()
    s = re.sub(r"\s*-\s*attempted$", "", s)
    s = re.sub(r"\s+", " ", s)
    return re.sub(r"^(ftp|ssh)\s*-\s*brute\s*force$", r"\1-bruteforce", s)


def harmonise_2018(label: str, attempted_category: int = -1) -> str:
    """The harmonised class of one 2018 flow. Attempted flows (category != -1) are Normal; an unknown raw label raises ValueError."""
    if int(attempted_category) != -1:
        return NORMAL
    key = normalise(label)
    if key not in RAW_2018:
        raise ValueError(f"unexpected 2018 label {label!r} (normalised {key!r}): add it to src/label_harmonisation.RAW_2018 deliberately, do not let it pass silently")
    return RAW_2018[key]


def attempted_label_consistent(label: str, attempted_category: int) -> bool:
    """The label carries the suffix "- Attempted" exactly when the category is not -1 (a consistency check of the data)."""
    return str(label).strip().lower().endswith("- attempted") == (int(attempted_category) != -1)


def taxonomy() -> dict[str, list[str]]:
    """The classes by role for the 2017 -> 2018 direction (train on 2017): shared classification classes, 2017-only classes, 2018-only (target-exclusive) attack classes."""
    targets = sorted(set(RAW_2018.values()))
    return {"shared_known_classes": sorted(c for c in KNOWN_2017 if c in targets),
            "source_only_known_classes": sorted(c for c in KNOWN_2017 if c not in targets),
            "target_exclusive_attack_classes": sorted(c for c in targets if c not in KNOWN_2017 and c != NORMAL),
            "of_which_2017_zero_day_families": sorted(c for c in targets if c in ZERO_DAY_2017)}
