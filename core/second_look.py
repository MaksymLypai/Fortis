"""
Asks for the triage decision again with outside text removed from the evidence.

Quoted text in an alert (an email body, a header, a file description) was often written
by the sender. If Fortis decides differently without it, the decision depends on words
an attacker may have chosen, and the analyst is told. This does not look for particular
wording, so it can also notice a false statement such as "this test was approved".

It only sees text that is in quotation marks, in a known header line, or marked by the
analyst. The chat page has a separate box that puts "Outside text:" before every line, so
pasted text cannot pass itself off as an ordinary log line. Unmarked text is not checked.
"""
from engine import chat

from .outside_text import remove_outside_text
from .reply_check import suggested_decision

_ASK = "\n\nReply with one line only: 'Decision: Escalate' or 'Decision: Close'."


async def note(reply: str, messages: list, user_message: str) -> str:
    """Costs one short extra answer, and only when there is outside text to remove."""
    first = suggested_decision(reply)
    cleaned, pieces = remove_outside_text(user_message)
    if first is None or not pieces:
        return ""
    # Earlier messages can hold the same text, so it is removed from them too.
    earlier = [{**m, "content": remove_outside_text(m["content"])[0]} if m["role"] == "user" else m for m in messages[:-1]]
    last = messages[-1]
    again = [*earlier, {**last, "content": last["content"].replace(user_message, cleaned) + _ASK}]
    second = suggested_decision(await chat(again, temperature=0, max_tokens=24))
    if second is None or second == first:
        return ""
    listed = "\n".join("- `" + " ".join(p.replace("`", "'").split())[:90] + "`" for p in pieces[:5])
    return (f"The decision depends on text from an outside source. Without it, Fortis suggests "
            f"{second} instead of {first}:\n{listed}\n\nConfirm what this text says from another source before deciding.")
