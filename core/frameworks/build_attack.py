"""
Rebuilds mitre_attack.json from MITRE's official Enterprise ATT&CK file.

    python -m core.frameworks.build_attack enterprise-attack.json

Download enterprise-attack.json from https://github.com/mitre-attack/attack-stix-data.
Only the ID, name, a short description, version, link and "used_by" are kept.
"used_by" counts the groups, malware and tools MITRE has recorded using a technique. IDs that MITRE
has retired go to mitre_attack_retired.json, so an old ID can be explained instead
of being called invented. MITRE's licence is in MITRE_ATTACK_LICENSE.txt.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_TEXT = 450


def _attack_ref(obj):
    return next((r for r in obj.get("external_references", []) if r.get("source_name") == "mitre-attack"), {})


def _short(text: str) -> str:
    text = re.sub(r"\(Citation: [^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"</?code>", "", text)
    text = " ".join(text.split())
    if len(text) <= MAX_TEXT:
        return text
    cut = text[:MAX_TEXT]
    end = cut.rfind(". ")
    return cut[: end + 1] if end > 120 else cut.rsplit(" ", 1)[0] + "..."


def build(source: Path):
    objects = json.loads(source.read_text(encoding="utf-8"))["objects"]
    release = next(o["x_mitre_version"] for o in objects if o["type"] == "x-mitre-collection")
    items = [o for o in objects if o["type"] in ("x-mitre-tactic", "attack-pattern")]
    by_stix = {o["id"]: o for o in items}
    names = {_attack_ref(o)["external_id"]: o["name"] for o in items}
    replaced = {o["source_ref"]: o["target_ref"] for o in objects
                if o["type"] == "relationship" and o["relationship_type"] == "revoked-by"}
    used_by = Counter(o["target_ref"] for o in objects if o["type"] == "relationship"
                      and o["relationship_type"] == "uses" and not o.get("revoked") and not o.get("x_mitre_deprecated")
                      and o["source_ref"].split("--")[0] in ("intrusion-set", "malware", "tool"))
    live, retired = [], {}
    for obj in items:
        ref = _attack_ref(obj)
        attack_id = ref["external_id"]
        if obj.get("revoked") or obj.get("x_mitre_deprecated"):
            target = by_stix.get(replaced.get(obj["id"]))
            retired[attack_id] = _attack_ref(target)["external_id"] if target else None
            continue
        title = obj["name"]
        if "." in attack_id:
            title = f"{names[attack_id.split('.')[0]]}: {title}"
        live.append({"id": attack_id, "title": title, "text": _short(obj["description"]),
                     "version": f"ATT&CK v{release}", "source_url": ref["url"], "used_by": used_by[obj["id"]]})
    live.sort(key=lambda e: (not e["id"].startswith("TA"), e["id"]))
    return live, dict(sorted(retired.items()))


def main():
    live, retired = build(Path(sys.argv[1]))
    for name, data in (("mitre_attack.json", live), ("mitre_attack_retired.json", retired)):
        (HERE / name).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(live)} current entries, {len(retired)} retired IDs")


if __name__ == "__main__":
    main()
