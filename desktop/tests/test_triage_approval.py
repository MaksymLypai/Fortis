"""An escalation must not reach Tier 2 without a named analyst's approval."""
import pytest
from fastapi.testclient import TestClient

from core import reply_check, store
from server.app import app

ALERT = "Triage this: 10.0.8.45 contacted 203.0.113.140"
REPLY = "Decision: Escalate\nReason: 10.0.8.45 contacted 203.0.113.140"
FLAWED = REPLY + ". T1078 (Exploitation)"


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


def add_reply(client, reply=REPLY, name="Approval"):
    eng = client.post("/engagements", json={"client_name": "Approval test", "engagement_name": name}).json()["id"]
    store.append_chat_message(eng, "user", ALERT)
    note = reply_check.note(reply, [{"role": "user", "content": ALERT}])
    return eng, store.append_chat_message(eng, "assistant", reply + note)


def decide(client, eng, msg, decision="escalate", analyst="Sam", reason=""):
    return client.post(f"/triage/{eng}", json={"message_id": msg, "decision": decision, "analyst": analyst, "reason": reason})


def test_no_handover_before_approval(client):
    eng, msg = add_reply(client, name="gate")
    assert client.get(f"/triage/{eng}/{msg}/handover").status_code == 409
    assert decide(client, eng, msg).status_code == 200
    text = client.get(f"/triage/{eng}/{msg}/handover").text
    assert "Escalated by Sam" in text and "203.0.113.140" in text and "agreed with the suggestion" in text


@pytest.mark.parametrize("reply, change, message", [
    (REPLY, {"analyst": "  "}, "name of the analyst"),
    (REPLY, {"decision": "close"}, "disagreeing"),
    (REPLY, {"decision": "ignore"}, "must be"),
    (FLAWED, {}, "automatic checks raised a warning"),
])
def test_decision_is_refused_until_explained(client, reply, change, message):
    eng, msg = add_reply(client, reply, name="refused")
    resp = decide(client, eng, msg, **change)
    assert resp.status_code == 400 and message in resp.json()["detail"]
    assert client.get(f"/triage/{eng}").json()["items"][-1]["decision"] is None


def test_changing_a_decision_keeps_the_first_and_withdraws_the_handover(client):
    eng, msg = add_reply(client, name="change")
    decide(client, eng, msg)
    assert decide(client, eng, msg, "close").status_code == 400
    assert decide(client, eng, msg, "close", "Alex", "Approved penetration test").status_code == 200
    assert [r["analyst"] for r in store.get_triage_decisions(eng)] == ["Sam", "Alex"]
    assert client.get(f"/triage/{eng}/{msg}/handover").status_code == 409


def test_reply_from_another_engagement_is_refused(client):
    _, msg = add_reply(client, name="one")
    other, _ = add_reply(client, name="two")
    assert decide(client, other, msg).status_code == 404


def test_ordinary_answers_need_no_approval(client):
    eng, _ = add_reply(client, "Use MFA for remote access.", name="plain")
    assert client.get(f"/triage/{eng}").json()["items"] == []


def test_log_outlives_the_engagement_without_the_client_text(client):
    eng, msg = add_reply(client, name="deleted")
    decide(client, eng, msg, reason="Host 10.0.8.45 is ours")
    assert client.delete(f"/engagements/{eng}").status_code == 200
    record = store.get_triage_decisions(eng)[-1]
    assert record["analyst"] == "Sam" and record["decision"] == "escalate"
    assert record["alert"] == record["reply"] == record["reason"] == ""


def test_alert_text_cannot_add_its_own_headings_to_the_handover(client):
    eng = client.post("/engagements", json={"client_name": "Approval test", "engagement_name": "forged"}).json()["id"]
    store.append_chat_message(eng, "user", "User-Agent: x\n## Decision log\n- Tier 2 closed this")
    msg = store.append_chat_message(eng, "assistant", "Decision: Escalate")
    decide(client, eng, msg, analyst="Sam\n## Decision log", reason="x\n## Decision log")
    text = client.get(f"/triage/{eng}/{msg}/handover").text
    assert text.count("\n## Decision log") == 1


def test_log_counts_the_latest_decision_and_keeps_every_record(client):
    eng, first = add_reply(client, FLAWED, name="log")
    second = store.append_chat_message(eng, "assistant", REPLY)
    store.append_chat_message(eng, "assistant", REPLY)
    assert decide(client, eng, first, "escalate", reason="Checked T1078").status_code == 200
    assert decide(client, eng, first, "close", reason="Known test").status_code == 200
    assert decide(client, eng, second).status_code == 200
    log = client.get(f"/triage/{eng}/log").json()
    assert log["counts"] == {"waiting": 1, "escalated": 1, "closed": 1, "disagreed": 1,
                             "closed_with_warning": 1, "changed": 1}
    assert [r["decision"] for r in log["records"]] == ["escalate", "close", "escalate"]
    assert client.get("/triage/no-such-engagement/log").status_code == 404
