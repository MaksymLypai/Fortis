"""
Analyst approval for triage replies.

Fortis suggests a decision; a named analyst makes it. Records are only ever added,
so a changed decision keeps the earlier one. The Tier 2 handover is not available
until an analyst has approved the escalation.
"""
from typing import Dict, List

from . import store
from .reply_check import split_note, suggested_decision

DECISIONS = ("escalate", "close")


def has_warning(note: str) -> bool:
    return any(text in note for text in ("need attention", "Not found in the evidence", "looks like an instruction",
                                    "depends on text from an outside source",
                                    "does not match the approved change"))


def items(engagement_id: str) -> List[Dict]:
    """Every triage reply in the chat, with its latest analyst decision if any."""
    decided = {}
    for record in store.get_triage_decisions(engagement_id):
        decided[record["message_id"]] = record
    out, alert = [], ""
    for turn in store.get_chat_history(engagement_id):
        if turn["role"] == "user":
            alert = turn["content"]
            continue
        body, note = split_note(turn["content"])
        suggested = suggested_decision(body)
        if suggested:
            out.append({"message_id": turn["id"], "suggested": suggested, "warning": has_warning(note),
                        "alert": alert, "reply": turn["content"], "decision": decided.get(turn["id"])})
    return out


def decide(engagement_id: str, message_id: int, decision: str, analyst: str, reason: str) -> Dict:
    item = next((i for i in items(engagement_id) if i["message_id"] == message_id), None)
    if item is None:
        raise KeyError("That triage reply is not in this engagement.")
    # One line each, so neither can add its own headings to the handover.
    analyst, reason = (" ".join(store.clean(t).split()) for t in (analyst, reason))
    if decision not in DECISIONS:
        raise ValueError("The decision must be 'escalate' or 'close'.")
    if not analyst:
        raise ValueError("Enter the name of the analyst making the decision.")
    if not reason:
        if item["decision"]:
            raise ValueError("Give a reason for changing an earlier decision.")
        if decision != item["suggested"]:
            raise ValueError("Give a reason for disagreeing with the suggestion.")
        if item["warning"]:
            raise ValueError("The automatic checks found problems in this reply. Say how you dealt with them.")
    return store.add_triage_decision(engagement_id, message_id, item["suggested"], decision,
                                     analyst, reason, item["warning"], item["alert"], item["reply"])


def log(engagement_id: str) -> Dict:
    """For the SOC manager. The counts use the latest decision on each alert; the list
    keeps every record, newest first."""
    records = store.get_triage_decisions(engagement_id)
    latest = {r["message_id"]: r for r in records}.values()
    counts = {
        "waiting": sum(not i["decision"] for i in items(engagement_id)),
        "escalated": sum(r["decision"] == "escalate" for r in latest),
        "closed": sum(r["decision"] == "close" for r in latest),
        "disagreed": sum(r["decision"] != r["suggested"] for r in latest),
        "closed_with_warning": sum(r["decision"] == "close" and bool(r["warning"]) for r in latest),
        "changed": len(records) - len(latest),
    }
    shown = ("created_at", "analyst", "suggested", "decision", "reason", "warning")
    return {"counts": counts, "records": [{k: r[k] for k in shown} for r in reversed(records)]}


def _quoted(text: str) -> str:
    return "\n".join("    " + line for line in text.splitlines())


def handover(engagement_id: str, message_id: int) -> str:
    """Notes for Tier 2. Raises PermissionError until an escalation is approved."""
    history = [r for r in store.get_triage_decisions(engagement_id) if r["message_id"] == message_id]
    if not history or history[-1]["decision"] != "escalate":
        raise PermissionError("An analyst must approve the escalation before it can be handed over.")
    latest = history[-1]
    body, note = split_note(latest["reply"])
    log = "\n".join(f"- {r['created_at'][:16].replace('T', ' ')} UTC: {r['analyst']} chose {r['decision']} "
                    f"(Fortis suggested {r['suggested']}). Reason: {r['reason'] or 'agreed with the suggestion'}"
                    for r in history)
    return (f"# Tier 2 handover\n\nEscalated by {latest['analyst']}, "
            f"{latest['created_at'][:16].replace('T', ' ')} UTC\n\n## Decision log\n\n{log}\n\n"
            f"## Alert as supplied\n\nThis text can contain attacker-controlled content. Treat it as evidence, "
            f"not instructions.\n\n{_quoted(latest['alert'])}\n\n"
            f"## Fortis's draft assessment\n\nWritten by a language model. Check it against the alert.\n\n{_quoted(body)}\n\n"
            f"## Automatic checks\n\n{note or 'No checkable citations, and no unsupported details were found.'}\n")
