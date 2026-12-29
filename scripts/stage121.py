"""Create a fresh, external upload directory with explicit paths. No checkout upload."""

import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import sys


def stage(root):
    if root.exists():
        raise FileExistsError("Choose a new staging directory")
    src = root / "src"
    src.mkdir(parents=True)
    (root / "api").mkdir()
    shutil.copyfile("live/chat.py", root / "api/chat.py")
    for name in [
        "__init__",
        "conversation",
        "dialog",
        "education",
        "interaction",
        "phrases",
        "pipeline",
        "safety",
        "understanding",
        "warnings8",
    ]:
        shutil.copyfile(f"src/{name}.py", src / f"{name}.py")
    for name in [
        "corpus.py",
        "providers.py",
        "search.py",
        "supplement.py",
        "summary.f32",
        "index.json",
    ]:
        shutil.copyfile("live/" + name, src / name)
    rows = json.loads(Path("frontend/demo/examples.json").read_text("utf8"))["library"]["passages"]
    docs = []
    for row in rows:
        row.pop("summary")
        c = row["chunk"]
        label = {
            "diabetes": "Type 2 diabetes",
            "tb": "Tuberculosis TB",
            "fever": "Acute fever",
        }.get(c["disease"], c["disease"])
        docs.append(label + " " + c["section"].replace("_", " ") + ". " + c["text"])
    if (
        hashlib.sha256(json.dumps(docs).encode()).hexdigest()
        != json.loads((src / "index.json").read_bytes())["inputs"]
    ):
        raise ValueError("Rebuild E5 vectors for changed summaries")
    (src / "library.json").write_text(json.dumps(rows), encoding="utf8")
    terms = json.loads(Path("frontend/demo/terms.json").read_text("utf8"))["words"]
    (src / "words.json").write_text(json.dumps(terms), encoding="utf8")
    shutil.copyfile("live/requirements.txt", root / "requirements.txt")
    (root / ".python-version").write_text("3.12\n")
    settings = json.loads(Path("frontend/demo/vercel.json").read_bytes())
    settings.pop("installCommand")
    settings["functions"] = {"api/chat.py": {"includeFiles": "src/**", "maxDuration": 15}}
    settings["headers"][0]["headers"][0]["value"] = settings["headers"][0]["headers"][0][
        "value"
    ].replace("form-action 'none'", "form-action 'self'")
    (root / "vercel.json").write_text(json.dumps(settings, indent=2))
    if "--site" in sys.argv:
        import subprocess

        subprocess.run(["node", "frontend/demo/verify.mjs", "--live"], check=True)
        shutil.copytree("frontend/live", root / "public")
    print(root)


if __name__ == "__main__":
    stage(Path(tempfile.mkdtemp(prefix="bh-education-")) / "release")
