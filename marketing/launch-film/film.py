"""Time is in seconds. 1920x1080 / 1080x1920 logical artboards."""

from math import sin, cos, pi
from pathlib import Path
import typeplates
from stage import Stage
from PIL import Image
import subprocess
from imageio_ffmpeg import get_ffmpeg_exe
import sys
import time

cream = "FFF6E7"
gold = "FFBE68"
rust = "964409"
ink = "1C1916"
gray = "514942"
paper = "F6F0E6"
white = "FFFFFF"
url = "https://bharathealth-ai.vercel.app/"
notice = "Educational research prototype. Not clinically validated."
items = set()
g = None


def S(t):
    t = max(0, min(1, t))
    return t * t * t * (10 + t * (-15 + 6 * t))


def ease(t):
    return 1 - (1 - max(0, min(1, t))) ** 4


def mix(a, b, k):
    return a + (b - a) * k


def inkline(text, x, y, w, k=1, style="roman", c=cream, align=0, alpha=1, rot=(0, 0, 0), rise=42):
    items.add((text, style))
    if not g or k <= 0 or alpha <= 0:
        return
    tex = g.texture((text, style))
    h = w * tex.height / tex.width
    entry = ease(k)
    g.quad_draw(
        x + align * w * 0.5,
        y + (1 - entry) * rise,
        w,
        h,
        c,
        alpha * S(k * 1.9),
        1 if style == "mark" else 2,
        tex=tex,
        rot=rot,
        reveal=entry,
    )


def rect(x, y, w, h, c, a=1, r=0, rot=(0, 0, 0), mode=7, param=0):
    if g:
        g.quad_draw(x, y, w, h, c, a, mode, r, param, rot)


def surface(light):
    rect(W / 2, H / 2, W, H, white, 1, mode=0, param=light)


def leaves(x, y, z, rot, a):
    if g:
        g.leaf(x, y, z, rot, a)


def brand(x, y, w, t, a=1, dark=False):
    inkline(
        "mark", x - w * 0.5, y, 0.169 * w, t, "mark", white, 1, a, rot=(0, (1 - ease(t)) * 1.43, 0)
    )
    inkline(
        "BharatHealth",
        x - w * 0.286,
        y + 0.012 * w,
        0.631 * w,
        t - 0.12,
        "brand",
        ink if dark else cream,
        1,
        a,
    )
    inkline(
        "AI",
        x + w * 0.365,
        y + 0.009 * w,
        0.137 * w,
        t - 0.24,
        "italic",
        rust if dark else gold,
        1,
        a,
    )


def over(text, x, y, w, t, light=False, a=1, align=0):
    inkline(text, x, y, w, t, "label", rust if light else gold, align, a, rise=18)


def disk(x, y, r, c, a):
    rect(x, y, 2 * r, 2 * r, c, a, r)


def ring(x, y, r, amount):
    disk(x, y, r * amount, gold, 0.55 * (1 - amount))
    disk(x, y, 10, ink, 0.88)
    disk(x, y, 6, gold, 1)


def photo(
    name,
    x,
    y,
    w,
    a=1,
    rot=(0, 0, 0),
    crop=(0, 0, 1, 1),
    matte=0,
    c=paper,
    shine=0,
    r=16,
    frame=False,
    cut=1,
):
    if g is None or a < 0.001:
        return
    tex = g.texture(name)
    h = w * tex.height * (crop[3] - crop[1]) / (tex.width * (crop[2] - crop[0]))
    wi = w + matte * 2
    he = h + matte * 2
    rect(x, y + 25, wi + 300, he + 300, "301706", a * 0.205, r + 18, rot, 3, 78)
    if frame:
        rect(x, y + 2, wi + 23, he + 23, "C3AB89", a, r + 10, rot, 4)
        rect(x, y, wi + 17, he + 17, "131110", a, r + 8, rot)
    if matte:
        rect(x, y, wi, he, c, a, r, rot)
    g.quad_draw(x, y, w, h, white, a, 1, 0 if matte else r, shine, rot, tex, crop, cut=cut)


