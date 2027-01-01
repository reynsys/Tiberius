#!/usr/bin/env python3
"""Tiberius start-up animation (Plymouth, two-step plugin, which every distribution ships): a turning HUD ring, the
name plate, a launch bar and the password box for encrypted disks.
Usage: make-tiberius-plymouth.py <output folder, its name must be Tiberius>     Needs: python pillow, numpy"""
import math, os, shutil, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
TEAL, BRIGHT, DIM, WHITE, ORANGE = (34, 211, 197), (94, 234, 219), (20, 84, 95), (217, 246, 243), (242, 140, 56)
N, K, Z = 60, 3, 440                                    # frames (Plymouth plays the set in 2 seconds, seamless), drawing scale, size in pixels

def font(size, w=500):
    f = ImageFont.truetype(here + "/sources/fonts/Oxanium.ttf", round(size)); f.set_variation_by_axes([w]); return f
def layer(): return Image.new("RGBA", (Z * K, Z * K))
def arc(d, r, a, b, col, w):
    c = Z * K / 2; r *= K; d.arc([c - r, c - r, c + r, c + r], a - 90, b - 90, fill=col, width=round(w * K))
def at(r, a):
    a = math.radians(a - 90); return Z * K / 2 + r * K * math.cos(a), Z * K / 2 + r * K * math.sin(a)
def glow(im, s):                                        # soft light round the bright parts
    g = im.filter(ImageFilter.GaussianBlur(s * K)); g.putalpha(g.getchannel("A").point(lambda v: min(255, int(v * 1.1))))
    return Image.alpha_composite(g, im)

def layers():
    L = {}
    d = ImageDraw.Draw(im := layer())                   # still: dark disc, big marks
    c = Z * K / 2
    d.ellipse([c - 150 * K, c - 150 * K, c + 150 * K, c + 150 * K], fill=(6, 19, 26, 235))
    for i in range(12): d.line([at(186, i * 30), at(199, i * 30)], fill=WHITE, width=round(2.4 * K))
    L["still"] = im
    d = ImageDraw.Draw(im := layer())                   # 60 fine marks
    for i in range(60): d.line([at(186, i * 6 + 3), at(192, i * 6 + 3)], fill=(*TEAL, 170), width=round(1.6 * K))
    L["marks"] = im
    d = ImageDraw.Draw(im := layer())                   # wide segments, three times the same
    for k in (0, 120, 240):
        for a, b in ((0, 46), (54, 74), (82, 112)):
            arc(d, 144, k + a, k + b, (*DIM, 255), 25); arc(d, 145.5, k + a, k + b, (79, 182, 191, 255), 2)
    L["wide"] = im
    d = ImageDraw.Draw(im := layer())                   # bright ring, four times the same
    for k in range(4): arc(d, 102, k * 90, k * 90 + 78, BRIGHT, 8)
    L["bright"] = glow(im, 3)
    d = ImageDraw.Draw(im := layer())                   # outer arcs
    for k in (0, 180): arc(d, 212, k, k + 46, BRIGHT, 6); arc(d, 213, k + 54, k + 64, ORANGE, 9)
    L["outer"] = glow(im, 3)
    d = ImageDraw.Draw(im := layer())                   # middle with the logo
    d.ellipse([c - 79 * K, c - 79 * K, c + 79 * K, c + 79 * K], fill=(7, 22, 29, 255), outline=TEAL, width=round(1.8 * K))
    q = lambda pts: [(c + x * K, c + (y - 14) * K) for x, y in pts]
    hexa = q([(-11, -29), (11, -29), (31, 6), (21, 24), (-21, 24), (-31, 6)]); mark = layer(); m = ImageDraw.Draw(mark)
    m.line(hexa + hexa[:2], fill=ORANGE, width=round(5.4 * K), joint="curve"); m.polygon(q([(0, -12), (12, 9), (-12, 9)]), fill=ORANGE)
    im = Image.alpha_composite(im, glow(mark, 3)); d = ImageDraw.Draw(im)
    d.text((c, c + 36 * K), "TIBERIUS", font=font(19 * K), fill=WHITE, anchor="mm")
    L["middle"] = im
    return L

