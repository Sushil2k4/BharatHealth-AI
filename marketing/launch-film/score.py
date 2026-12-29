"""Original score, The Fold. Times in seconds. 100 bpm, 48 kHz."""

from pathlib import Path
import subprocess
import sys
import json
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io.wavfile import write
from imageio_ffmpeg import get_ffmpeg_exe

fs = 48000
beat = 0.6
mode = sys.argv[1] if len(sys.argv) > 1 else "master"
length = dict(master=87, vertical=39, teaser=15)[mode]
path = Path("stems") / mode
path.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(1284)
N = int(fs * length)
music, fx, air, signature = [np.zeros((N, 2), "f") for i in range(4)]
pi = 2 * np.pi


def clock(d):
    return np.arange(round(d * fs), dtype=np.float32) / fs


def place(bus, s, v, x=0):
    k = round(s * fs)
    lo = max(0, -k)
    hi = min(len(v), N - k)
    if hi <= lo:
        return
    for j, g in enumerate((1 - x, 1 + x)):
        bus[k + lo : k + hi, j] += v[lo:hi] * np.sqrt(g * 0.5)


def filt(v, cut, kind="lowpass"):
    return sosfilt(butter(2, cut, btype=kind, fs=fs, output="sos"), v, axis=0).astype("f")


def noise(t, lo, hi):
    return filt(rng.standard_normal(len(t), dtype="f"), [lo, hi], "bandpass")


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def note(s, n, v, pan=0, d=2, bus=music):
    t = clock(d * 3)
    p = pi * hz(n) * t
    y = (
        np.sin(p)
        + 0.26 * np.sin(p * 2.002 + 0.3) * np.exp(-4 * t)
        + 0.13 * np.sin(p * 3.008) * np.exp(-6 * t)
        + 0.07 * np.sin(p * 5.04) * np.exp(-11 * t)
    )
    y += 0.24 * np.sin(p * 0.997)
    y *= v * (1 - np.exp(-190 * t)) * np.exp(-3 * t / d)
    place(bus, s, y, pan)
    if bus is music:
        place(air, s + 0.45, y * 0.18, -pan * 0.85)
        place(air, s + 0.9, y * 0.065, pan)


def bed(s, n, v, d, pan):
    t = clock(d)
    p = pi * hz(n) * t
    a = rng.uniform(0, 6)
    w = 0.48 * np.sin(pi * 0.16 * t + a)
    y = (
        np.sin(p + w)
        + 0.55 * np.sin(p * 1.0026 - w + a)
        + 0.25 * np.sin(2 * p + w)
        + 0.08 * np.sin(3 * p - w)
    )
    env = (
        np.sin(np.pi * np.clip(t / 1.04, 0, 1) / 2) ** 2
        * np.sin(np.pi * np.clip((d - t) / 1.7, 0, 1) / 2) ** 2
    )
    place(music, s, v * y * env * (0.8 + 0.2 * np.sin(1.85 * t + a)), pan)


def impact(s, v, k=0.9):
    t = clock(k * 2)
    body = np.sin(pi * (47 * t + 2.6 * (1 - np.exp(-40 * t)))) * np.exp(-5 * t / k)
    place(fx, s, v * (body + 0.42 * noise(t, 330, 2600) * np.exp(-90 * t)) * (1 - np.exp(-900 * t)))


def tick(s, v, pan=0):
    t = clock(0.12)
    place(
        fx,
        s,
        v
        * (
            noise(t, 700, 6500) * np.exp(-128 * t)
            + 0.47 * np.sin(pi * rng.uniform(410, 820) * t) * np.exp(-105 * t)
        )
        * (1 - np.exp(-2500 * t)),
        pan,
    )


def wash(s, v, d):
    t = clock(d * 1.7)
    e = np.exp(-(((t - d) / (d * 0.44)) ** 2))
    y = noise(t, 100, 950) + 0.45 * noise(t, 1300, 7200) * e
    place(air, s - d, y * v * e, -0.68)
    place(air, s - d + 0.085, y * v * 0.85 * e, 0.74)
    place(air, s - d, v * 0.23 * e * np.sin(pi * (131 * t + 47 * t * t / d)))