def opening(t):
    surface(0)
    leaves(
        1470 - 45 * t,
        590 + 36 * t,
        2.76 - 0.188 * t,
        (0.56 - 0.08 * t, 0.28 * sin(0.44 * t), -0.88 + t * 0.049),
        0.94,
    )
    rect(960, 540, W, H, "060504", 0.23 + 0.68 * (1 - S(t / 1.25)))
    grow = ease(t / 1.52)
    rect(163 + 123 * grow, 293, 246 * grow, 2, gold, 0.9)
    disk(163 + 246 * grow, 293, 5, gold, 0.95)
    a = 1 - S((t - 3.43) / 0.65)
    inkline("Knowledge", 157, 458, 826, (t - 0.48) / 1.03, align=1, alpha=a)
    inkline("has a language.", 160, 636, 925, (t - 1.17) / 1.08, "italic", gold, 1, a)
    inkline("Understanding", 153, 460, 1070, (t - 3.91) / 1.08, align=1)
    inkline("shouldn’t have a barrier.", 162, 648, 1160, (t - 4.6) / 1.12, "italic", gold, 1)


def langs(t, vert=False, fast=False):
    surface(1)
    t = t if not fast else t * 1.45 + 0.23
    a = 1 - S((t - 5.04) / 0.67) if not fast else 1
    y0 = 565 if vert else 263
    step = 218 if vert else 177
    lines = [
        ("ENGLISH", "What is dengue?", "roman", 748, 137),
        ("HINDI", "डेंगू क्या है?", "hi", 470, 88),
        ("HINGLISH", "Dengue kya hota hai?", "italic", 914, 142),
        ("TAMIL", "டெங்கு என்றால் என்ன?", "ta", 940, 87),
    ]
    for i, (label, question, style, w, lw) in enumerate(lines):
        k = (t - 0.61 * i) / 1.32
        y = y0 + i * step
        off = (1 - ease(k)) * 160
        accent = rust if i == 2 else ink
        if vert:
            over(label, 540, y - 82, lw, k, True, a)
            inkline(question, 540 + off, y, w * 0.89, k, style, accent, alpha=a)
        else:
            over("0" + str(i + 1), 197, y, 36, k, True, a)
            inkline(label, 278, y, lw, k, "label", gray, 1, a)
            inkline(
                question, 567 + off, y, w, k, style, accent, 1, a, rot=(0, (1 - ease(k)) * 0.42, 0)
            )
            d = 1480 * ease(k)
            rect(180 + d * 0.5, y + 91, d, 1.6, "A88F75", 0.6 * a)
    if not fast:
        k = t - 5.27
        inkline("Four language modes.", 960, 350, 935, k, "roman", ink)
        inkline("One purpose.", 960, 499, 560, k - 0.32, "roman", ink)
        inkline("Understanding.", 956, 696, 1020, k - 1.06, "italic", rust)
    elif vert:
        inkline("Four language modes.", 540, 310, 768, t, "roman", ink)
        inkline("One purpose.", 540, 1460, 666, t - 2, "italic", rust)


def reveal(t):
    surface(0)
    leaves(970, 1140, 1.12, (0.33, -0.08, t * 0.03 - 0.47), 0.56)
    k = S(t / 4.05)
    shift = S((t - 3.67) / 1.96)
    w = 2070 - 820 * k - 206 * shift + 18 * sin(t * 0.9)
    x = 1210 - 250 * k + 285 * shift
    y = 738 - 202 * k
    photo(
        "cover",
        x,
        y,
        w,
        ease(t / 0.56),
        (0.07 * (1 - k), -0.68 + 0.73 * k + 0.18 * shift, -0.125 * (1 - k) + 0.028 * shift),
        shine=0.02 + t * 0.395 if t < 4.1 else 0,
        frame=True,
        r=25,
    )
    a = shift
    over("INTRODUCING", 109, 275, 234, (t - 4) / 1.15, a=a, align=1)
    inkline("BharatHealth", 99, 452, 606, (t - 4.13) / 1.05, "brand", cream, 1, a)
    inkline("AI.", 109, 594, 161, (t - 4.4) / 0.98, "italic", gold, 1, a)
    inkline("A multilingual, evidence-grounded", 110, 737, 546, t - 5.55, "body", cream, 1)
    inkline("health information platform.", 110, 788, 444, t - 5.74, "body", cream, 1)


