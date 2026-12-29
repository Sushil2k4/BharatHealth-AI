"""Same-origin educational API. No visitor prose, transcripts, SDKs or persistence."""

import json
import os
import time
import threading
from collections import OrderedDict, deque
from typing import Annotated, Literal
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ValidationError
from src.corpus import ROOT, load
from src.search import index
from src.dialog import Memory, Topic
from src.conversation import converse
from src.phrases import phrase

app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
WORDS = json.loads((ROOT / "words.json").read_bytes())
CATALOG = {c.id: c for c in load()}
ORIGINS = {"https://bharathealth-ai.vercel.app"}
if os.getenv("VERCEL_ENV") == "preview" and os.getenv("VERCEL_URL"):
    ORIGINS.add("https://" + os.environ["VERCEL_URL"])
if not os.getenv("VERCEL") and os.getenv("BH_LIVE_TEST") == "1":
    ORIGINS.add("http://127.0.0.1:4174")
LIMIT = threading.BoundedSemaphore(3)
WINDOWS = OrderedDict()
LOCK = threading.Lock()
seen = False


class Input(BaseModel, extra="forbid", strict=True):
    terms: list[Annotated[int, Field(ge=0, lt=len(WORDS))]] = Field(min_length=1, max_length=64)
    language: Literal["en", "hi", "hinglish", "ta"] | None = None
    previous: Topic | None = None
    memory: Memory | None = None


def limited(key):
    with LOCK:
        now = time.monotonic()
        bucket = WINDOWS.pop(key, deque())
        while bucket and bucket[0] < now - 60:
            bucket.popleft()
        WINDOWS[key] = bucket
        if len(WINDOWS) > 1024:
            WINDOWS.popitem(last=False)
        if len(bucket) >= 32:
            return True
        bucket.append(now)
        return False


def result(q):
    text = " ".join(WORDS[i] for i in q.terms)
    if len(text) > 600 or (
        q.memory
        and not set(q.memory.ids + q.memory.comparison + q.memory.anchors) <= CATALOG.keys()
    ):
        raise ValueError("Invalid projection")
    r = converse(text, index, q.language, q.previous, False, memory=q.memory)
    if r.reason == "EVIDENCE_UNAVAILABLE":
        raise RuntimeError("Unavailable")
    ids = [h.chunk.id for h in r.citations]
    if (
        len(set(ids)) != len(ids)
        or not set(ids) <= CATALOG.keys()
        or (r.action == "answer" and not ids)
        or not set(r.trace.get("intro_ids", [])) <= set(ids)
    ):
        raise RuntimeError("Unverified answer")
    for block in r.blocks:
        if not 1 <= block["source"] <= len(ids):
            raise RuntimeError("Bad reference")
        chunk = CATALOG[ids[block["source"] - 1]]
        if (chunk.disease, chunk.section) != (block["disease"], block["section"]):
            raise RuntimeError("Mismatched reference")
    trace = r.trace
    trace["eligibility"] = "public education only"
    if trace.get("retrieval_route"):
        trace["stages"]["embedding"] = "offline"
    return dict(
        action=r.action,
        reason=r.reason,
        language=r.lang,
        text=r.text,
        warning=r.warning,
        heading=phrase("urgent", r.lang),
        mode=trace.get("mode", r.action),
        trace=trace,
        blocks=r.blocks,
        citations=[
            dict(id=h.chunk.id, score=h.score, chunk=CATALOG[h.chunk.id].model_dump(exclude={"id"}))
            for h in r.citations
        ],
    )


def reply(code, data=None):
    return JSONResponse(
        data or {"error": "Request unavailable"},
        status_code=code,
        headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"},
    )


@app.get("/api/chat")
def health():
    return reply(
        200, {"status": "ok", "retrieval": "ready" if index.cache_info().currsize else "cold"}
    )


@app.post("/api/chat")
async def chat(request: Request):
    global seen
    headers = request.headers
    if (
        headers.get("origin") not in ORIGINS
        or headers.get("sec-fetch-site", "same-origin") != "same-origin"
    ):
        return reply(403)
    if headers.get("content-type", "").split(";")[0] != "application/json":
        return reply(415)
    if limited(
        headers.get("x-vercel-forwarded-for", request.client.host if request.client else "none")[
            :64
        ]
    ):
        return reply(429)
    if not LIMIT.acquire(blocking=False):
        return reply(503)
    try:
        body = bytearray()
        async for part in request.stream():
            if len(body) + len(part) > 4096:
                return reply(413)
            body.extend(part)
        q = Input.model_validate_json(body)
        started = time.perf_counter()
        data = result(q)
        data["trace"]["first_request"] = not seen
        data["trace"]["server_ms"] = round((time.perf_counter() - started) * 1000, 3)
        seen = True
        return reply(200, data)
    except (ValidationError, ValueError):
        return reply(422)
    except Exception:
        return reply(503)
    finally:
        LIMIT.release()
