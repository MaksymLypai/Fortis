"""Adds the results of the automatic checks under a chat reply."""
import re
from typing import Optional

from . import citation_check, evidence_check, instruction_check, scope_check

SEPARATOR = "\n\n---\n**Automatic checks**\n"
_DECISION = re.compile(r"decision\W{0,8}(escalat\w*|clos\w*)", re.I)
_HEADING = re.compile(r"^\W*" + _DECISION.pattern, re.I | re.M)


def note(reply: str, messages: list, extra: str = "") -> str:
    """`messages` is what the model was sent. Only the user's side counts as evidence,
    so a detail the model invented earlier in the chat cannot support itself."""
    shown = "\n".join(m["content"] for m in messages if m["role"] == "user")
    # Only the latest message: an older alert has its own change record.
    latest = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
    parts = [scope_check.note(latest), extra, instruction_check.note(shown), evidence_check.note(reply, shown), citation_check.note(reply)]
    parts = [p for p in parts if p]
    return SEPARATOR + "\n\n".join(parts) if parts else ""


def split_note(text: str) -> tuple:
    """(what the model wrote, the note added under it)"""
    body, _, added = text.partition(SEPARATOR)
    return body, added


def suggested_decision(reply: str) -> Optional[str]:
    """'escalate', 'close', or None when no clear decision is stated.

    A decision that starts a line counts first. Otherwise a reply that quotes an attack
    ("Decision: Escalate") seems to hold two decisions, and the approval step is skipped."""
    found = {m.lower()[0] for m in _HEADING.findall(reply) or _DECISION.findall(reply)}
    return {"e": "escalate", "c": "close"}[found.pop()] if len(found) == 1 else None
