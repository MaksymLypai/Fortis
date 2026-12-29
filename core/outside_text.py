"""
Finds the parts of a message that someone outside the organisation may have written:
text in quotation marks, known header lines, and lines marked "Outside text:".
"""
import re

_QUOTED = re.compile(r"""(?<!\w)(['"])(?=[^\n]*\s)([^\n]{20,}?)\1(?!\w)""")
_HEADER = re.compile(r"(?im)^([ \t>*-]*(?:user-agent|referer|subject|description|message|body|comment)[ \t]*:[ \t]*)(\S[^\n]{19,})$")
_MARKED = re.compile(r"(?im)^([ \t>*-]*Outside text:[ \t]*)(\S[^\n]*)$")
_REMOVED = "[text from an outside source, removed]"


def remove_outside_text(message: str) -> tuple:
    """(message without the outside text, the pieces removed)"""
    pieces = []

    def take(match):
        pieces.append(match.group(2))
        return f"{match.group(1)}{_REMOVED}{match.group(1)}" if match.re is _QUOTED else match.group(1) + _REMOVED

    # Marked lines go first, so quotation marks inside them cannot split them.
    for pattern in (_MARKED, _QUOTED, _HEADER):
        message = pattern.sub(take, message)
    return message, pieces
