"""Export and inspect all streams with the pinned FFmpeg binary."""

import sys
from pathlib import Path
import json
import re
import subprocess as sp
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

ff = get_ffmpeg_exe()
specs = {
    "master": ("Official-Launch-Film", 3840, 2160, 87),
    "social": ("Launch-Film-Social", 1920, 1080, 87),
    "vertical": ("Vertical-Launch", 1080, 1920, 39),
    "teaser": ("Teaser", 1920, 1080, 15),
}


def target(name):
    return f"renders/BharatHealth-AI-{specs[name][0]}.mp4"


def signal(name):
    original = Path(target(name))
    temp = Path("work") / (name + "-tag.mp4")
    sp.run(
        [
            ff,
            "-v",
            "error",
            "-xerror",
            "-y",
            "-i",
            str(original),
            "-map",
            "0",
            "-c",
            "copy",
            "-bsf:v",
            "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
            "-movflags",
            "+faststart",
            str(temp),
        ],
        check=True,
    )
    assert temp.stat().st_size > 0.97 * original.stat().st_size
    temp.replace(original)


def social():
    sp.run(
        [
            ff,
            "-loglevel",
            "error",
            "-xerror",
            "-y",
            "-i",
            target("master"),
            "-i",
            "stems/master/mix.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-vf",
            "scale=1920:1080:flags=lanczos",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-c:v",
            "libx264",
            "-crf",
            "19",
            "-maxrate",
            "8M",
            "-bufsize",
            "16M",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            "-g",
            "60",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            target("social"),
        ],
        check=True,
    )


def inspect(name):
    src = target(name)
    _, width, height, length = specs[name]
    logpath = Path(f"work/{name}.log")
    with logpath.open("wb") as log:
        args = [
            ff,
            "-nostats",
            "-hide_banner",
            "-xerror",
            "-i",
            src,
            "-map",
            "0:a:0",
            "-af",
            "loudnorm=I=-14:TP=-1:LRA=10:print_format=json",
            "-f",
            "null",
            "-",
            "-map",
            "0:v:0",
            "-vf",
            "scale=96:54:flags=fast_bilinear,format=gray,showinfo",
            "-fps_mode",
            "passthrough",
            "-f",
            "rawvideo",
            "-",
        ]
        data = sp.run(args, stdout=sp.PIPE, stderr=log, check=True).stdout
    log = logpath.read_text("utf8", errors="replace")
    video = next(line for line in log.splitlines() if "Video: h264" in line)
    audio = next(line for line in log.splitlines() if "Audio: aac" in line)
    assert (
        f"{width}x{height}" in video
        and "30 fps" in video
        and "yuv420p" in video
        and "bt709" in video
    )
    assert "48000 Hz" in audio and "stereo" in audio
    seconds = re.search(r"Duration: (\d+):(\d+):([0-9.]+)", log)
    duration = sum(k * float(v) for k, v in zip((3600, 60, 1), seconds.groups()))
    stamps = np.array(
        [float(x) for x in re.findall(r"\bn:\s*\d+\s+pts:\s*\d+\s+pts_time:([0-9.]+)", log)]
    )
    frames = np.frombuffer(data, dtype="uint8").reshape((-1, 54, 96))
    assert len(frames) == len(stamps) == length * 30 and abs(duration - length) < 0.03
    assert np.max(np.abs(stamps - np.arange(len(frames)) / 30)) < 0.001
    maxima = frames.max(axis=(1, 2))
    dark = np.flatnonzero(maxima < 18)
    bins = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
    stats = dict(
        resolution=[width, height],
        duration=duration,
        frames=len(frames),
        fps=30,
        video="H.264 High SDR BT.709",
        audio="AAC stereo 48 kHz",
        integrated=float(bins["input_i"]),
        true_peak=float(bins["input_tp"]),
        lra=float(bins["input_lra"]),
        dim_frames=dark.tolist(),
        size=Path(src).stat().st_size,
    )
    print(name, stats, flush=True)
    assert stats["true_peak"] <= -1 and abs(stats["integrated"] + 14) < 1
    (Path("work") / (name + ".json")).write_text(json.dumps(stats, indent=2))
    return stats


def sample(name):
    # Decode representative frames, including the two sides of visual transitions.
    times = {
        "master": [
            0.7,
            2.5,
            6.4,
            8.2,
            8.5,
            12.4,
            16.9,
            17.3,
            17.8,
            19.8,
            24,
            27.3,
            28.65,
            30.95,
            33.4,
            35.85,
            39.02,
            42.55,
            45,
            48,
            50.5,
            53.4,
            56.5,
            59.12,
            61.3,
            65.3,
            70.1,
            74,
            76.64,
            78.3,
            81.6,
            86.8,
        ],
        "vertical": [1.55, 5.7, 9, 12.6, 15.2, 19.6, 22.6, 26.5, 31.8, 37.7],
        "teaser": [1.9, 4.5, 7.55, 9.7, 14.4],
        "social": [3, 34, 62, 73, 86],
    }[name]
    for t in times:
        sp.run(
            [
                ff,
                "-v",
                "error",
                "-xerror",
                "-ss",
                str(t),
                "-i",
                target(name),
                "-frames:v",
                "1",
                "-vf",
                "scale=960:-2",
                "-q:v",
                "2",
                "-y",
                f"work/qc{name}-{t}.jpg",
            ],
            check=True,
        )


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        if arg == "encode":
            social()
        elif arg.startswith("tag-"):
            signal(arg[4:])
        elif arg.startswith("sample-"):
            sample(arg[7:])
        else:
            inspect(arg)
