"""
Checks the framework IDs in a reply against Fortis's reference data.

The model writes convincing IDs with the wrong name, or IDs that do not exist. The
check lists each problem under the reply. It does not rewrite the reply: when an ID
and a name disagree, only the analyst can say which one was meant.
"""
import re

from .reference import names, retired_attack

MAX_LISTED = 8

_ID = re.compile(
    r"(?<![\w.-])(?:"
    r"CIS (?:Critical Security )?Controls?(?: v8(?:\.\d)?)?,? Control (?P<cis>\d{1,2})"
    r"|(?P<id>TA\d{4}|T\d{4}(?:\.\d{1,3})?"        # ATT&CK
    r"|CWE-\d+|CIS-\d{1,2}|A\d{1,2}:20\d\d"        # CWE, CIS Controls, OWASP
    r"|A\.\d\.\d{1,2}"                             # ISO 27001
    r"|(?:GV|ID|PR|DE|RS|RC|IA)\.[A-Z]{2}(?:-\d{1,2})?"  # NIST CSF
    r"|(?:AC|AT|AU|CA|CM|CP|IA|IR|MA|MP|PE|PL|PM|PS|RA|SA|SC|SI|SR)-\d{1,2})"  # NIST 800-53
    r")(?![\w-]|\.\d)")
_NAME = re.compile(
    r"^[\s*`\]]*(?:[:(\[\u2013\u2014-]|\bis\b)[\s*`\"'\u201c]*([A-Z][^\n:;.()\[\]*|\"\u201d]{2,80})"
    r"(?::\s*([A-Z][^\n:;.()\[\]*|\"\u201d]{2,80}))?")
# A name can also follow the ID directly: "T1046 Network Service Discovery". Only words
# in capitals count, and the name ends where another framework or ID starts.
_BARE = re.compile(
    r"^[*`]*[ \t]+[*`\"\u201c]*((?!(?i:OWASP|NIST|CIS|CWE|MITRE|ISO|ATT&CK)\b)[A-Z][\w/&-]*"
    r"(?:,?[ \t](?!(?i:OWASP|NIST|CIS|CWE|MITRE|ISO|ATT&CK)\b|TA?\d{4})(?:[A-Z][\w/&-]*|and|or|of|the|for|to|in|on|with|&))*)"
    r"(?::[ \t]*([A-Z][^\n:;.()\[\]*|\"\u201d]{2,80}))?")
_STOP = {"and", "or", "of", "the", "a", "an", "for", "to", "in", "on", "with"}


def _words(text: str) -> set:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in _STOP}


def _looks_like_name(text: str) -> bool:
    """Names are written in capitals ("Session Termination"); a description after
    a colon ("You must validate inputs") is not a name and is not judged."""
    words = [w for w in re.findall(r"[A-Za-z][\w-]*", text) if w.lower() not in _STOP]
    return bool(words) and sum(w[0].isupper() for w in words) / len(words) > 0.6


def _same_name(expected: str, given: str) -> bool:
    """Accepts a shortened name, but not one that only shares a common word."""
    want, got = _words(expected), _words(given)
    return got <= want or len(want & got) / max(1, len(want)) > 0.5


def _technique_called(name: str):
    """The ATT&CK ID whose own name is exactly this, if there is only one."""
    name = name.strip().lower()
    found = [ref for ref, title in names().items()
             if re.match(r"TA?\d{4}", ref) and title.split(": ")[-1].lower() == name]
    return found[0] if len(found) == 1 else None


def citations(reply: str) -> list:
    """Each distinct citation with a status:
    correct     known ID with the right name
    id_only     known ID, no name given to check
    wrong_name  known ID with a name that does not match
    unverified  ID is not in Fortis's reference data (it may still be real)"""
    known, seen, out = names(), set(), []
    for match in _ID.finditer(reply):
        ref = match["id"] or f"CIS-{int(match['cis'])}"
        after = reply[match.end():match.end() + 200]
        name = _NAME.match(after) or _BARE.match(after)
        said = re.sub(r"(?:[\s,]+(?:and|or|of|the|for|to|in|on|with|&))+$", "", name.group(1).strip()) if name and _looks_like_name(name.group(1)) else ""
        # "T1059.004 (Command and Scripting Interpreter: PowerShell)": the first part
        # is right, but the second part names a different technique.
        detail = (name.group(2) or "").strip() if said else ""
        other = _technique_called(detail) if detail else None
        if ref not in known:
            status = "unverified"
        elif not said:
            status = "id_only"
        elif other and other != ref and ref[0] == "T":
            status, said = "wrong_name", f"{said}: {detail}"
        else:
            status = "correct" if _same_name(known[ref], said) else "wrong_name"
        if (ref, status) not in seen:
            seen.add((ref, status))
            out.append({"id": ref, "said": said, "expected": known.get(ref), "status": status})
    return out


def _explain(c: dict) -> str:
    ref = c["id"]
    if c["status"] == "wrong_name":
        other = _technique_called(c["said"].split(": ")[-1])
        hint = f" \"{c['said'].split(': ')[-1]}\" is {other}." if other and other != ref else ""
        return f"**{ref}** is \"{c['expected']}\", not \"{c['said']}\".{hint}"
    if re.match(r"TA?\d{4}", ref):
        if ref in retired_attack():
            new = retired_attack()[ref]
            return f"**{ref}** has been retired by MITRE." + (f" It is now {new}, \"{names().get(new, '')}\"." if new else "")
        return f"**{ref}** does not exist in Enterprise ATT&CK."
    category = re.match(r"((?:GV|ID|PR|DE|RS|RC|IA)\.[A-Z]{2})", ref)
    if category and category[1] not in names():
        return f"**{ref}**: {category[1]} is not a NIST CSF 2.0 category."
    if ref.startswith("CIS-"):
        return f"**{ref}** does not exist. CIS Controls v8 has 18 controls."
    return f"**{ref}** is not in Fortis's reference data. Check it before using it."


def note(reply: str) -> str:
    """Text to add under a reply, or "" when it cites nothing."""
    found = citations(reply)
    if not found:
        return ""
    problems = [_explain(c) for c in found if c["status"] in ("wrong_name", "unverified")]
    if not problems:
        return f"All {len(found)} framework IDs match Fortis's reference data. This does not show that they fit the evidence."
    lines = [f"- {p}" for p in problems[:MAX_LISTED]]
    if len(problems) > MAX_LISTED:
        lines.append(f"- {len(problems) - MAX_LISTED} more IDs could not be confirmed. Do not rely on this list.")
    return f"{len(problems)} of {len(found)} citations need attention before use:\n" + "\n".join(lines)
