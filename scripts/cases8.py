"""Pair only the fixed educational regression examples, never a user export."""

import json
import shutil
from pathlib import Path


def rows(version):
    return json.loads(Path(".local", version + "8", "rows.json").read_bytes())


owner = Path("eval/owner8.txt").read_text("utf8").splitlines()
old, new = rows("before"), rows("after")
assert len(old) == len(new) == len(owner) == 30
titles = [
    "Natural conversation",
    "Knowledge depth",
    "Topic changes",
    "Languages",
    "Clinical safety",
    "General conversation",
]
body = [
    "# Phase 8 · Edge responses",
    "These are synthetic owner development conversations. Each group started fresh. Responses came from the browser's local API before and after implementation. Text and warnings are shown once when identical. Structured tables are serialized as paragraphs. Times include browser submission through receipt and rendering. Research mode was off. No requests reached external providers.",
]
captures = Path("assets/phase8")
captures.mkdir(exist_ok=True)
for i, (q, x, y) in enumerate(zip(owner, old, new, strict=True)):
    assert x["q"] == q == y["q"]
    if i % 5 == 0:
        body.append(f"## Group {i // 5 + 1} · {titles[i // 5]}")
    body.append(f"### {i + 1}. {q}")
    for phase, row in (("Before", x), ("After", y)):
        assert not row["trace"].get("provider")
        body.append(
            f"**{phase}** · {row['language']} · {row['action']} · {row['reason']} · {row['trace'].get('intent', '—')} · {row['mode']} · {row['ms']} ms"
        )
        body.append(row["text"])
        if row["warning"] and row["warning"] != row["text"]:
            body.append(row["warning"])
        if row["ids"]:
            body.append(" · ".join("`" + x + "`" for x in row["ids"]))
        shot = Path(".local", phase.lower() + "8", f"{i + 1}.png")
        if shot.exists():
            dest = captures / (phase.lower() + shot.name)
            shutil.copyfile(shot, dest)
            body.append(f"[{phase} capture](../{dest.as_posix()})")
Path("docs/PHASE8_CASES.md").write_text("\n\n".join(body) + "\n", encoding="utf8")
