"""Uses mistakes from real replies, and true statements that must not be flagged."""
import pytest

from core import evidence_check as ec
from core import reply_check

SHOWN = ("GET http://matied.com/gerv.gun from 192.168.1.96 to 119.28.70.207:80. The response was "
         "241,664 bytes. wp.exe is 307,712-byte. 498 alerts, 637 POST requests. Uploaded 4.2 GB, average 60 MB.")


@pytest.mark.parametrize("reply, expected", [
    ("a likely typo for mattied.com", ["mattied.com"]),
    ("contacted 119.28.70.208", ["119.28.70.208"]),
    ("a 712KB executable", ["712 KB"]),
    ("the response code was 241", ["241"]),
    ("sent 673 POST requests", ["673"]),
])
def test_unsupported_detail_is_flagged(reply, expected):
    assert ec.invented_indicators(reply, SHOWN) + ec.unsupported_numbers(reply, SHOWN) == expected


@pytest.mark.parametrize("reply", [
    "matied.com served gerv.gun to 192.168.1.96",
    "a 308 KB file, or 300 KB, or 307712 bytes, or 0.3 MB",
    "uploaded 4.2 GB against 60 MB a day",
    "498 alerts and 637 requests",
    "NIST SP 800-53 AU-2, ISO 27001, CVE rules, port 5355, OWASP A09:2025, T1059.001, CWE-434",
    "the server returned 200 OK, then 404",
])
def test_supported_detail_is_not_flagged(reply):
    assert ec.note(reply, SHOWN) == ""


def test_general_question_is_not_checked():
    assert ec.note("For example, block 203.0.113.5 and evil.com.", "How do I write a firewall rule?") == ""


def test_model_cannot_support_its_own_mistake():
    messages = [{"role": "user", "content": SHOWN},
                {"role": "assistant", "content": "It contacted mattied.com."},
                {"role": "user", "content": "Which site was it?"}]
    assert "mattied.com" in reply_check.note("It was mattied.com.", messages)


def test_both_checks_share_one_note():
    text = reply_check.note("mattied.com, T1078 (Exploitation)", [{"role": "user", "content": SHOWN}])
    assert text.count("Automatic checks") == 1 and "mattied.com" in text and "Valid Accounts" in text