def heading(text, t, w, light=True):
    inkline(text, W * 0.5, 142, w, t / 0.8, "roman", ink if light else cream)
    rect(W * 0.5, 234, 136 * ease(t / 0.74), 3, rust if light else gold, 0.86)


def demonstrate(t):
    surface(1)
    if t < 3.6:
        heading("Ask naturally.", t, 550)
        k = S((t - 1.03) / 0.98)
        photo(
            "assistant",
            960,
            684 + 110 * (1 - ease(t)),
            1260 + 250 * k,
            1 - k,
            (0, 0, 0),
            crop=(0, 0.12, 1, 0.824),
            frame=True,
        )
        # The filled live composer is revealed through an expanding mask.
        if k > 0:
            photo("input", 960, 605, 1500, k, matte=18)
            x = mix(242, 867, S((t - 1.88) / 1.24))
            rect((x + 878) * 0.5, 564, 878 - x, 64, "FFFAF2", k * (1 - S((t - 3.04) / 0.21)))
            rect(x, 559, 2.5, 35, rust, k * (1 - S((t - 3.04) / 0.21)))
            if t > 3.1:
                ring(1652, 659, 65, S((t - 3.1) / 0.47))
    elif t < 7.04:
        s = t - 3.6
        heading("Compare two conditions.", s, 916)
        photo(
            "pair",
            960,
            677 + 117 * (1 - ease(s / 0.68)),
            1250 + 65 * S(s / 3.73),
            ease(s / 0.6),
            crop=(0, 0, 1, 0.365),
            matte=38,
        )
    elif t < 9.94:
        s = t - 7.04
        heading("Continue the conversation.", s, 1005)
        photo(
            "focus",
            960,
            640 + 80 * (1 - ease(s / 0.75)),
            1300 + 85 * S(s / 3.42),
            ease(s / 0.6),
            crop=(0, 0, 1, 0.439),
            matte=48,
        )
    elif t < 12.05:
        s = t - 9.94
        heading("Ask about both.", s, 654)
        photo(
            "prev",
            960,
            662 + 74 * (1 - ease(s / 0.65)),
            1195 + 53 * S(s / 2.3),
            ease(s / 0.53),
            crop=(0, 0, 1, 0.485),
            matte=40,
        )
    else:
        s = t - 12.05
        inkline("In your", 125, 280, 407, s / 0.8, "roman", ink, 1)
        inkline("language.", 125, 421, 521, (s - 0.32) / 0.79, "italic", rust, 1)
        photo("hindi", 647, 742 + 75 * (1 - ease(s)), 962, ease(s), crop=(0, 0, 1, 0.388), matte=39)
        photo(
            "mobile",
            1500,
            563 + 180 * (1 - ease(s - 0.36)),
            411,
            ease(s - 0.36),
            rot=(0, 0.18 * (1 - S(s / 3)), 0.015),
            frame=True,
            r=32,
        )


