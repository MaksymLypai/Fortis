"""
Finds addresses, sites, files, hashes, CVEs and large numbers that a reply mentions
but the analyst never supplied. Small models misread details: one reply turned
matied.com into mattied.com, and a 307,712-byte file into 712 KB.
"""
import re

INDICATOR = re.compile(
    r"\b(?:\d{1,3}\.){3}\d{1,3}\b|\bCVE-\d{4}-\d{4,}\b|\b[a-f0-9]{32,64}\b"
    r"|\b[\w-]+(?:\.[\w-]+)*\.(?:com|net|org|test|ru|jp|nl|at|io|exe|dll|php|js|bin|gun|ps1|bat|zip)\b", re.I)
_NOT_INDICATORS = {"asp.net", "node.js"}
_SIZE = re.compile(r"(?<![\w.,-])(\d[\d,]*(?:\.\d+)?)[ -]?(bytes?|[KMGT]i?B)\b", re.I)
_UNIT = {"b": 0, "k": 1, "m": 2, "g": 3, "t": 4}
_NUMBER = re.compile(r"(?<![\w.,/:-])(\d{1,3}(?:,\d{3})+|\d{3,})(?![\w/:-]|[.,]\d)")
# Numbers that belong to a standard, a port, a year or an ordinary web status code.
_NAMED_NUMBER = re.compile(
    r"(?:\b(?:SP|ISO|IEC|ISO/IEC|port|ports|Event ID|RFC|Article|Art\.|Req)\s*[:#]?\s*)\d[\d,]*"
    r"|\b(?:19|20)\d\d\b|\b(?:200|201|204|301|302|304|400|401|403|404|500|502|503)\b", re.I)


def invented_indicators(reply: str, shown: str) -> list:
    shown = shown.lower()
    return sorted({m.lower() for m in INDICATOR.findall(reply)
                   if m.lower() not in shown and m.lower() not in _NOT_INDICATORS
                   and not m.lower().endswith("mitre.org")})


def _bytes(number: str, unit: str, base: int) -> float:
    return float(number.replace(",", "")) * base ** _UNIT[unit[0].lower()]


def unsupported_numbers(reply: str, shown: str) -> list:
    """Sizes and numbers of 100 or more that do not match anything supplied.
    Sizes may be rounded: 307,712 bytes can be written as 308 KB or 300 KB."""
    found = []
    supplied = [_bytes(n, u, b) for n, u in _SIZE.findall(shown) for b in (1000, 1024)]
    for number, unit in _SIZE.findall(reply):
        if not any(abs(_bytes(number, unit, b) - s) <= 0.05 * s for b in (1000, 1024) for s in supplied):
            found.append(f"{number} {unit}")
    plain = {n.replace(",", "") for n in re.findall(r"\d[\d,]*", shown)}
    text = INDICATOR.sub(" ", _SIZE.sub(" ", _NAMED_NUMBER.sub(" ", reply)))
    found += [n for n in _NUMBER.findall(text) if n.replace(",", "") not in plain]
    return list(dict.fromkeys(found))


def note(reply: str, shown: str) -> str:
    """Only checks replies about supplied evidence. A general question has nothing
    to compare with, so an example address in the answer is not a mistake."""
    if not INDICATOR.search(shown):
        return ""
    found = invented_indicators(reply, shown) + unsupported_numbers(reply, shown)
    if not found:
        return ""
    listed = ", ".join(f"`{f}`" for f in found[:8]) + (f" and {len(found) - 8} more" if len(found) > 8 else "")
    return f"Not found in the evidence you supplied: {listed}. Check before using."
