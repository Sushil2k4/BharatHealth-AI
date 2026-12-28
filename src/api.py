"""Same-origin HTTP facade. Session state stays in the browser."""

import json
import os
from src.providers import configured
import time
from collections import deque, OrderedDict
from pathlib import Path
from threading import Lock
from typing import Literal
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from src.conversation import converse
from src.dialog import Memory
from src.corpus import load, LOCK, Chunk
from src.phrases import claim, phrase
from src.safety import LANGS
from src.search import Index

app = FastAPI(title="BharatHealth AI", version="7.0", docs_url=None, redoc_url=None)
mutex = Lock()
engine = None
clients = OrderedDict()


def index():
    global engine
    with mutex:
        if engine is None:
            engine = Index()
            engine.runtime = True
    return engine


def limited(ip):
    now = time.monotonic()
    with rate_lock:
        times = clients.pop(ip, deque())
        while times and times[0] < now - 60:
            times.popleft()
        clients[ip] = times
        if len(clients) > 2048:
            clients.popitem(last=False)
        if len(times) >= 12:
            return True
        times.append(now)
        return False


rate_lock = Lock()


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse({"error": "Invalid input"}, 422)


@app.middleware("http")
async def guard(request: Request, call_next):
    response = await checked_response(request, call_next)
    response.headers.update(
        {
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
            "X-Frame-Options": "DENY",
            "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=()",
            "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'self'; worker-src 'self'",
        }
    )
    return response


async def checked_response(request: Request, call_next):
    if request.method == "POST":
        length = request.headers.get("content-length", "")
        if len(length) > 8 or not length.isascii() or not length.isdigit() or int(length) > 8192:
            return JSONResponse({"error": "Request size"}, 413)
        if request.headers.get("content-type", "").split(";")[0] != "application/json":
            return JSONResponse({"error": "JSON required"}, 415)
        if request.headers.get("sec-fetch-site") == "cross-site":
            return JSONResponse({"error": "Origin"}, 403)
    try:
        r = await call_next(request)
    except Exception:
        return JSONResponse({"error": "Temporarily unavailable"}, 503)
    return r


class Question(BaseModel, extra="forbid"):
    text: str = Field(min_length=1, max_length=600, pattern=r"\S")
    language: Literal["en", "hi", "ta", "hinglish"] | None = None
    previous: Literal["dengue", "malaria", "tb", "diabetes", "fever"] | None = None
    memory: Memory | None = None
    external: bool = Field(False, strict=True)


class Citation(BaseModel):
    id: str
    chunk: Chunk
    score: float | None


class Answer(BaseModel):
    action: str
    reason: str
    language: str
    text: str
    warning: str
    heading: str
    citations: list[Citation]
    trace: dict
    mode: str
    blocks: list[dict]


def developer():
    return os.getenv("BH_DEVELOPER_MODE") == "free-research"


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "loaded": engine is not None,
        "retrieval": "ready" if engine is not None else "loading" if mutex.locked() else "cold",
        "provider": configured(),
        "developer": developer(),
    }


@app.post("/api/chat")
def chat(q: Question, request: Request) -> Answer:
    r = converse(
        q.text,
        index,
        q.language,
        q.previous,
        q.external
        and developer()
        and request.client is not None
        and request.client.host in ("127.0.0.1", "::1"),
        limited(request.client.host if request.client else "unknown"),
        memory=q.memory,
    )
    mode = r.trace.get("mode", r.action)
    if r.reason in ("RATE_LIMIT", "EVIDENCE_UNAVAILABLE"):
        mode = "service"
    return Answer(
        action=r.action,
        reason=r.reason,
        language=r.lang,
        text=r.text,
        warning=r.warning,
        heading=phrase("urgent", r.lang),
        citations=[Citation(id=h.chunk.id, chunk=h.chunk, score=h.score) for h in r.citations],
        trace=r.trace,
        mode=mode,
        blocks=r.blocks,
    )


@app.get("/api/library")
def library():
    from src.supplement import load_extra, MANIFEST

    extra = load_extra()
    sources = json.loads(LOCK.read_text("utf8"))
    if extra:
        for key, s in json.loads(MANIFEST.read_bytes()).items():
            sources.setdefault(key, s)["sections"].update(s["sections"])
    return dict(
        sources=sources,
        passages=[
            dict(id=c.id, chunk=c, summary={k: claim(c, k) for k in LANGS})
            for c in [*load(), *extra]
        ],
    )


@app.get("/api/report/{filename}")
def report(
    filename: Literal[
        "phase3.json",
        "study7.json",
        "safety7.json",
        "provider7.json",
        "adaptive6.json",
        "usefulness6.json",
        "paired5.json",
        "study5.json",
        "guards5.json",
        "emergency.json",
        "summary.json",
        "traces.json",
        "components.json",
        "cases.csv",
        "audit.json",
        "RESULTS.md",
    ],
):
    return FileResponse(Path("reports") / filename)


if Path("frontend/dist/index.html").exists():
    app.mount("/", StaticFiles(directory="frontend/dist", html=True))