def machinery(t):
    surface(0)
    final = S((t - 10.22) / 1.76)
    xx = mix(1363, 960, final)
    yy = 538 + 76 * final
    # Four etched plates. The query passes through safety before contextual retrieval.
    sep = 184 * (0.25 + 0.75 * ease(t / 1.63)) * (1 - final * 0.97)
    step = min(3, max(0, (t - 0.6) / 2.65))
    j = min(3, int(step))
    pulse = yy + (j + S(step - j) - 1.5) * sep
    a = 1 - 0.96 * final
    for j in range(66):
        h = (j * 7.13 + t * 0.22) % (2 * pi)
        rad = 254 + j * 3.3
        x = xx + cos(h) * rad
        y = yy + sin(h) * 124 + ((j * 193 - t * 51) % 880) - 440
        disk(x, y, (1.5 + j % 3) * 0.66, gold, 0.49 * a * (0.5 + 0.5 * sin(j + 1.7 * t)))
    rect(xx, yy, 2, sep * 4.14, "EDB058", 0.58 * a)
    for i in reversed(range(4)):
        c = S((t - 0.15 * i) / 1.4)
        ang = (1.12 + 0.2 * final + 0.10 * cos(t * 0.62), 0.12 * sin(t * 0.44), 0.03 * sin(t * 0.5))
        # Rotate around the plate normal inside the vertex shader.
        y = yy + (i - 1.5) * sep
        side = 506 + 56 * (1 - c) + 24 * sin(t * 0.5) - 48 * final
        power = max(0, 1 - abs(y - pulse) / 165)
        rect(xx, y + 9, side, side, "16120E", a * c, 30, ang, 8)
        rect(xx, y, side, side, cream, a * c, 30, ang, 5, power)
        if i > 0:
            rect(xx, y - sep * 0.50, 2, sep, gold, 0.87 * c * a)
    for r in [80, 48, 23, 10, 5]:
        disk(xx, pulse, r, cream if r < 11 else gold, a * min(1, 4 / r))
    for i, (label, sub, w, lw) in enumerate(
        [
            ("Guardrails.", "Check for urgent or unsafe requests.", 604, 594),
            ("Context.", "Resolve what “these” refers to.", 488, 491),
            ("Retrieval.", "Rank precomputed section vectors.", 546, 588),
            ("Evidence.", "Check sources and link the answer.", 554, 566),
        ]
    ):
        s = t - i * 2.65
        opacity = 1 - S((s - 2.25) / 0.43)
        if 0 <= s <= 2.71:
            over(f"0{i + 1}   /   PUBLIC ASSISTANT", 163, 343, 355, s / 0.53, a=opacity, align=1)
            inkline(label, 150, 515, w, s / 0.79, "italic", cream, 1, opacity)
            inkline(sub, 160, 673, lw, (s - 0.28) / 0.64, "body", cream, 1, opacity)
    inkline("Intelligence, grounded", 960, 413, 1080, t - 10.46, "roman")
    inkline("in evidence.", 960, 600, 680, t - 10.82, "italic", gold)


def sources(t):
    surface(1)
    k = S((t - 1.66) / 0.88)
    if k < 1:
        photo("focus", 960 - 440 * k, 572, 1500, 1 - k, crop=(0, 0, 1, 0.439), matte=58)
        over("OPEN A CITATION", 960, 155, 323, t / 0.64, True, 1 - k)
        x = 374 + 270 * (1 - S((t - 0.26) / 1.3))
        y = 627 + 173 * (1 - S((t - 0.26) / 1.3))
        ring(x, y, 72, S((t - 1.53) / 0.53))
    if k > 0:
        inkline("Not just answers.", 115, 383, 760, t - 1.85, "roman", ink, 1)
        inkline("Evidence you", 114, 528, 620, t - 2.16, "italic", rust, 1)
        inkline("can explore.", 114, 660, 563, t - 2.34, "italic", rust, 1)
        photo("source", mix(2090, 1374, k), 533, 750, k, crop=(0, 0.025, 1, 0.531), r=9)
    if t > 5.42:
        s = t - 5.42
        b = S(s / 0.43)
        rect(960, 540, 1920, 1080, "171510", b)
        over("SYNTHETIC SAFETY EXAMPLE", 960, 140, 461, s / 0.65)
        inkline("Designed with deterministic safeguards.", 960, 292, 1360, (s - 0.1) / 0.7, alpha=b)
        photo(
            "safe",
            960,
            669 + 65 * (1 - ease(s)),
            1290,
            b,
            crop=(0, 0, 1, 0.737),
            matte=44,
            c="171410",
        )
        inkline(notice, 960, 1000, 831, s - 0.37, "body", cream)