def frame(args):
    i, out = args; t = i / N; L = layers.cache
    im = L["still"].copy()
    # each layer turns by its own repeat angle, so the last picture runs into the first
    for name, turn in (("marks", -12), ("wide", 120), ("bright", -90), ("outer", 180)):
        im = Image.alpha_composite(im, L[name].rotate(-turn * t, Image.BICUBIC))
    d = ImageDraw.Draw(im, "RGBA")                      # two comets of orange marks running round
    for k in range(60):
        behind = (t * 30 - k) % 30
        x, y = at(170, k * 6); s = 4.2 * K
        col = (*ORANGE, int(255 * (1 - behind / 16))) if behind < 16 else (*DIM, 190)
        over = Image.new("RGBA", (round(2 * s) + 2,) * 2); ImageDraw.Draw(over).polygon([(s, 0), (2 * s, s), (s, 2 * s), (0, s)], fill=col)
        im.alpha_composite(over, (round(x - s), round(y - s)))
    im = Image.alpha_composite(im, L["middle"])
    im.resize((Z, Z), Image.LANCZOS).quantize(160, method=Image.FASTOCTREE).save(f"{out}/throbber-{i + 1:04d}.png", optimize=True)
def start(): layers.cache = layers()

def small(out):
    k = 4
    def pic(name, w, h, draw):
        im = Image.new("RGBA", (w * k, h * k)); draw(ImageDraw.Draw(im), im); im.resize((w, h), Image.LANCZOS).save(f"{out}/{name}.png")
    S = lambda pts: [(x * k, y * k) for x, y in pts]
    def scene(d, im):                                   # 1280 x 700, so it also fits small laptop screens
        T = lambda x, y, t, z=13, col=TEAL, a="lm", w=500: d.text((x * k, y * k), t, font=font(z * k, w), fill=col, anchor=a)
        L = lambda pts, col, w: d.line(S(pts), fill=col, width=round(w * k), joint="curve")
        R = lambda x, y, w, h, col: d.rectangle(S([(x, y), (x + w, y + h)]), fill=col)
        L([(10, 14), (430, 14), (456, 40), (824, 40), (850, 14), (1270, 14)], (31, 95, 106), 4)
        T(640, 21, "TIBERIUS // SYSTEM START", 15, BRIGHT, "mm")
        for s in (0, 1):
            X = (lambda v: 1280 - v) if s else (lambda v: v); near, far = ("rm", "lm") if s else ("lm", "rm")
            o = [(X(40), 250), (X(60), 230), (X(300), 230), (X(320), 250), (X(320), 400), (X(296), 424), (X(40), 424)]
            d.polygon(S(o), fill=(6, 19, 25, 210)); L(o + o[:1], (29, 120, 130), 2)
            T(X(66), 246, "SHIP // STATUS" if s else "NAV // ASTRO", 12, TEAL, near)
            for q in range(4): x = X(200 + q * 12); d.polygon(S([(x, 240), (x + 4, 240), (x - 3, 252), (x - 7, 252)]), fill=WHITE if q < 2 else DIM)
            for row, runs in enumerate(((24, 10, 30, 22, 26, 34), (30, 26, 10, 22, 18, 40), (18, 30, 14, 26, 24, 20), (30, 12, 22, 34, 26, 16))):
                x = 56
                for n, w in enumerate(runs): a, b = X(x), X(x + w); R(min(a, b), 264 + row * 11, w, 4, ORANGE if (n * 3 + row) % 5 == 2 else WHITE); x += w + 6
            L([(X(40), 312), (X(320), 312)], DIM, 1)
            rows = (("HULL", "97.8%"), ("SHIELD", "75%"), ("WARP", "3.42"), ("DECK", "ALL CLEAR")) if s else (("HDG", "280.6°"), ("VEL", "0.822 c"), ("R.A.", "14h29m45s"), ("DEC", "-62°40'45\""))
            for n, (key, val) in enumerate(rows):
                T(960 + 24 if s else 58, 332 + n * 23, key, 13, TEAL); T(1240 - 20 if s else 302, 332 + n * 23, val, 13, ORANGE if n == 1 else WHITE, "rm", 600)
            L([(X(10), 620), (X(170), 620), (X(212), 662), (X(300), 662)], WHITE, 3); R(X(300) - 5, 658, 10, 8, ORANGE)
            T(X(34), 642, "DOCK-A" if s else "DOCK-C", 12, WHITE, near); T(X(34), 660, "22x" if s else "18x", 12, WHITE, near)
            cx, cy = X(132), 656
            d.ellipse(S([(cx - 20, cy - 20), (cx + 20, cy + 20)]), outline=WHITE, width=2 * k)
            for a in (20, 140, 260): d.arc(S([(cx - 13, cy - 13), (cx + 13, cy + 13)]), a, a + 80, fill=BRIGHT, width=4 * k)
            d.ellipse(S([(cx - 4, cy - 4), (cx + 4, cy + 4)]), fill=ORANGE)
    pic("watermark", 1280, 700, scene)
    def entry(d, im):
        o = S([(1, 1), (339, 1), (339, 32), (328, 43), (1, 43)]); d.polygon(o, fill=(13, 42, 51, 255)); d.line(o + o[:1], fill=TEAL, width=2 * k); d.rectangle(S([(1, 1), (6, 43)]), fill=ORANGE)
    pic("entry", 340, 44, entry)
    def box(d, im):                                     # panel behind the password field
        o = S([(26, 2), (594, 2), (618, 26), (618, 214), (594, 238), (26, 238), (2, 214), (2, 26)])
        d.polygon(o, fill=(6, 19, 25, 235)); d.line(o + o[:1], fill=(29, 143, 150), width=3 * k)
        d.line(S([(8, 32), (32, 8)]), fill=BRIGHT, width=4 * k); d.line(S([(588, 232), (612, 208)]), fill=ORANGE, width=4 * k)
        d.polygon(S([(40, 22), (220, 22), (220, 42), (210, 52), (40, 52)]), fill=WHITE); d.text((54 * k, 37.5 * k), "ACCESS REQUIRED", font=font(17 * k, 700), fill=(11, 32, 39), anchor="lm")
        for i in range(8): d.polygon(S([(446 + i * 17, 26), (455 + i * 17, 26), (445 + i * 17, 48), (436 + i * 17, 48)]), fill=WHITE if i < 3 else DIM)
    pic("box", 620, 240, box)
    pic("bullet", 12, 12, lambda d, im: d.polygon(S([(6, 0), (12, 6), (6, 12), (0, 6)]), fill=ORANGE))
    def lock(d, im):
        d.arc(S([(9, 3), (25, 25)]), 180, 360, fill=BRIGHT, width=3 * k); d.line(S([(10.5, 14), (10.5, 20)]), fill=BRIGHT, width=3 * k); d.line(S([(23.5, 14), (23.5, 20)]), fill=BRIGHT, width=3 * k)
        d.polygon(S([(5, 19), (29, 19), (29, 35), (24, 40), (5, 40)]), fill=BRIGHT); d.rectangle(S([(15, 26), (19, 33)]), fill=(7, 24, 31, 255))
    pic("lock", 34, 44, lock)
    pic("capslock", 30, 30, lambda d, im: (d.polygon(S([(15, 3), (27, 15), (20, 15), (20, 21), (10, 21), (10, 15), (3, 15)]), fill=ORANGE), d.rectangle(S([(10, 24), (20, 27)]), fill=ORANGE)))

