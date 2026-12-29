"""Check stream alignment against the original score and stereo fold-down health."""

import json
from pathlib import Path
import subprocess
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe
from scipy.signal import correlate
from check import target, specs


def decode(src):
    args = [
        get_ffmpeg_exe(),
        "-v",
        "error",
        "-xerror",
        "-i",
        src,
        "-map",
        "0:a:0",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-f",
        "f32le",
        "-",
    ]
    return np.frombuffer(subprocess.check_output(args), dtype="<f4").reshape((-1, 2))


def analyze(key):
    audio = decode(target(key))
    mode = "master" if key == "social" else key
    actual = audio.mean(axis=1)
    ref = decode(f"stems/{mode}/mix.wav").mean(axis=1)
    assert abs(len(actual) - len(ref)) < 1600
    assert np.isfinite(audio).all() and np.max(np.abs(audio)) < 1
    offsets = []
    for start in [0.5, len(ref) / 96000, len(ref) / 48000 - 3]:
        i = int(start * 48000)
        # A centered match is zero lag within the +/-100ms search.
        diff = correlate(
            actual[i - 4800 : i + 100800], ref[i : i + 96000], mode="valid", method="fft"
        )
        offsets.append(int(np.argmax(diff)) - 4800)
    corr = float(np.corrcoef(audio.T)[0, 1])
    assert corr > 0 and max(map(abs, offsets)) < 1600
    stats = json.loads(Path(f"work/{key}.json").read_text())
    stats.update(mix_offsets_samples=offsets, channel_correlation=round(corr, 4))
    return stats


if __name__ == "__main__":
    results = {k: analyze(k) for k in specs}
    print(results)
    Path("verification.json").write_text(json.dumps(results, indent=2) + "\n")
