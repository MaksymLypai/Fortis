"""
Compares an alert with the change record it is explained by: source, target and time.

The model closed every run of a case where an approved scanner hit the wrong server. In
one reply it noticed the address and closed the alert anyway. Addresses and times can be
compared by a program, so they are not left to the model.

It reads "A -> B" in an alert, an approval naming addresses or a time window, and "ran
from 13:22 to 13:40". It does not compare accounts, host names or dates, and it says
nothing when it cannot read one of the parts.
"""
import re
from ipaddress import ip_address, ip_network

from .outside_text import remove_outside_text

_IP = r"(?:\d{1,3}\.){3}\d{1,3}"
_TIME = r"(?:[01]?\d|2[0-3]):[0-5]\d"
_FLOW = re.compile(rf"({_IP})(?::\d+)?\s*->\s*({_IP})")
_APPROVAL = re.compile(r"\b(?:approves?|approved|authori[sz]es?|authori[sz]ed|permits?|allows?)\b", re.I)
_RECORD = re.compile(r"\bchange (?:record|request|ticket)\b|\bCHG-?\d+", re.I)
_FROM = re.compile(rf"\bfrom ((?:{_IP}(?:/\d+)?(?:,\s*|\s+and\s+|\s+or\s+)?)+)", re.I)
_NETWORK = re.compile(rf"{_IP}(?:/\d{{1,2}})?")
_WINDOW = re.compile(rf"\b(?:between|from)\s+({_TIME})(?::\d\d)?\s*(?:and|to|until|-)\s*({_TIME})", re.I)
_ACTIVITY = re.compile(rf"\b(?:alerts?|activity|requests?|traffic|scan)\b[^.\n]{{0,30}}?\bfrom ({_TIME})(?::\d\d)? to ({_TIME})", re.I)


def _networks(text: str) -> list:
    found = []
    for item in _NETWORK.findall(text):
        try:
            found.append(ip_network(item, strict=False))
        except ValueError:
            pass
    return found


def _covered(address: str, networks: list) -> bool:
    try:
        return any(ip_address(address) in n for n in networks)
    except ValueError:
        return True  # not a real address, so nothing can be said about it


def _minutes(clock: str) -> int:
    hours, minutes = clock.split(":")
    return int(hours) * 60 + int(minutes)


def _inside(start: str, end: str, window: tuple) -> bool:
    """Times are measured from the start of the window, so midnight needs no special case."""
    opens = _minutes(window[0])
    length = (_minutes(window[1]) - opens) % 1440
    first, last = ((_minutes(t) - opens) % 1440 for t in (start, end))
    return first <= last <= length


def differences(shown: str) -> list:
    """What the alert has that the approval does not. Empty if they match or cannot be compared.

    An approval inside outside text is ignored, because an attacker could have written it."""
    lines = remove_outside_text(shown)[0].splitlines()
    approvals = [line for line in lines if _RECORD.search(line) and _APPROVAL.search(line)]
    if len(approvals) != 1:  # none, or several that could each cover part of the activity
        return []
    approval, others = approvals[0], [line for line in lines if line != approvals[0]]
    found = []

    sources = [n for part in _FROM.findall(approval) for n in _networks(part)]
    targets = _networks(_FROM.sub(" ", approval))
    flows = [flow for line in others for flow in _FLOW.findall(line)]
    for name, position, allowed in (("source", 0, sources), ("target", 1, targets)):
        for address in dict.fromkeys(flow[position] for flow in flows):
            if allowed and not _covered(address, allowed):
                listed = ", ".join(str(n.network_address if n.prefixlen == 32 else n) for n in allowed)
                found.append(f"The {name} is `{address}`, but the change covers `{listed}`.")

    window = _WINDOW.search(_FROM.sub(" ", approval))
    if window:
        for start, end in (m for line in others for m in _ACTIVITY.findall(line)):
            if not _inside(start, end, window.groups()):
                found.append(f"The activity ran from {start} to {end}, but the change covers {window[1]} to {window[2]}.")
    return found


def note(shown: str) -> str:
    """`shown` is what the analyst typed. The full prompt also holds framework text about
    approved changes, which would look like a second change record."""
    found = differences(shown)
    if not found:
        return ""
    return ("The alert does not match the approved change:\n" + "\n".join(f"- {f}" for f in found) +
            "\n\nThe change record does not explain this activity.")