if __name__ == "__main__":
    out = os.path.abspath(sys.argv[1]); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    small(out)
    with ProcessPoolExecutor(6, initializer=start) as p: list(p.map(frame, [(i, out) for i in range(N)], chunksize=5))
    modes = "".join(f"\n[{m}]\nUseAnimation=true\nUseEndAnimation=false\nUseFirmwareBackground=false\n{x}" for m, x in (
        ("boot-up", "UseProgressBar=true\n"), ("shutdown", ""), ("reboot", ""),
        ("updates", "SuppressMessages=true\nProgressBarShowPercentComplete=true\nUseProgressBar=true\nTitle=Installing updates...\nSubTitle=Do not turn off your computer\n"),
        ("system-upgrade", "SuppressMessages=true\nProgressBarShowPercentComplete=true\nUseProgressBar=true\nTitle=Upgrading the system...\nSubTitle=Do not turn off your computer\n"),
        ("firmware-upgrade", "SuppressMessages=true\nProgressBarShowPercentComplete=true\nUseProgressBar=true\nTitle=Upgrading firmware...\nSubTitle=Do not turn off your computer\n")))
    with open(f"{out}/Tiberius.plymouth", "w") as f:
        f.write(f"""[Plymouth Theme]
Name=Tiberius
Description=Sci-fi HUD start-up animation in teal and orange, by Rey Osman
ModuleName=two-step

[two-step]
Font=Oxanium 12
TitleFont=Oxanium 24
ImageDir=/usr/share/plymouth/themes/Tiberius
DialogHorizontalAlignment=.5
DialogVerticalAlignment=.5
HorizontalAlignment=.5
VerticalAlignment=.5
WatermarkHorizontalAlignment=.5
WatermarkVerticalAlignment=.5
Transition=none
TransitionDuration=0.0
BackgroundStartColor=0x0b1f28
BackgroundEndColor=0x03080c
ProgressBarHorizontalAlignment=.5
ProgressBarVerticalAlignment=.81
ProgressBarWidth=360
ProgressBarHeight=8
ProgressBarBackgroundColor=0x14343d
ProgressBarForegroundColor=0xf28c38
MessageBelowAnimation=true
{modes}""")
    shutil.copy(here + "/sources/fonts/OFL.txt", out + "/OFL-Oxanium.txt"); shutil.copy(root + "/LICENSE", out + "/LICENSE")
    print("Plymouth theme written to", out)
