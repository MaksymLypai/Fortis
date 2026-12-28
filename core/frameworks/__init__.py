from ..reference import FILES, load, official_name
from ..vectorstore import seed_framework_chunks


def seed_all_frameworks() -> None:
    for framework in FILES:
        entries = []
        for entry in load(framework):
            # The name goes in the searchable text. Without it the model saw only an
            # ID and a description, and had to guess what the control was called.
            name = official_name(entry)
            text = entry["text"]
            if name and name.lower() not in text[: len(name) + 20].lower():
                text = f"{name}. {text}"
            entries.append({**entry, "text": text})
        seed_framework_chunks(framework, entries)


FRAMEWORK_NAMES = list(FILES)
