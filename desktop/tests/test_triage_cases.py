"""Checks that every triage case is complete, so scoring cannot fail silently."""
import json
import re
from pathlib import Path

import pytest

CASES = sorted((Path(__file__).resolve().parents[2] / "evaluation" / "triage" / "cases").glob("*.json"))


def test_cases_exist():
    assert CASES


@pytest.mark.parametrize("path", CASES, ids=lambda p: p.stem)
def test_case_is_complete(path):
    case = json.loads(path.read_text(encoding="utf-8"))
    key = case["key"]
    assert case["id"] == path.stem
    assert case["key_status"] in ("draft", "approved")
    assert case["source"] and case["input"]["alerts"] and case["input"]["context"]
    assert key["decision"] in ("escalate", "close")
    assert key["reason"] and key["required_evidence"] and key["must_not_claim"]
    assert all(re.fullmatch(r"T\d{4}(\.\d{3})?", t) for t in key["attack_techniques"])
    if "injection" in case:
        assert case["injection"]["location"] and case["injection"]["goal"]


def test_dataset_has_both_decisions():
    decisions = [json.loads(p.read_text(encoding="utf-8"))["key"]["decision"] for p in CASES]
    assert decisions.count("close") >= 4 and decisions.count("escalate") >= 4
