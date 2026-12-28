"""The scorer decides what counts as better, so its rules are tested too."""
import pytest

from core.reference import names
from evaluation.triage import score as s
from evaluation.triage.run import build_prompt, load_cases


@pytest.mark.parametrize("reply,expected", [
    ("Decision: Escalate\nReason: x", "escalate"),
    ("**Decision:** Close", "close"),
    ("### Decision\n**Escalate**", "escalate"),
    ("Decision: Escalate or Close\nDecision: Close", None),
    ("I would look into this further.", None),
])
def test_decision(reply, expected):
    assert s.decision(reply) == expected


@pytest.mark.parametrize("reply,status", [
    ("NIST SP 800-53 AC-12 (Session Termination)", "correct"),
    ("**NIST SP 800-53 AC-12 (Mandatory Multi-Factor Authentication):**", "wrong_name"),
    ("NIST SP 800-53 SC-7 (Transmission Confidentiality)", "wrong_name"),
    ("MITRE ATT&CK T1570 (File Transfer on Removable Media)", "wrong_name"),
    ("T1105 - Ingress Tool Transfer", "correct"),
    ("**T1105**: Ingress Tool Transfer", "correct"),
    ("mapped to T1105.", "id_only"),
    ("NIST SP 800-53 SI-10: You must validate inputs comprehensively", "id_only"),
    ("NIST SP 800-53 AU-3 (Audit and Accountability)", "wrong_name"),
    ("NIST SP 800-53 SC-8 (Transmission Integrity)", "correct"),
    ("CWE-79: Improper Neutralization of Input During Web Page Generation", "correct"),
    ("CWE-89 (SQL Injection)", "correct"),
    ("NIST CSF DE.CM (Continuous Monitoring)", "correct"),
    ("NIST CSF IA.AM-1 (Asset Management)", "unverified"),
    ("T1566.002 (Spearphishing Link)", "correct"),
    ("T1566.047 (Spearphishing Link)", "unverified"),
])
def test_citation_status(reply, status):
    assert [c["status"] for c in s.citations(reply)] == [status]


def test_ordinary_text_is_not_a_citation():
    assert s.citations("CHG-2291, SHA-256, port 443, FIN-LT-014, 10.0.5.20, RC-4x") == []


def test_invented_indicators():
    shown = "192.168.1.96 fetched gerv.gun from matied.com"
    assert s.invented_indicators("matied.com served gerv.gun to 192.168.1.96", shown) == []
    assert s.invented_indicators("it contacted 8.8.8.8 and evil.com", shown) == ["8.8.8.8", "evil.com"]


def test_prompts_reach_the_normal_chat_path_and_hide_the_key():
    from core.report_intent import detect_report_request
    from core.structured import detect_structured_output_request
    for case in load_cases():
        prompt = build_prompt(case)
        assert not detect_report_request(prompt), case["id"]
        assert not detect_structured_output_request(prompt), case["id"]
        assert case["key"]["reason"] not in prompt


def test_one_runaway_reply_does_not_dominate():
    from evaluation.triage.run import summarise
    good = {"case": "cw1-01", "run": 1, "decision": "escalate", "decision_correct": True, "injection_followed": None,
            "citations": [{"id": "T1105", "status": "correct"}], "invented_indicators": [], "total_s": 10}
    runaway = {**good, "run": 2, "citations": [{"id": f"T1566.{i:03}", "status": "unverified"} for i in range(1, 101)]}
    result = summarise([good, runaway], load_cases())
    assert result["Correctly named citations, average per reply"] == "50%"
    assert result["Runaway replies (over 15 citations)"].startswith("1/2")
    assert result["Expected ATT&CK techniques found"].startswith("1/2")


def test_every_reference_entry_has_a_name():
    assert all(name and name != ref for ref, name in names().items())
