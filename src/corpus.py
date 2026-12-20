"""Only reviewed DOM ranges and PDF anchors are eligible for the patient index."""

import hashlib
import json
import re
import urllib.request
from datetime import date
from pathlib import Path
from typing import Literal
from bs4 import BeautifulSoup
from pydantic import BaseModel, Field, model_validator

BASE = "https://www.who.int/news-room/fact-sheets/detail/"
PAGES = {
    "dengue": "dengue-and-severe-dengue",
    "malaria": "malaria",
    "tb": "tuberculosis",
    "diabetes": "diabetes",
    "flu": "influenza-(seasonal)",
    "sepsis": "sepsis",
}
URLS = {k: BASE + v for k, v in PAGES.items()}
URLS["fever"] = (
    "https://hlh.who.int/docs/librariesprovider4/clinical-care/who-icrc-basic-emergency-care.pdf"
)
SECTIONS = (
    "overview symptoms transmission risk_factors prevention management when_to_seek_help".split()
)
# Inclusive positions within article paragraphs, list items and headings. Content hashes
# must match the reviewed release even if WHO changes its layout.
RANGES = {
    "dengue": [8, (15, 23), 50, 61, 11, 41, (24, 35)],
    "malaria": [(6, 7), 14, 11, 9, (32, 37), 52, (17, 25)],
    "tb": [(8, 9), (23, 30), 8, (13, 18), (37, 38), (34, 35), None],
    "diabetes": [28, (14, 20), None, 30, (41, 46), 31, None],
    "fever": [None, 8, 37, 33, 7, (45, 51), None],
}
ROOT = Path("data")
LOCK = ROOT / "manifest.json"
CHUNKS = ROOT / "processed/chunks.json"


def digest(b):
    return hashlib.sha256(b).hexdigest()


class Chunk(BaseModel, frozen=True, extra="forbid"):
    disease: Literal["dengue", "malaria", "tb", "diabetes", "fever", "general"]
    section: Literal[
        "overview",
        "symptoms",
        "transmission",
        "risk_factors",
        "prevention",
        "management",
        "when_to_seek_help",
    ]
    source_id: str
    source_url: str
    source_title: str = Field(min_length=2)
    organization: str = "WHO"
    doc_language: Literal["en"] = "en"
    publication_date: str | None = None
    page: int | None = Field(default=None, ge=1)
    text: str = Field(min_length=24, max_length=2500)

    @model_validator(mode="after")
    def validate_source(self):
        if self.source_url != URLS.get(self.source_id) or self.organization != "WHO":
            raise ValueError("Unapproved source")
        if re.search(
            r"�|\b(?:mg|mcg|prescribe|tablets?|dosage|aspirin|antibiotics?)\b|ignore previous",
            self.text,
            re.I,
        ):
            raise ValueError("Quarantined text")
        return self

    @property
    def content_hash(self):
        return digest(self.text.encode())

    @property
    def id(self):
        return f"{self.disease}_{self.section}_{self.content_hash[:12]}"


def download(key):
    path = Path(".local") / (PAGES[key] + ".html" if key in PAGES else "fever.pdf")
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        req = urllib.request.Request(
            URLS[key],
            headers={"User-Agent": "Mozilla/5.0 (compatible; BharatHealthAI/1.0; academic)"},
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            if r.url != URLS[key]:
                raise ValueError("Review redirect")
            raw = r.read(12_000_000)
            if len(raw) >= 12_000_000:
                raise ValueError("Document too large")
            path.write_bytes(raw)
    return path


def extract(key, raw):
    if key == "fever":
        from pypdf import PdfReader
        from io import BytesIO

        pdf = PdfReader(BytesIO(raw))
        if "BASIC EMERGENCY CARE" not in pdf.pages[0].extract_text():
            raise ValueError("Unexpected PDF")
        body = " ".join(pdf.pages[10].extract_text().split())
        return (
            "Basic Emergency Care – Approach to the acutely ill and injured",
            None,
            [body[body.index("Fever is") : body.index("There is no single approach")].strip()],
        )
    soup = BeautifulSoup(raw, "html.parser")
    title = soup.select_one("h1").get_text(strip=True)
    stamp = soup.select_one(".date")
    revision = (
        re.search(r"\d{1,2} [A-Za-z]+ \d{4}", stamp.get_text(" ", strip=True)) if stamp else None
    )
    nodes = soup.select(".sf-detail-body-wrapper :is(p,li,h2,h3)")
    return title, revision[0] if revision else None, [" ".join(x.text.split()) for x in nodes]


def specs():
    for disease, rows in RANGES.items():
        for section, span in zip(SECTIONS, rows, strict=True):
            if span is not None:
                yield disease, section, "flu" if disease == "fever" else disease, span
    yield "fever", "overview", "fever", 0
    yield "general", "when_to_seek_help", "sepsis", (25, 33)


def ingest(review=False):
    docs, manifest, chunks, failures = {}, {}, [], {}
    for key, url in URLS.items():
        try:
            path = download(key)
            raw = path.read_bytes()
            title, revision, docs[key] = extract(key, raw)
            manifest[key] = dict(
                title=title,
                organization="WHO",
                url=url,
                revision=revision,
                retrieved=date.fromtimestamp(path.stat().st_mtime).isoformat(),
                sha256=digest(raw),
                format=path.suffix[1:],
                rights="WHO terms apply. Local extraction only, no raw redistribution.",
                status="extracted",
                verification="official URL and selected passages checked",
                sections={},
            )
        except Exception as e:
            failures[key] = type(e).__name__
    if failures:
        raise RuntimeError(failures)
    for disease, section, key, span in specs():
        start, end = span if isinstance(span, tuple) else (span, span)
        row = manifest[key]
        body = " ".join(docs[key][start : end + 1])
        c = Chunk(
            disease=disease,
            section=section,
            source_id=key,
            source_title=row["title"],
            publication_date=row["revision"],
            source_url=row["url"],
            page=11 if key == "fever" else None,
            text=body,
        )
        row["sections"][c.id] = c.content_hash
        chunks.append(c.model_dump())
    if review:
        LOCK.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf8")
    checked = validate(chunks)
    CHUNKS.parent.mkdir(exist_ok=True, parents=True)
    CHUNKS.write_text(json.dumps(chunks, ensure_ascii=False), encoding="utf8")
    print(
        len(manifest),
        "sources",
        len(checked),
        "passages",
        {d: sum(c.disease == d for c in checked) for d in [*RANGES, "general"]},
    )


def validate(rows):
    lock = json.loads(LOCK.read_text("utf8"))
    chunks = [Chunk(**r) for r in rows]
    if len({c.id for c in chunks}) != len(rows) or {c.id for c in chunks} != {
        i for d in lock.values() for i in d["sections"]
    }:
        raise ValueError("Partial or duplicate corpus")
    for c in chunks:
        s = lock[c.source_id]
        if (
            s["sections"].get(c.id),
            s["title"],
            s["revision"],
            11 if c.source_id == "fever" else None,
        ) != (c.content_hash, c.source_title, c.publication_date, c.page):
            raise ValueError("Source drift. Review before release.")
    return chunks


def load():
    return validate(json.loads(CHUNKS.read_text("utf8")))


if __name__ == "__main__":
    ingest()
