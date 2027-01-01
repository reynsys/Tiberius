#!/usr/bin/env python3
"""The turning Tiberius ring as 60 see-through pictures (2 seconds, seamless), for the title cards of the film.
Usage: make-tiberius-ring.py <output folder>     Needs: python pillow"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFilter, ImageFont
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

if __name__ == "__main__":
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor(6, initializer=start) as p: list(p.map(frame, [(i, out) for i in range(N)], chunksize=5))
