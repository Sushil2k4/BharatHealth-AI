"""Phase 8 overlay. Keep the original corpus and Chroma release intact."""

import json
import urllib.request
from pathlib import Path
from bs4 import BeautifulSoup
from src.corpus import CDC, LOCK, Chunk, extract, download, digest, DENGUE_QA

MANIFEST = Path("data/phase8.json")
CACHE = Path("data/processed/phase8.json")
SPANS = {
    "ncdc": [("fever", "febrile_syndrome", 33, 33)],
    "relapse_cdc": [("malaria", "relapse", 89, 89)],
    "travel": [("dengue", "immunity", 45, 45)],
    "diabetes_signs": [("diabetes", "asymptomatic", 51, 51)],
    "care": [("diabetes", "daily_care", 55, 57)],
    "dengueqa": [("dengue", "biting", 373, 373), ("dengue", "contact", 374, 374)],
    "dengue": [
        ("dengue", "vector_infection", 53, 53),
        ("dengue", "course", 14, 14),
        ("dengue", "exceptions", 57, 59),
        ("dengue", "bite_protection", 67, 70),
    ],
    "tb": [("tb", "progression", 21, 22)],
    "diabetes": [
        ("diabetes", "noncommunicable", 12, 12),
        ("diabetes", "outcomes", 21, 24),
        ("diabetes", "long_term", 29, 29),
        ("diabetes", "delayed_signs", 32, 32),
    ],
    "malaria": [("malaria", "mild_infection", 16, 16), ("malaria", "parasites", 12, 12)],
}


def prepare():
    base = json.loads(LOCK.read_bytes())
    manifest = {}
    chunks = []
    for key, spans in SPANS.items():
        if key == "ncdc":
            from src.corpus import NCDC, OWNERS
            from pypdf import PdfReader

            file = Path(".local/source80")
            url = NCDC
            if not file.exists():
                file.parent.mkdir(exist_ok=True)
                with urllib.request.urlopen(url, timeout=25) as r:
                    if r.url != url:
                        raise ValueError("Review NCDC redirect")
                    file.write_bytes(r.read(10000000))
            raw = file.read_bytes()
            page = " ".join(PdfReader(file).pages[32].extract_text().split())
            start = page.index("Acute febrile syndrome presents")
            end = page.index("Timing of blood tests", start)
            nodes = [""] * 33 + [page[start:end].strip()]
            meta = dict(
                title="National Treatment Guidelines for Antimicrobial Use in Infectious Disease Syndromes",
                revision="Version 2.0, November 2025",
                retrieved="2026-12-21",
                organization=OWNERS[key],
                url=url,
                sha256=digest(raw),
                format="pdf",
                rights="MoHFW 2025. Local extraction only.",
                heading="3. Febrile Syndromes",
                page=33,
            )
        elif key in CDC:
            url = CDC[key]
            file = (
                Path(".local/source81") if key == "relapse_cdc" else Path(".local") / f"{key}6.html"
            )
            if not file.exists():
                file.parent.mkdir(parents=True, exist_ok=True)
                with urllib.request.urlopen(url, timeout=25) as r:
                    if r.url != url:
                        raise ValueError("Review CDC redirect")
                    file.write_bytes(r.read(3000000))
            raw = file.read_bytes()
            soup = BeautifulSoup(raw, "html.parser")
            nodes = [" ".join(p.text.split()) for p in soup.select("p,li")]
            meta = dict(
                title=soup.title.text.strip(),
                revision=soup.time["datetime"][:10],
                retrieved="2026-12-21",
                organization="CDC",
                url=url,
                sha256=digest(raw),
                format="html",
                rights="CDC agency material rules. Local use only. No endorsement.",
            )
        elif key == "dengueqa":
            file = Path(".local/dengueqa.html")
            if not file.exists():
                file.parent.mkdir(exist_ok=True)
                with urllib.request.urlopen(DENGUE_QA, timeout=25) as r:
                    if r.url != DENGUE_QA:
                        raise ValueError("Review redirect")
                    file.write_bytes(r.read(3000000))
            raw = file.read_bytes()
            soup = BeautifulSoup(raw, "html.parser")
            nodes = [" ".join(p.text.split()) for p in soup.select("p,li")]
            meta = dict(
                title="Dengue and severe dengue · Q&A",
                revision="2 October 2024",
                retrieved="2026-12-21",
                organization="WHO",
                url=DENGUE_QA,
                sha256=digest(raw),
                format="html",
                rights="Publisher terms apply. Local extraction only.",
            )
        else:
            raw = download(key).read_bytes()
            nodes = extract(key, raw)[2]
            meta = base[key].copy()
            if digest(raw) != meta["sha256"]:
                raise ValueError("Original document changed")
        meta.update(sections={}, spans={})
        for d, section, i, j in spans:
            c = Chunk(
                disease=d,
                section=section,
                source_id=key,
                page=meta.get("page"),
                organization=meta["organization"],
                source_title=meta["title"],
                source_url=meta["url"],
                publication_date=meta["revision"],
                text=" ".join(nodes[i : j + 1]),
            )
            chunks.append(c.model_dump())
            meta["sections"][c.id] = c.content_hash
            meta["spans"][c.id] = [i, j]
        manifest[key] = meta
    return manifest, chunks


def load_extra():
    if not CACHE.exists():
        return []
    m = json.loads(MANIFEST.read_bytes())
    chunks = [Chunk(**r) for r in json.loads(CACHE.read_bytes())]
    if len(chunks) != sum(len(x) for x in SPANS.values()) or len({c.id for c in chunks}) != len(
        chunks
    ):
        raise ValueError("Missing supplemental evidence")
    for c in chunks:
        s = m[c.source_id]
        if c.page != s.get("page"):
            raise ValueError("Page mismatch")
        if (s["sections"].get(c.id), s["title"], s["revision"], s["url"]) != (
            c.content_hash,
            c.source_title,
            c.publication_date,
            c.source_url,
        ):
            raise ValueError("Supplement drift")
    return chunks


if __name__ == "__main__":
    manifest, chunks = prepare()
    if manifest != json.loads(MANIFEST.read_bytes()):
        raise ValueError("Review changed source or selection")
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(chunks, ensure_ascii=False), "utf8")
    print(len(load_extra()), "supplemental passages")
