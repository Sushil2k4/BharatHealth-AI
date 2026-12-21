"""Build the official 1.1.1 processor on Windows x64 without Visual Studio."""

import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import urllib.request

SHA = "0be62b41aaac0dfc1593e88427566e514ebaca6648e6b35f7a18c3cbcf498250"
URL = "https://files.pythonhosted.org/packages/e2/7d/8ab7aa63118722565851180e3f39838ebfe6e01547d3e897e3dd320996cd/indictranstoolkit-1.1.1.tar.gz"


def build():
    if sys.platform != "win32" or sys.version_info[:2] != (3, 11) or sys.maxsize < 2**32:
        raise RuntimeError("Requires Windows x64 CPython 3.11")
    root = Path(".local/toolkit")
    root.mkdir(parents=True, exist_ok=True)
    archive = root / "source.tar.gz"
    if not archive.exists():
        with urllib.request.urlopen(URL, timeout=60) as response:
            archive.write_bytes(response.read())
    blob = archive.read_bytes()
    if hashlib.sha256(blob).hexdigest() != SHA:
        raise ValueError("Unexpected toolkit archive")
    with tarfile.open(fileobj=io.BytesIO(blob)) as source:
        source.extractall(root, filter="data")
    folder = root / "indictranstoolkit-1.1.1" / "IndicTransToolkit"
    base = Path(sys.base_prefix)
    os.environ.update(
        ZIG_GLOBAL_CACHE_DIR=str(Path(".local/zig").resolve()),
        ZIG_LOCAL_CACHE_DIR=str(Path(".local/ziglocal").resolve()),
    )
    subprocess.run(
        [
            sys.executable,
            "-m",
            "ziglang",
            "cc",
            "-shared",
            "-DMS_WIN64",
            "-O1",
            f"-I{base / 'include'}",
            str(folder / "processor.c"),
            str(base / "libs" / "python311.lib"),
            "-o",
            str(folder / "processor.pyd"),
        ],
        check=True,
    )
    sys.path.insert(0, str(folder.parent))
    from IndicTransToolkit.processor import IndicProcessor

    print(type(IndicProcessor(inference=True)).__name__)


if __name__ == "__main__":
    build()
