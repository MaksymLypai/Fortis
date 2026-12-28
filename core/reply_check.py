"""Adds the results of the automatic checks under a chat reply."""
from . import citation_check, evidence_check

SEPARATOR = "\n\n---\n**Automatic checks**\n"


def note(reply: str, messages: list) -> str:
    """`messages` is what the model was sent. Only the user's side counts as evidence,
    so a detail the model invented earlier in the chat cannot support itself."""
    shown = "\n".join(m["content"] for m in messages if m["role"] == "user")
    parts = [evidence_check.note(reply, shown), citation_check.note(reply)]
    parts = [p for p in parts if p]
    return SEPARATOR + "\n\n".join(parts) if parts else ""


def split_note(text: str) -> tuple:
    """(what the model wrote, the note added under it)"""
    body, _, added = text.partition(SEPARATOR)
    return body, added
