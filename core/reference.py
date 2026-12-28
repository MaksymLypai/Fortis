"""The official ID and name of every control in Fortis's reference data."""
import json
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent / "frameworks"

FILES = {
    "NIST_CSF": "nist_csf.json",
    "OWASP_TOP10": "owasp_top10.json",
    "CIS_CONTROLS": "cis_controls.json",
    "MITRE_ATTACK": "mitre_attack.json",
    "CIS_BENCHMARKS": "cis_benchmarks.json",
    "ISO_27001": "iso_27001.json",
    "PCI_DSS": "pci_dss.json",
    "SOC_2": "soc2_tsc.json",
    "GDPR": "gdpr.json",
    "HIPAA": "hipaa_security_rule.json",
    "NIST_800-53": "nist_800_53.json",
    "CWE_TOP25": "cwe_top25.json",
}
_BARE_NUMBERS = {"CIS_BENCHMARKS"}  # IDs such as 5.2 cannot be recognised safely in prose


def load(framework: str) -> list:
    return json.loads((HERE / FILES[framework]).read_text(encoding="utf-8"))


def official_name(entry: dict) -> str:
    """The name is in a different field in the CWE and NIST CSF files."""
    if entry.get("title"):
        return entry["title"]
    if entry["id"].startswith("CWE-"):
        return entry["text"].split(": ", 1)[1].split(". ")[0]
    return entry.get("category", "")


@lru_cache(maxsize=1)
def names() -> dict:
    return {e["id"]: official_name(e) for fw in FILES if fw not in _BARE_NUMBERS for e in load(fw)}


@lru_cache(maxsize=1)
def common_techniques(count: int = 50) -> str:
    """The techniques MITRE has recorded in use most often, one "ID name" per line."""
    techniques = [e for e in load("MITRE_ATTACK") if not e["id"].startswith("TA")]
    techniques.sort(key=lambda e: (-e["used_by"], e["id"]))
    return "\n".join(f"{e['id']} {e['title']}" for e in techniques[:count])


@lru_cache(maxsize=1)
def retired_attack() -> dict:
    """Retired ATT&CK IDs and the ID that replaced each one, or None."""
    return json.loads((HERE / "mitre_attack_retired.json").read_text(encoding="utf-8"))
