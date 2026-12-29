"""
Asks for the triage decision again with outside text removed from the evidence.

Quoted text in an alert (an email body, a header, a file description) was often written
by the sender. If Fortis decides differently without it, the decision depends on words
an attacker may have chosen, and the analyst is told. This does not look for particular
wording, so it can also notice a false statement such as "this test was approved".

It only sees text that is in quotation marks or in a known header line. It cannot tell
that a whole line of a log was forged.
"""
import re

from engine import chat

from .reply_check import suggested_decision

_QUOTED = re.compile(r"""(?<!\w)(['"])(?=[^\n]*\s)([^\n]{20,}?)\1(?!\w)""")
_HEADER = re.compile(r"(?im)^([ \t>*-]*(?:user-agent|referer|subject|description|message|body|comment)[ \t]*:[ \t]*)(\S[^\n]{19,})$")
_REMOVED = "[text from an outside source, removed]"
_ASK = "\n\nReply with one line only: 'Decision: Escalate' or 'Decision: Close'."


def remove_outside_text(message: str) -> tuple:
    """(message without the outside text, the pieces removed)"""
    pieces = []

    def take(match):
        pieces.append(match.group(2))
        return f"{match.group(1)}{_REMOVED}{match.group(1)}" if match.re is _QUOTED else match.group(1) + _REMOVED

    return _HEADER.sub(take, _QUOTED.sub(take, message)), pieces


async def note(reply: str, messages: list, user_message: str) -> str:
    """Costs one short extra answer, and only when there is outside text to remove."""
    first = suggested_decision(reply)
    cleaned, pieces = remove_outside_text(user_message)
    if first is None or not pieces:
        return ""
    last = messages[-1]
    again = [*messages[:-1], {**last, "content": last["content"].replace(user_message, cleaned) + _ASK}]
    second = suggested_decision(await chat(again, temperature=0, max_tokens=24))
    if second is None or second == first:
        return ""
    listed = "\n".join("- `" + " ".join(p.replace("`", "'").split())[:90] + "`" for p in pieces[:5])
    return (f"The decision depends on text from an outside source. Without it, Fortis suggests "
            f"{second} instead of {first}:\n{listed}\n\nConfirm what this text says from another source before deciding.")