def result(t, vert=False):
    surface(0)
    x = 540 if vert else 960
    over("LOCAL RESEARCH    /    RECALL@3", x, 264 if vert else 149, 501, t / 0.62)
    inkline(
        "75 held-out retrieval questions", x, 383 if vert else 267, 853 if vert else 846, t - 0.16
    )
    if vert:
        xx = [540, 540]
        yy = [597, 1296]
    else:
        xx = [517, 1403]
        yy = [490, 490]
    for i, (label, value, w) in enumerate(
        [("Direct E5", "90.67%", 160), ("IndicTrans2 + E5", "98.67%", 265)]
    ):
        k = (t - (0.5 if not i else 3.32)) / 0.9
        inkline(value, xx[i], yy[i], 565, k, "roman", cream if i == 0 else gold)
        inkline(label, xx[i], yy[i] + 131, w, k - 0.13, "body", cream)
    if not vert:
        k = ease((t - 2.68) / 0.94)
        rect(895 + 65 * k, 490, 130 * k, 3, gold, k)
        for r in [-0.76, 0.76]:
            rect(883 + 130 * k, 490 + 12 * (1 if r < 0 else -1), 36 * k, 3, gold, k, rot=(0, 0, r))
    for j in range(75):
        highlight = j >= 68 and j < 74
        r = ease((t - 0.61 - j * 0.019) / 0.48)
        xj = x + ((j % 15) - 7) * (49 if vert else 56)
        yj = (823 if vert else 733) + (j // 15) * 42
        light = ease((t - 4.07 - (j - 68) * 0.3) / 0.36) if highlight else 0
        if j < 68:
            disk(xj, yj, 10 * r, cream, 0.95)
        else:
            disk(xj, yj, 10 * r, "BDAF97", 0.87)
            disk(xj, yj, 7 * r, "211C18", 1)
            if highlight:
                disk(xj, yj, 13 * light, gold, 1)
                disk(xj, yj, 36 * light, gold, (1 - light) * 0.7)
    inkline(
        "Retrieval benchmark only. Not clinical accuracy.",
        x,
        1590 if vert else 995,
        761,
        t - 0.42,
        "body",
        cream,
    )
    inkline(
        "Six more top-three hits.", x, 1094 if vert else 945, 426, (t - 5.61) / 0.6, "body", gold
    )


def closing(t, vert=False, fast=False):
    surface(0)
    z = 1.37 + 0.22 * cos(0.69 * t)
    leaves(
        W * 0.5,
        H * (0.76 + 0.38 * S(t / 3.2)),
        z,
        (0.26, 0.23, -0.54 + 0.045 * t),
        0.56 - 0.28 * S(t / 3.6),
    )
    x = W / 2
    k = t * 1.7 if fast else t
    brand(x, 535 if vert else 311, 790 if vert else 895, k / 0.98)
    inkline(
        "Built around evidence.",
        x,
        847 if vert else 544,
        786 if vert else 771,
        k - 0.73,
        "roman",
        cream,
    )
    inkline(
        "Designed for understanding.",
        x,
        978 if vert else 654,
        902 if vert else 988,
        k - 1.08,
        "italic",
        gold,
    )
    over("EXPLORE IT TODAY", x, 1218 if vert else 797, 295, k - 2.21)
    inkline(url, x, 1320 if vert else 873, 807 if vert else 743, k - 2.58, "body")
    if vert:
        inkline("Educational research prototype.", x, 1540, 610, k - 2.5, "body")
        inkline("Not clinically validated.", x, 1600, 440, k - 2.56, "body")
    else:
        inkline(notice, x, 1002, 857, k - 2.52, "body")


def keyart(vert=False):
    surface(0)
    leaves(W * 0.49, H * 0.93, 1.6, (0.25, -0.12, -0.47), 0.74)
    if vert:
        brand(540, 254, 630, 2)
        inkline("Understanding,", 540, 548, 892, 1)
        inkline("without barriers.", 540, 712, 883, 1, "italic", gold)
        photo("cover", 540, 1237, 913, rot=(0.02, 0.14, -0.034), frame=True)
        inkline(url, 540, 1710, 742, 1, "body")
    else:
        brand(360, 230, 486, 2)
        inkline("Understanding,", 98, 493, 847, 1, align=1)
        inkline("without barriers.", 100, 661, 823, 1, "italic", gold, 1)
        inkline(url, 115, 841, 619, 1, "body", cream, 1)
        photo("cover", 1440, 554, 833, rot=(0.04, 0.42, -0.05), frame=True, shine=0.08)


def flagship(t):
    if t < 8.35:
        opening(t)
    elif t < 17.4:
        langs(t - 8.35)
    elif t < 27.6:
        reveal(t - 17.4)
    elif t < 43.6:
        demonstrate(t - 27.6)
    elif t < 57.6:
        machinery(t - 43.6)
    elif t < 67.2:
        sources(t - 57.6)
    elif t < 76.8:
        result(t - 67.2)
    else:
        closing(t - 76.8)
    for end, c in [
        (8.35, "F7EFE1"),
        (17.4, "0D0C0B"),
        (27.6, paper),
        (43.6, "12110D"),
        (57.6, paper),
        (67.2, "16120E"),
        (76.8, "0E0C09"),
    ]:
        if end - 0.49 < t < end + 0.16:
            if t < end:
                rect(960, 540, W, H, c, 1, mode=6, param=1.16 * S((t - end + 0.49) / 0.49) - 0.08)
            else:
                rect(960, 540, W, H, c, 1 - S((t - end) / 0.16))


def vertical(t):
    if t < 2.5:
        surface(0)
        leaves(530, 1232, 2.38 - 0.3 * t, (0.48, 0.18, -0.83), 0.93)
        brand(540, 314, 510, t * 2.35)
        inkline("Knowledge", 540, 726, 760, (t - 0.15) * 1.8)
        inkline("has a language.", 540, 931, 845, (t - 0.42) * 1.65, "italic", gold)
    elif t < 6.6:
        langs(t - 2.5, True, True)
    elif t < 10.3:
        k = t - 6.6
        surface(0)
        leaves(710, 1610, 1.58, (0.28, -0.16, -0.62 + 0.06 * k), 0.82)
        brand(540, 403, 795, k * 1.45)
        inkline("Multilingual health information", 540, 666, 890, k - 0.37)
        inkline("grounded in evidence.", 540, 776, 674, k - 0.56, "italic", gold)
        photo(
            "cover",
            540,
            1235 + 153 * (1 - ease(k)),
            890 + 100 * (1 - S(k / 2.65)),
            ease(k / 0.64),
            rot=(0.12, -0.55 + 0.67 * S(k / 2.65), -0.027),
            frame=True,
        )
    elif t < 27:
        s = t - 10.3
        if t < 13.7:
            surface(1)
            inkline("Ask naturally.", 540, 256, 646, s / 0.8, "roman", ink)
            q = S((s - 0.97) / 0.46)
            photo("portrait", 540, 1020 + 75 * (1 - ease(s)), 644, 1, frame=True, r=52)
            if q > 0:
                photo("composing", 540, 1020, 644, q, r=52)
                if s > 2.6:
                    ring(766, 1138, 93, S((s - 2.6) / 0.65))
        elif t < 17.5:
            s = t - 13.7
            surface(1)
            inkline("Compare.", 540, 265, 482, s / 0.67, "roman", ink)
            photo(
                "pairphone",
                540,
                1000 + 130 * (1 - ease(s)),
                796 + 24 * S(s / 3.8),
                ease(s / 0.42),
                crop=(0, 0, 1, 0.781),
                frame=True,
                r=33,
            )
        elif t < 21.5:
            s = t - 17.5
            surface(1)
            inkline("Ask a follow-up.", 540, 273, 740, s / 0.69, "roman", ink)
            photo(
                "focusphone",
                540,
                1000 + 122 * (1 - ease(s)),
                798,
                ease(s / 0.5),
                crop=(0, 0, 1, 0.794),
                frame=True,
                r=33,
            )
            if s > 2.82:
                ring(337, 923, 98, S((s - 2.82) / 0.86))
        elif t < 24.5:
            s = t - 21.5
            surface(1)
            inkline("Open the source.", 540, 280, 758, s / 0.61, "roman", ink)
            photo(
                "refphone",
                540,
                1015 + 211 * (1 - ease(s / 0.88)),
                753,
                ease(s / 0.53),
                crop=(0, 0.15, 1, 0.958),
                frame=True,
                r=33,
            )
        else:
            s = t - 24.5
            surface(0)
            inkline("In your language.", 540, 265, 765, s / 0.75, "italic", gold)
            photo("mobile", 540, 985 + 91 * (1 - ease(s)), 634, ease(s / 0.51), frame=True, r=49)
    elif t < 33:
        result((t - 27) * 1.37, True)
    else:
        closing(t - 33, True, True)


def teaser(t):
    if t < 2.65:
        opening(0.27 + t * 1.14)
    elif t < 5.34:
        langs((t - 2.65) * 1.19, False, True)
    elif t < 8:
        s = t - 5.34
        surface(0)
        leaves(1170, 930, 1.47, (0.42, 0.33, -0.49), 0.81)
        brand(491, 391, 722, s * 1.38)
        inkline("Health information", 132, 606, 670, s - 0.25, "roman", cream, 1)
        inkline("in four language modes.", 132, 725, 676, s - 0.46, "italic", gold, 1)
        photo(
            "cover",
            1371,
            549,
            850 + 90 * (1 - S(s / 2.43)),
            ease(s / 0.54),
            (0.06, -0.53 + 0.72 * S(s / 2.4), -0.04),
            frame=True,
        )
    elif t < 10.6:
        s = t - 8
        surface(1)
        heading("Ask naturally.", s, 590)
        photo(
            "pair",
            960,
            656 + 90 * (1 - ease(s)),
            1300 + 50 * S(s / 2.6),
            ease(s / 0.51),
            crop=(0, 0, 1, 0.365),
            matte=38,
        )
    else:
        closing(t - 10.6, False, True)


cuts = dict(
    master=(flagship, 87, "Official-Launch-Film"),
    vertical=(vertical, 39, "Vertical-Launch"),
    teaser=(teaser, 15, "Teaser"),
)


def setup(mode):
    global W, H
    W, H = (1080, 1920) if mode == "vertical" else (1920, 1080)
    return cuts[mode]


def run():
    global g
    for mode in cuts:
        func, n, _ = setup(mode)
        for i in range(n * 5):
            func(i / 5)
    keyart()
    keyart(True)
    typeplates.shape(items)
    mode = sys.argv[1]
    func, n, file = setup(mode)
    scale = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    width, height = W * scale, H * scale
    g = Stage(width, height)

    def frame(t, poster=False):
        g.begin(t)
        if poster:
            keyart(mode == "vertical")
        else:
            func(t)
        return g.pixels()

    if len(sys.argv) > 3:
        for v in sys.argv[3:]:
            poster = v == "poster"
            buf = frame(0 if poster else float(v), poster)
            pic = Image.frombytes("RGBA", (width, height), buf).convert("RGB")
            if poster:
                Path("posters").mkdir(exist_ok=True)
                pic.save(
                    "posters/BharatHealth-AI-"
                    + ("Vertical-" if mode == "vertical" else "")
                    + "Poster.png"
                )
            pic.thumbnail((960, 960))
            pic.save(f"work/{mode}-{v}.jpg", quality=95)
        return
    Path("renders").mkdir(exist_ok=True)
    args = [
        get_ffmpeg_exe(),
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        f"{width}x{height}",
        "-r",
        "30",
        "-i",
        "pipe:0",
        "-i",
        f"stems/{mode}/mix.wav",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "16",
        "-threads",
        "8",
        "-profile:v",
        "high",
        "-g",
        "60",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-ar",
        "48000",
        "-movflags",
        "+faststart",
        "-metadata",
        "title=BharatHealth AI | Understanding, without barriers.",
        f"renders/BharatHealth-AI-{file}.mp4",
    ]
    proc = subprocess.Popen(args, stdin=subprocess.PIPE)
    start = time.perf_counter()
    for i in range(n * 30):
        proc.stdin.write(frame(i / 30))
        if i % 150 == 0:
            print(i, n * 30, round(time.perf_counter() - start, 2), flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("Encoding failed")
    print("Rendered", file, n, "seconds in", round(time.perf_counter() - start, 2))


if __name__ == "__main__":
    run()
