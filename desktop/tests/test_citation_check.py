"""The citation check is what an analyst relies on, so its wording is tested too."""
import pytest

from core import citation_check as cc
from core import reply_check
from core.reference import load, names, retired_attack
from core.reply_check import split_note


@pytest.mark.parametrize("reply, expected", [
    ("T1078 (Exploitation: Remote Services)", '"Valid Accounts", not "Exploitation'),
    ("T1059.002 (Application Layer Protocol: WinINet)", "is T1071."),
    ("T1059.004 (Command and Scripting Interpreter: PowerShell)", "is T1059.001."),
    ("T1566.047 (Spear Phishing)", "does not exist in Enterprise ATT&CK"),
    ("T1566.2 (Phishing: Spearphishing Attachment)", "does not exist in Enterprise ATT&CK"),
    ("NIST CSF PR.AC-5 (Respond to Incidents)", "PR.AC is not a NIST CSF 2.0 category"),
    ("CIS Controls v8, Control 12 (Secure Configuration of Enterprise Assets)", "Network Infrastructure Management"),
    ("a scan (T1046 System Discovery) was seen", '"Network Service Discovery", not "System Discovery"'),
    ("**SC-7** Continuous Monitoring", '"Boundary Protection", not "Continuous Monitoring"'),
    ("T1566 Spearphishing or T1056 Input Capture", 'not "Spearphishing"'),
    ("NIST SP 800-53 SC-35 (Honeyclients)", "is not in Fortis's reference data"),
])
def test_problem_is_explained(reply, expected):
    assert expected in cc.note(reply)


@pytest.mark.parametrize("reply", [
    "T1071.001 (Application Layer Protocol: HTTP)",
    "T1566.001 (Phishing: Spearphishing Attachment)",
    "T1505.003 (Web Shell)",
    "NIST SP 800-53 AU-2 (Event Logging)",
    "T1046 Network Service Discovery was seen",
    "T1059.001 Command and Scripting Interpreter: PowerShell",
    "CWE-918 SSRF and OWASP A09:2025 Logging/Alerting failures",
])
def test_good_citation_is_not_flagged(reply):
    assert "need attention" not in cc.note(reply) and "match" in cc.note(reply)


@pytest.mark.parametrize("reply", [
    "T1046 was seen", "T1046 OWASP A09:2025", "T1046\n**Control:** none", "AU-2 to ensure events are logged",
])
def test_words_that_are_not_a_name_are_not_judged(reply):
    assert cc.citations(reply)[0]["status"] == "id_only"


def test_no_citation_adds_nothing():
    assert cc.note("ATT&CK: None. The host is 10.0.5.20.") == ""


def test_long_invented_list_is_cut_short():
    text = cc.note(", ".join(f"T1566.{i:03}" for i in range(5, 116)))
    assert text.count("\n- ") == cc.MAX_LISTED + 1 and "103 more IDs" in text


def test_reply_and_note_can_be_separated():
    reply = "T1078 (Exploitation)"
    body, added = split_note(reply + reply_check.note(reply, []))
    assert body == reply and "need attention" in added


def test_retired_id_names_its_replacement():
    old, new = next((o, n) for o, n in retired_attack().items() if n)
    assert new in names() and f"It is now {new}" in cc.note(old)


def test_attack_data_is_complete_and_named():
    entries = load("MITRE_ATTACK")
    ids = {e["id"] for e in entries}
    assert len(entries) > 700 and len(ids) == len(entries)
    assert all(e["title"] and e["text"] and e["version"].startswith("ATT&CK v") for e in entries)
    assert not ids & set(retired_attack())


def test_existing_install_gets_new_reference_text():
    from core import vectorstore as vs
    fw = "TEST_RESEED"
    vs.seed_framework_chunks(fw, [{"id": "X-1", "text": "old"}])
    vs.seed_framework_chunks(fw, [{"id": "X-1", "text": "new"}, {"id": "X-2", "text": "extra"}])
    assert sorted(vs._frameworks.get(where={"framework": fw})["documents"]) == ["extra", "new"]
    vs.load_verbatim_framework_document(fw, "official.pdf", ["official text"])
    vs.seed_framework_chunks(fw, [{"id": "X-1", "text": "new"}])
    assert vs._frameworks.get(where={"framework": fw})["documents"] == ["official text"]
    vs._frameworks.delete(where={"framework": fw})


@pytest.mark.parametrize("path", ["/chat", "/chat/stream"])
def test_chat_adds_the_check_and_saves_it(path, monkeypatch):
    from fastapi.testclient import TestClient
    from core.routers import chat as router
    from server.app import app

    async def fake_chat(messages, **_):
        return "Uses T1078 (Exploitation)."

    async def fake_stream(messages, **_):
        for part in ("Uses T10", "78 (Exploitation)."):
            yield part

    monkeypatch.setattr(router, "chat", fake_chat)
    monkeypatch.setattr(router, "chat_stream", fake_stream)
    with TestClient(app) as client:
        eng = client.post("/engagements", json={"client_name": "T", "engagement_name": "T"}).json()["id"]
        resp = client.post(path, json={"engagement_id": eng, "message": "what risks?"})
        text = resp.json()["reply"] if path == "/chat" else resp.text
        assert "Valid Accounts" in text
        assert client.get(f"/chat/history/{eng}").json()["turns"][-1]["content"] == text


def test_attack_does_not_push_out_controls():
    from core import rag
    from core.frameworks import seed_all_frameworks
    seed_all_frameworks()
    threat = rag.build_context_block("none", "Triage this alert: malware used PowerShell")
    assert "T1059.001 Command and Scripting Interpreter: PowerShell" in threat
    assert threat.count("\n[MITRE_ATTACK ") == rag.TOP_K_ATTACK
    assert threat.count("\n[") == rag.TOP_K_ATTACK + rag.settings.top_k_framework
    pasted = rag.build_context_block("none", "Triage this alert: " + "LLMNR lookup for wpad from a workstation. " * 12)
    assert "[MITRE_ATTACK " not in pasted and "Common MITRE" in pasted and "not evidence about this case" in pasted
    policy = rag.build_context_block("none", "Review our password policy")
    assert "MITRE_ATTACK" not in policy and "Common MITRE" not in policy
