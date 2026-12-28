"""
Retrieval recall@k: does Fortis put the technique an analyst would need in front
of the model? Runs the real search on the 13 cases without the language model.

    python -m evaluation.triage.retrieval
"""
import os
import re
import tempfile

_tmp = tempfile.mkdtemp(prefix="fortis-recall-")
os.environ.update(FORTIS_DATA_DIR=_tmp, CHROMA_PERSIST_DIR=os.path.join(_tmp, "chroma"),
                  DB_PATH=os.path.join(_tmp, "db.sqlite3"))


def main():
    from core import rag, vectorstore  # noqa: F401  (after the folders are set)
    from core.frameworks import seed_all_frameworks
    from evaluation.triage.run import build_prompt, load_cases

    seed_all_frameworks()
    found = total = 0
    for case in load_cases():
        context = rag.build_context_block("none", build_prompt(case))
        shown = re.findall(r"^\[(\S+) (\S+)", context, re.M)
        listed = set(re.findall(r"^(T\d{4}(?:\.\d{3})?) ", context, re.M))
        want = case["key"]["attack_techniques"]
        hits = [t for t in want if t in listed | {ref for _, ref in shown}]
        found, total = found + len(hits), total + len(want)
        print(f"{case['id']}: wanted {want or 'none'}, shown {[ref for _, ref in shown]}")
    print(f"Expected techniques shown to the model: {found}/{total} ({100 * found / total:.0f}%)")


if __name__ == "__main__":
    main()
