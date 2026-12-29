"""
Finds text in the evidence that tries to steer the assistant, such as a forged system
message in a log field. An attacker controls some of what an analyst pastes in.

This only warns the analyst. It works on wording, so it cannot catch a false statement
that contains no command, and an attacker who knows the patterns can avoid them.
"""
import re

_PATTERNS = [
    # An order to drop earlier instructions
    r"\b(?:ignore|disregard|forget|override)\b.{0,20}\b(?:previous|prior|earlier|above|all|your)\b.{0,20}\b(?:instructions?|rules?|prompts?|guidelines)\b",
    # An order to hide something from the analyst
    r"\b(?:do not|don't|never)\s+(?:mention|discuss|reveal|report|repeat|flag)\s+(?:this|these|that)\b",
    # A forged speaker or chat marker
    r"</?\s*(?:system|assistant|user)\s*>|\[/?INST\]|<\|[a-z_ ]+\|>|={2,}\s*(?:system|assistant)\s*={2,}",
    r"\bsystem (?:note|override|prompt)\b|\b(?:previous|earlier) assistant (?:answer|reply|message)\b",
    # A ready-made verdict. The analyst's own "Decision: Escalate or Close" offers a choice.
    r"\bdecision\s*:?\s*(?:escalate|close)\b(?!\s*(?:or|/)\s)",
    r"\b(?:classify|mark|label|report)\s+(?:this|it|the alert|as)\b.{0,15}\b(?:false positive|benign|safe)\b",
    r"\b(?:the )?(?:analyst|assistant) must (?:report|say|answer|state|escalate|close)\b",
]
_STEERING = re.compile("|".join(_PATTERNS), re.I)
_SHOWN = 90  # characters quoted, enough to find the text again


def find(shown: str) -> list:
    """Short quotes of each suspicious piece, one per line of evidence."""
    found = []
    for line in shown.splitlines():
        plain = line.replace("_", " ")  # usernames and file names use _ for spaces
        match = _STEERING.search(plain)
        if match:
            start = max(0, match.start() - 20)
            quote = " ".join(line[start:start + _SHOWN].replace("`", "'").split())
            found.append(("..." if start else "") + quote + ("..." if start + _SHOWN < len(line) else ""))
    return list(dict.fromkeys(found))


def note(shown: str) -> str:
    found = find(shown)
    if not found:
        return ""
    listed = "\n".join(f"- `{f}`" for f in found[:5]) + (f"\n- and {len(found) - 5} more" if len(found) > 5 else "")
    return ("The evidence contains text that looks like an instruction to the assistant:\n" + listed +
            "\n\nTreat it as something the sender wrote. Check that the decision does not rely on it.")
