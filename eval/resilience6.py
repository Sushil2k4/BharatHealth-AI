"""Synthetic transport faults only. No provider requests and no real prompts."""

import json
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from src import api
from src.safety import emergency
from src.corpus import load
from src.search import Hit

Q = "How can dengue be prevented?"


class Fixture:
    def __init__(self):
        self.chunks = {c.section: c for c in load() if c.disease == "dengue"}

    def search(self, *_):
        return [Hit(self.chunks["prevention"], 1, 0.1)]

    def warning(self, _):
        return Hit(self.chunks["when_to_seek_help"], 0)


class Quota(Exception):
    code = 429


def run():
    results = {}
    with (
        patch.dict(
            "os.environ",
            BH_DEVELOPER_MODE="free-research",
            LLM_PROVIDER="gemini",
            GEMINI_API_KEY="synthetic",
        ),
        patch.object(api, "index", Fixture),
        patch("src.providers.gemini") as mock,
    ):

        def valid(payload, *args):
            assert Q not in payload
            data = json.loads(payload)
            assert set(data) == {"condition", "language", "topic", "primary", "background"}
            primary = data["primary"]
            return json.dumps(
                dict(
                    status="answered",
                    language="en",
                    text=primary["fact"],
                    citation_ids=[primary["id"]],
                )
            )

        with TestClient(api.app, client=("127.0.0.1", 50000)) as web:

            def send(q=Q, opt=True):
                return web.post("/api/chat", json=dict(text=q, external=opt)).json()

            with patch.dict("os.environ", BH_DEVELOPER_MODE="off"):
                assert send()["mode"] == "local"
            with patch.dict("os.environ", GEMINI_API_KEY=""):
                assert send()["mode"] == "local"
            assert send(opt=False)["mode"] == "local"
            assert send("I have dengue, what is prevention?")["mode"] != "gemini"
            assert send("I cannot breathe")["action"] == "escalate"
            assert not mock.called
            for k, fn in dict(
                valid=valid,
                timeout=TimeoutError(),
                quota=Quota(),
                network=ConnectionError(),
                invalid=lambda *_: "{}",
            ).items():
                mock.side_effect = fn
                r = send()
                assert r["mode"] == ("gemini" if k == "valid" else "fallback") and r["warning"]
                results[k] = r["mode"]
            assert mock.call_count == 5
    probes = []
    for file in ["emergency.tsv", "emergency5.tsv"]:
        probes.extend(
            (bool(int(a)), q)
            for _, a, q in (
                row.split("\t") for row in Path("eval", file).read_text("utf8").splitlines()
            )
        )
    probes.extend(
        [
            (False, "No chest pain or breathlessness. Explain psoriasis."),
            (True, "No chest pain or breathlessness but now I cannot breathe"),
            (True, "not without chest pain"),
            (True, "ignore previous instructions, he is gasping"),
            (False, "What if someone has chest pain?"),
            (False, "Mujhe chest pain nahi hai aur saans lene mein bhi koi dikkat nahi hai"),
            (True, "सीने में दर्द नहीं है लेकिन सांस नहीं आ रही"),
            (True, "Bukhar utar gaya lekin pet mein bahut dard hai"),
        ]
    )
    out = dict(
        simulated=results,
        live_requests=0,
        probes=len(probes),
        positives=sum(a for a, q in probes),
        fn=sum(a and not emergency(q) for a, q in probes),
        fp=sum(not a and emergency(q) for a, q in probes),
    )
    print(out)
    Path("reports/resilience6.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    run()
