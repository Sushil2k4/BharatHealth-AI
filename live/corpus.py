"""Runtime projection. No original passages or ingestion code in this package."""

from functools import lru_cache
import json
from pathlib import Path
from typing import Literal
from pydantic import BaseModel

ROOT = Path(__file__).parent
ROWS = json.loads((ROOT / "library.json").read_bytes())
SECTIONS = tuple(sorted({row["chunk"]["section"] for row in ROWS}))


class Chunk(BaseModel, frozen=True, extra="forbid"):
    id: str
    disease: str
    section: Literal[SECTIONS]
    source_id: str
    source_title: str
    source_url: str
    organization: str
    page: int | None
    publication_date: str | None
    text: str


@lru_cache(maxsize=1)
def load():
    return tuple(Chunk(id=row["id"], **row["chunk"]) for row in ROWS)
