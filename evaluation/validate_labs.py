"""
Runs the supplied workshop labs against a live Fortis server and checks the
results, so core functionality can be validated the same way every time.

    python -m evaluation.validate_labs --out evaluation/results/labs.json

Start Fortis first (setup.ps1, or python -m server.app) with a model loaded.
The checks look for facts the lab guide says should be found. They show whether
a fact was mentioned, not whether the whole answer is correct, so the full
replies are saved for reading.
"""
import argparse
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "training" / "sample-lab-docs"

# (name, question, {fact: pattern})
LAB1 = ("lab1_framework_chat",
        "What are the OWASP Top 10 risks I should check first in a new web application?",
        {"names OWASP": r"owasp", "access control": r"access control", "injection": r"injection"})
LAB2 = [
    ("lab2_findings", "What are the security issues across the documents I uploaded?", {
        "permit ip any any": r"permit ip any any|any[- ]any",
        "telnet": r"telnet",
        "weak VPN crypto": r"\bDES\b|\bMD5\b",
        "SNMP public": r"snmp",
        "IAM wildcard": r"wildcard|\"?\*\"?|all actions",
        "MFA denied": r"\bMFA\b|multi-factor",
        "CloudTrail": r"cloudtrail",
    }),
    ("lab2_sources", "For each finding, tell me which file and section it came from.", {
        "cites firewall file": r"firewall-config\.txt",
        "cites IAM file": r"iam-policy\.json",
    }),
]
LAB5 = ("lab5_table", "Show the findings as a table with severity, finding and source.",
        {"markdown table": r"\|\s*:?-{3,}"})


def ask(client, engagement_id, question, history):
    started = time.perf_counter()
    first, parts = None, []
    with client.stream("POST", "/chat/stream", json={
        "engagement_id": engagement_id, "message": question, "history": history,
    }) as response:
        response.raise_for_status()
        for text in response.iter_text():
            if text and first is None:
                first = time.perf_counter() - started
            parts.append(text)
    return "".join(parts), first, time.perf_counter() - started


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--url", default="http://127.0.0.1:8757")
    parser.add_argument("--out", default="evaluation/results/labs.json")
    args = parser.parse_args()

    results = []
    with httpx.Client(base_url=args.url, timeout=900) as client:
        status = client.get("/api/model/status").json()
        if status["warning"]:
            print(f"Cannot validate: {status['warning']}", file=sys.stderr)
            return 2
        eng = client.post("/engagements", json={
            "client_name": "Validation", "engagement_name": f"Labs {datetime.now():%Y-%m-%d %H:%M:%S}",
        }).json()["id"]
        history = []

        def chat_check(spec):
            name, question, facts = spec
            reply, first, total = ask(client, eng, question, history)
            history.extend([{"role": "user", "content": question}, {"role": "assistant", "content": reply}])
            found = {fact: bool(re.search(p, reply, re.I)) for fact, p in facts.items()}
            results.append({"check": name, "passed": all(found.values()), "facts": found,
                            "first_text_s": round(first or total, 1), "total_s": round(total, 1),
                            "question": question, "reply": reply})
            print(f"{name}: {sum(found.values())}/{len(found)} facts, {total:.0f}s", flush=True)

        chat_check(LAB1)
        for filename in ("firewall-config.txt", "iam-policy.json"):
            with open(DOCS / filename, "rb") as f:
                r = client.post("/upload", files={"file": (filename, f)}, data={"engagement_id": eng})
            chunks = r.json().get("chunks_indexed", 0) if r.status_code == 200 else 0
            results.append({"check": f"lab2_upload_{filename}", "passed": chunks > 0, "chunks": chunks})
            print(f"upload {filename}: {chunks} chunks", flush=True)
        for spec in LAB2:
            chat_check(spec)

        started = time.perf_counter()
        r = client.post("/report/generate", json={"engagement_id": eng, "format": "pdf"})
        body = r.json()
        ok = r.status_code == 200 and client.get(body["download_url"]).content[:4] == b"%PDF"
        results.append({"check": "lab3_pdf_report", "passed": ok, "status": r.status_code,
                        "total_s": round(time.perf_counter() - started, 1),
                        "detail": {k: body.get(k) for k in ("findings_count", "overall_risk_rating", "detail")}})
        print(f"lab3 report: {r.status_code} {results[-1]['detail']} {results[-1]['total_s']}s", flush=True)
        chat_check(LAB5)
        hardware = client.get("/api/model/status").json()["hardware"]

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": Path(status["active_model"] or "").name, "hardware": hardware, "results": results,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    passed = sum(r["passed"] for r in results)
    print(f"{passed}/{len(results)} checks passed -> {out}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
