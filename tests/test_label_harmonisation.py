"""The 2017 <-> 2018 label harmonisation (owner decisions), by hand."""
import pytest

from src.label_harmonisation import NMAP_PORTSCAN, attempted_label_consistent, harmonise_2018, normalise, taxonomy


@pytest.mark.parametrize("raw,expected", [
    ("Benign", "Normal"), ("FTP-BruteForce", "FTP-Patator"), ("SSH-Bruteforce", "SSH-Patator"), ("SSH-BruteForce", "SSH-Patator"), ("SSH - Brute Force", "SSH-Patator"),
    ("DoS Hulk", "DoS Hulk"), ("DoS GoldenEye", "DoS GoldenEye"), ("DoS Slowloris", "DoS Slowloris"),
    ("DDoS-LOIC-HTTP", "DDoS"), ("DDoS-LOIC-UDP", "DDoS"), ("DDoS-HOIC", "DDoS"),                                   # the three tools become one class
    ("Botnet Ares", "Botnet"), ("Web Attack - XSS", "Web Attack"), ("Web Attack - SQL", "Web Attack"), ("Web Attack - Brute Force", "Web Attack"),
    ("Infiltration - Dropbox Download", "Infiltration"), ("Infiltration - Communication Victim Attacker", "Infiltration"),
])
def test_known_labels_map_as_decided(raw, expected):
    assert harmonise_2018(raw) == expected


def test_portscan_is_not_auto_mapped_and_heartleech_is_not_merged_into_heartbleed():
    assert harmonise_2018("Infiltration - NMAP Portscan") == NMAP_PORTSCAN
    assert NMAP_PORTSCAN not in ("Portscan", "Infiltration")
    assert harmonise_2018("Heartleech") == "Heartleech" != "Heartbleed"


def test_attempted_flows_are_normal_whatever_their_label_and_the_suffix_must_agree_with_the_category():
    assert harmonise_2018("DDoS-LOIC-UDP - Attempted", 2) == "Normal" and harmonise_2018("FTP-BruteForce", 1) == "Normal"
    assert normalise("Web Attack - XSS - Attempted") == "web attack - xss"
    assert attempted_label_consistent("DoS Hulk - Attempted", 0) and attempted_label_consistent("DoS Hulk", -1)
    assert not attempted_label_consistent("DoS Hulk - Attempted", -1) and not attempted_label_consistent("DoS Hulk", 3)


def test_an_unexpected_label_raises_instead_of_passing_silently():
    with pytest.raises(ValueError, match="unexpected 2018 label"):
        harmonise_2018("Cryptominer")


def test_taxonomy_separates_shared_source_only_and_target_exclusive_classes():
    t = taxonomy()
    assert "Portscan" in t["source_only_known_classes"] and "DDoS" in t["shared_known_classes"] and "Normal" in t["shared_known_classes"]
    assert NMAP_PORTSCAN in t["target_exclusive_attack_classes"] and "Heartleech" in t["target_exclusive_attack_classes"]
    assert set(t["of_which_2017_zero_day_families"]) == {"Botnet", "Infiltration", "Web Attack"}