chords = [
    (38, 50, 57, 61, 64, 69),
    (45, 52, 57, 59, 64, 68),
    (42, 49, 56, 57, 61, 64),
    (40, 47, 52, 56, 59, 66),
    (35, 47, 54, 57, 61, 64),
    (37, 49, 52, 57, 61, 68),
]
order = [
    0,
    0,
    1,
    1,
    2,
    2,
    3,
    1,
    1,
    0,
    0,
    4,
    2,
    0,
    3,
    1,
    5,
    0,
    4,
    2,
    3,
    0,
    1,
    5,
    4,
    0,
    2,
    3,
    0,
    3,
    2,
    0,
    3,
    1,
    1,
]
if mode == "vertical":
    order = [0, 1, 2, 0, 4, 2, 3, 0, 4, 2, 3, 0, 2, 3, 1]
if mode == "teaser":
    order = [0, 2, 1, 3, 1]
logo = length - 5.4
for i, c in enumerate(order):
    s = i * beat * 4
    if s >= logo - 0.8:
        break
    chord = chords[c]
    weight = (
        np.interp(
            s,
            [0, 5, 15, 17, 29, 43, 46, 58, 66, 71, 77, 80],
            [0.46, 0.56, 0.85, 1, 0.86, 0.7, 0.97, 0.69, 0.75, 1, 0.94, 0.53],
        )
        if mode == "master"
        else 0.86
    )
    for j, n in enumerate(chord):
        bed(
            s - 0.38,
            n,
            weight * [0.12, 0.043, 0.038, 0.04, 0.033, 0.024][j],
            4.1,
            [0, -0.15, 0.63, -0.61, 0.29, -0.4][j],
        )
    if i in (0, 3, 7, 12, 18, 24, 28, 31) or (mode != "master" and i % 3 == 1):
        for dt, n, k in zip(
            [0.56, 1.03, 1.46, 2.68],
            [chord[2] + 12, chord[4] + 12, chord[3] + 12, chord[1] + 12],
            [0.082, 0.055, 0.063, 0.04],
        ):
            note(s + dt, n, k * weight, rng.uniform(-0.45, 0.45), 2.8)
    if (8 <= s < 76 or mode != "master") and s < logo - 1.4:
        active = 43 <= s < 58 or 66 < s < 77 or mode != "master"
        for j in [0, 1, 3, 4, 6, 7] if active else [0, 3, 5]:
            n = chord[[1, 3, 4, 2, 4, 3, 5, 2][(j + i // 2) % 8]]
            note(s + j * 0.3, n, 0.036 if active else 0.026, 0.5 * np.sin(j + i), 0.68)
            if active:
                tick(s + j * 0.3, 0.031, 0.56 * np.cos(j))
        for j in [0, 3, 5] if active else [0, 4]:
            impact(s + j * 0.3, 0.16 if j == 0 else 0.092, 0.36)
        if active:
            for j in [2, 6]:
                t = clock(0.32)
                place(
                    music,
                    s + 0.3 * j,
                    noise(t, 800, 6200) * np.exp(-19 * t) * 0.052,
                    (-1) ** i * 0.26,
                )

accents = {
    "master": [
        0.52,
        4.1,
        8.35,
        14.1,
        16.8,
        17.55,
        21.8,
        27.6,
        31.2,
        34.6,
        37.55,
        39.6,
        43.65,
        46.45,
        49.2,
        51.9,
        54.55,
        57.6,
        59.45,
        63.2,
        67.2,
        70.65,
        73.2,
        76.8,
        79.1,
    ],
    "vertical": [0.2, 2.5, 6.6, 10.3, 13.7, 17.5, 21.5, 23.1, 27, 29.7, 33],
    "teaser": [0.23, 2.65, 5.34, 8, 10.6],
}[mode]
for j, s in enumerate(accents):
    strong = any(
        abs(s - x) < 0.1
        for x in (
            [8.35, 17.55, 43.65, 67.2, 76.8] if mode == "master" else [2.5, 5.34, 6.6, 27, 33, 10.6]
        )
    )
    wash(s, 0.24 if strong else 0.087, 1.34 if strong else 0.56)
    impact(s, 0.34 if strong else 0.105, 1.3 if strong else 0.62)
    if j % 3 == 1:
        note(s + 0.06, [69, 73, 76, 71][j % 4], 0.045, 0.28, 1.7, fx)
if mode == "master":
    for i in range(4):
        tick(8.52 + i * 0.66, 0.10, i * 0.27 - 0.4)
        note(8.52 + i * 0.66, [61, 64, 68, 71][i], 0.049, i * 0.27 - 0.4, 1.65, fx)
    for j in range(16):
        tick(29.55 + j * 0.074 + rng.uniform(0, 0.025), 0.062, rng.uniform(-0.21, 0.21))
    for s in [30.98, 34.55, 37.5, 39.5, 59.3, 63.28]:
        tick(s, 0.165)
    for j in range(6):
        note(71.25 + j * 0.30, [69, 71, 73, 76, 78, 80][j], 0.044, 0.17 * j - 0.46, 1, fx)
    for s in [16.9, 43.32, 76.55]:
        t = clock(0.9)
        music[round((s - 0.5) * fs) : round((s - 0.5) * fs) + len(t)] *= (
            1 - 0.79 * np.sin(np.pi * t / 0.9) ** 2
        )[:, None]
for j, n in enumerate([45, 52, 59, 61, 64]):
    bed(logo - 0.95, n, 0.092 if j == 0 else 0.042, 5.7, 0.18 * (j - 2))
for dt, n, v, x in [
    (0, 64, 0.127, -0.19),
    (0.425, 71, 0.088, 0.16),
    (0.84, 73, 0.098, -0.1),
    (1.54, 69, 0.12, 0),
]:
    note(logo + dt, n, v, x, 3.8, signature)
impact(logo, 0.22, 1.65)
t = clock(length)
for j in range(2):
    air[:, j] += noise(t, 160, 6400) * 0.006 * (0.7 + 0.26 * np.sin(0.91 * t + j))
    r = clock(2.86)
    ir = noise(r, 280, 6200) * np.exp(-2.6 * r) * np.minimum(1, r * 33)
    ir *= 0.29 / np.linalg.norm(ir)
    air[:, j] += fftconvolve(music[:, j] + signature[:, j] + fx[:, j] * 0.45, ir)[:N]
fade = (np.clip(t / 0.4, 0, 1) * np.clip((length - t) / 2.3, 0, 1))[:, None]
tracks = dict(score=music, atmosphere=air, foley=fx, logo=signature)
mix = np.zeros_like(music)
for name, data in tracks.items():
    data[:] = filt(data, 32, "highpass") * fade
    mix += data
    if mode == "master":
        write(path / (name + ".wav"), fs, data)
mix = np.tanh(1.58 * mix)
print("stereo correlation", np.corrcoef(mix.T)[0, 1])
write(path / "bus.wav", fs, mix)
cmd = [get_ffmpeg_exe(), "-hide_banner", "-nostats", "-y", "-i", str(path / "bus.wav"), "-af"]
goal = "loudnorm=I=-14:TP=-1.8:LRA=10:print_format=json"


def run(extra, args):
    s = subprocess.run(cmd + [goal + extra] + args, capture_output=True, check=True).stderr.decode()
    return json.loads(s[s.rindex("{") : s.rindex("}") + 1])


stats = run("", ["-f", "null", "-"])
params = ":linear=true:measured_I={input_i}:measured_LRA={input_lra}:measured_TP={input_tp}:measured_thresh={input_thresh}:offset={target_offset}".format(
    **stats
)
out = run(params, ["-ar", "48000", "-c:a", "pcm_s24le", str(path / "mix.wav")])
print(out)
(path / "levels.json").write_text(json.dumps(out, indent=2))
