"""Collect only approved files into a new, user-selected release directory."""

import hashlib
from pathlib import Path
import sys
import shutil
import zipfile
import json
import re
from PIL import Image


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def deliver(out):
    out.mkdir(parents=True, exist_ok=False)
    stats = json.loads(Path("verification.json").read_text())
    videos = list(Path("renders").glob("BharatHealth-AI-*.mp4"))
    assert sorted(p.stat().st_size for p in videos) == sorted(x["size"] for x in stats.values())
    for p in videos:
        shutil.copyfile(p, out / p.name)
    for p in Path("posters").glob("BharatHealth-AI-*.png"):
        with Image.open(p) as im:
            assert im.size == ((1080, 1920) if "Vertical" in p.name else (3840, 2160))
            im.verify()
        shutil.copyfile(p, out / p.name)
    for p in Path("captions").glob("*.srt"):
        limit = 39 if "Vertical" in p.name else 15 if "Teaser" in p.name else 87
        marks = re.findall(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})", p.read_text("utf8"))
        stamps = [3600 * int(h) + 60 * int(m) + int(s) + int(ms) / 1000 for h, m, s, ms in marks]
        assert (
            len(stamps) % 2 == 0
            and all(x < y for x, y in zip(stamps, stamps[1:]))
            and stamps[-1] <= limit
        )
        shutil.copyfile(p, out / p.name)
    for doc in ["README.md", "verification.json"]:
        shutil.copyfile(doc, out / doc)
    audio = out / "Audio"
    audio.mkdir()
    for name in ["master", "vertical", "teaser"]:
        shutil.copyfile(Path("stems") / name / "mix.wav", audio / (name + "-mix.wav"))
    for name in ["score", "atmosphere", "foley", "logo"]:
        shutil.copyfile(Path("stems/master") / (name + ".wav"), audio / (name + ".wav"))
    front = Path("../../frontend")
    z = out / "BharatHealth-AI-Editable-Source.zip"
    with zipfile.ZipFile(z, "x", compression=zipfile.ZIP_DEFLATED) as src:
        for pattern in [
            "*.py",
            "*.md",
            "verification.json",
            "requirements-film.txt",
            "captions/*.srt",
            "captures/*.webp",
            "captures/interactions.json",
        ]:
            for item in sorted(Path().glob(pattern)):
                src.write(item, Path("marketing/launch-film") / item)
        src.write(front / "public/mark.svg", "frontend/public/mark.svg")
        for pattern in [
            "newsreader-latin-standard-",
            "dm-sans-latin-wght-",
            "noto-sans-devanagari-devanagari-400-normal-",
            "noto-sans-tamil-tamil-400-normal-",
        ]:
            for item in (front / "live/assets").glob(pattern + "*.woff2"):
                src.write(item, Path("frontend/live/assets") / item.name)
        for group in [
            "@fontsource-variable/newsreader",
            "@fontsource-variable/dm-sans",
            "@fontsource/noto-sans-devanagari",
            "@fontsource/noto-sans-tamil",
        ]:
            src.write(
                front / "node_modules" / group / "LICENSE",
                "licenses/" + group.split("/")[-1] + ".txt",
            )
        for doc in ["ASSET_LICENSES", "DEPLOYMENT_PARITY", "PHASE5"]:
            src.write(Path("../../docs") / (doc + ".md"), "docs/" + doc + ".md")
    with zipfile.ZipFile(z) as src:
        assert src.testzip() is None
        assert len([p for p in src.namelist() if p.endswith(".woff2")]) == 5
    files = sorted(p for p in out.rglob("*") if p.is_file())
    (out / "SHA256SUMS.txt").write_text(
        "".join(f"{digest(f)}  {f.relative_to(out).as_posix()}\n" for f in files)
    )
    for f in videos:
        assert digest(f) == digest(out / f.name)
    print(out, len(files), "verified package files plus checksum manifest")


if __name__ == "__main__":
    deliver(Path(sys.argv[1]))
