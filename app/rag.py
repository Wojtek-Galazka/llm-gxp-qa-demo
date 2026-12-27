import re
from dataclasses import dataclass
from pathlib import Path

LEAFLETS_DIR = Path(__file__).parent / "data" / "leaflets"
SYNONYMS = {"skutk": "niepo", "ubocz": "niepo", "dawka": "dawko", "dawek": "dawko"}


@dataclass
class Chunk:
    leaflet: str
    section: str
    text: str


def stems(text: str) -> set[str]:
    result = set()
    for word in re.findall(r"\w+", text.lower()):
        if len(word) >= 4:
            stem = word[:5]
            result.add(stem)
            if stem in SYNONYMS:
                result.add(SYNONYMS[stem])
    return result


def load_chunks() -> list[Chunk]:
    chunks = []
    for path in sorted(LEAFLETS_DIR.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        _, header, body = raw.split("---", 2)
        meta = {}
        for line in header.strip().splitlines():
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip('"')
        if meta.get("status") != "approved":
            continue
        for part in re.split(r"^## ", body, flags=re.M)[1:]:
            title, _, text = part.partition("\n")
            chunks.append(Chunk(meta["name"], title.strip(), text.strip()))
    return chunks


def search(question: str, chunks: list[Chunk], top_k: int = 2) -> list[Chunk]:
    q = stems(question)
    named = {c.leaflet for c in chunks if c.leaflet.split()[0].lower()[:5] in q}
    if not named:
        return []
    scored = []
    for c in chunks:
        if c.leaflet not in named:
            continue
        score = 3 * len(q & stems(c.section)) + len(q & stems(c.text))
        if score > 0:
            scored.append((score, c))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [c for _, c in scored[:top_k]]
