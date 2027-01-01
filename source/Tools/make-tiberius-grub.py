#!/usr/bin/env python3
"""Tiberius GRUB theme: draws the background, HUD ring, menu frame, selection bar and system plates, makes the fonts
and writes theme.txt, for one screen height.
Usage: make-tiberius-grub.py <output folder> [1080|1440|2160]
Needs: inkscape and python pillow."""
import math, os, random, shutil, struct, subprocess, sys, tempfile, time
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
out = os.path.abspath(sys.argv[1]); H = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
S = H / 1080; W = H * 16 // 9
TEAL, BRIGHT, DIM, WHITE, ORANGE, DARK = "#22d3c5", "#5eeadb", "#14545f", "#d9f6f3", "#f28c38", "#050d12"
px = lambda v: max(1, round(v * S))
shutil.rmtree(out, ignore_errors=True); os.makedirs(out + "/icons")
tmp = tempfile.mkdtemp()

# --- fonts: GRUB's own PF2 format, written straight from the variable Oxanium at a fixed weight
from PIL import Image, ImageFont
def font(weight, size):
    s = px(size); name = f"Tiberius {weight} {s}"
    f = ImageFont.truetype(here + "/sources/fonts/Oxanium.ttf", s); f.set_variation_by_axes([{"Regular": 500, "Bold": 650}[weight]])
    ranges = [(0x20, 0x7f), (0xa0, 0x180), (0x2010, 0x2027), (0x20ac, 0x20ad)]
    blank = bytes(f.getmask("\uffff", "1")); glyphs = []; asc = desc = maxw = maxh = 0
    for cp in (c for r in ranges for c in range(*r)):
        ch = chr(cp); m = f.getmask(ch, "1"); w, h = m.size; bits = bytes(m); adv = round(f.getlength(ch))
        if bits == blank and ch not in " \xa0": continue            # not in the font: GRUB uses its own letter
        if not w or not h or not any(bits): w = h = 0; bits = b""; x = y = 0
        else:
            x0, y0, x1, y1 = f.getbbox(ch, "1", anchor="ls"); x, y = round(x0), -round(y0) - h
            asc, desc = max(asc, y + h), max(desc, -y)
        maxw, maxh = max(maxw, w), max(maxh, h)
        row = "".join("1" if v else "0" for v in bits); row += "0" * (-len(row) % 8)
        glyphs.append((cp, struct.pack(">HHhhh", w, h, x, y, adv) + bytes(int(row[i:i + 8], 2) for i in range(0, len(row), 8))))
    sec = lambda n, d: n + struct.pack(">I", len(d)) + d
    u16 = lambda v: struct.pack(">H", v)
    d = (sec(b"FILE", b"PFF2") + sec(b"NAME", name.encode() + b"\0") + sec(b"FAMI", b"Tiberius\0") + sec(b"WEIG", b"normal\0") + sec(b"SLAN", b"normal\0")
         + sec(b"PTSZ", u16(s)) + sec(b"MAXW", u16(maxw)) + sec(b"MAXH", u16(maxh)) + sec(b"ASCE", u16(asc)) + sec(b"DESC", u16(desc)))
    at = len(d) + 8 + 9 * len(glyphs) + 8; ix = data = b""
    for cp, g in glyphs: ix += struct.pack(">IBI", cp, 0, at + len(data)); data += g
    with open(f"{out}/tiberius-{weight.lower()}-{s}.pf2", "wb") as o: o.write(d + sec(b"CHIX", ix) + b"DATA\xff\xff\xff\xff" + data)
    return name
F_ITEM, F_SEL, F_SMALL, F_COUNT = font("Regular", 19), font("Bold", 19), font("Regular", 16), font("Bold", 24)
jobs, cuts = [], []
with open(tmp + "/fonts.conf", "w") as f:
    f.write(f'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><dir>{here}/sources/fonts</dir><cachedir>{tmp}/c</cachedir></fontconfig>')
env = dict(os.environ, FONTCONFIG_FILE=tmp + "/fonts.conf")

def svg(name, w, h, body):
    """draws in 1080p units, saved at the real size"""
    p = f"{tmp}/{name.replace('/', '_')}.svg"
    with open(p, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{px(w)}" height="{px(h)}" viewBox="0 0 {w} {h}"><defs>'
                '<filter id="g" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="5" result="b"/>'
                '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
                '<radialGradient id="bg" cx="30%" cy="50%" r="75%"><stop offset="0" stop-color="#0f2a35"/>'
                f'<stop offset=".5" stop-color="#08171e"/><stop offset="1" stop-color="#03080c"/></radialGradient></defs>{body}</svg>')
    jobs.append(f"file-open:{p};export-type:png;export-filename:{out}/{name}.png;export-width:{px(w)};export-height:{px(h)};export-do;file-close")
def text(x, y, s, size=16, fill=TEAL, anchor="start", bold=False, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="Oxanium" font-weight="{700 if bold else 500}" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>')
def line(pts, col=TEAL, w=2, op=1, extra=""):
    return f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}" {extra}/>'
def poly(pts, col, op=1, extra=""):
    return f'<polygon points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="{col}" opacity="{op}" {extra}/>'
def rect(x, y, w, h, col, op=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}" opacity="{op}"/>'
def polar(c, r, a):
    a = math.radians(a - 90); return c + r * math.cos(a), c + r * math.sin(a)
def arc(c, r, a, b, col, w, op=1):
    (x1, y1), (x2, y2) = polar(c, r, a), polar(c, r, b)
    return f'<path d="M{x1:.2f},{y1:.2f} A{r},{r} 0 {int(b - a > 180)} 1 {x2:.2f},{y2:.2f}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}"/>'

# --- background: only straight lines and stars, so it may be stretched to other screen shapes
rnd = random.Random(47)
b = [f'<rect width="1920" height="1080" fill="url(#bg)"/>']
for x in range(0, 1920, 48):
    for y in range(0, 1080, 48): b.append(rect(x, y, 1.5, 1.5, TEAL, .10))
for _ in range(70):
    b.append(f'<circle cx="{rnd.randint(20, 1900)}" cy="{rnd.randint(20, 1060)}" r="{rnd.choice([1, 1.5, 2, 3])}" fill="{rnd.choice([TEAL, TEAL, TEAL, ORANGE])}" opacity="{rnd.uniform(.25, .7):.2f}"/>')
b += [line([(76, 10), (1844, 10)], TEAL, 1, .25),
      line([(76, 36), (702, 36), (742, 74), (1178, 74), (1218, 36), (1844, 36)], "#1f5f6a", 6),
      text(960, 50, "TIBERIUS // BOOT CONTROL", 17, BRIGHT, "middle", extra='letter-spacing="3"')]
for s in (0, 1):                                            # both bottom corners
    X = (lambda v: 1920 - v) if s else (lambda v: v); an = "end" if s else "start"
    b += [line([(X(76), 950), (X(330), 950), (X(394), 1014), (X(470), 1014)], WHITE, 4, 1, 'filter="url(#g)"'),
          rect(X(470) - (0 if s else 0) - 5, 1010, 10, 8, ORANGE),
          f'<circle cx="{X(250)}" cy="1006" r="28" fill="none" stroke="{WHITE}" stroke-width="2.5"/>',
          f'<g transform="translate({X(250) - 250},0)">' + "".join(
              f'<path d="M{250 + 17 * math.cos(math.radians(a)):.1f},{1006 + 17 * math.sin(math.radians(a)):.1f} A17,17 0 0 1 {250 + 17 * math.cos(math.radians(a + 80)):.1f},{1006 + 17 * math.sin(math.radians(a + 80)):.1f}" fill="none" stroke="{BRIGHT}" stroke-width="5"/>' for a in (20, 140, 260))
          + f'<circle cx="250" cy="1006" r="5" fill="{ORANGE}"/></g>',
          text(X(112), 986, "DOCK-A" if s else "DOCK-C", 16, WHITE, an), text(X(112), 1010, "22x" if s else "18x", 16, WHITE, an)]
svg("background", 1920, 1080, "".join(b))

# --- ring: the wallpaper's centre piece; the countdown marks are drawn by GRUB on radius ~228
c = 300; b = [f'<circle cx="{c}" cy="{c}" r="205" fill="#06131a"/>', f'<circle cx="{c}" cy="{c}" r="284" fill="none" stroke="{DIM}" stroke-width="2" opacity=".8"/>']
for i in range(120):
    a = i * 3; big = i % 10 == 0
    if 100 < a % 360 < 128 or 232 < a % 360 < 260: continue
    (x1, y1), (x2, y2) = polar(c, 250, a), polar(c, 268 if big else 259, a)
    b.append(line([(f"{x1:.1f}", f"{y1:.1f}"), (f"{x2:.1f}", f"{y2:.1f}")], WHITE if big else TEAL, 3 if big else 2, 1 if big else .6))
for a1, a2 in ((-18, 30), (38, 72), (96, 158), (178, 214), (220, 244), (252, 310), (316, 334)):
    b += [arc(c, 178, a1, a2, DIM, 34), arc(c, 194, a1, a2, "#4fb6bf", 2.5)]
b.append('<g filter="url(#g)">')
for a1, a2 in ((0, 78), (90, 168), (182, 262), (274, 350)): b.append(arc(c, 134, a1, a2, BRIGHT, 11))
b += ["</g>",
      f'<circle cx="{c}" cy="{c}" r="106" fill="#07161d" stroke="{TEAL}" stroke-width="2.5"/>']
for a in (45, 135, 225, 315):
    x, y = polar(c, 117, a); b.append(f'<path d="M0,-7 L7,6 L-7,6 Z" fill="{BRIGHT}" transform="translate({x:.1f},{y:.1f}) rotate({a})"/>')
b += [f'<path d="M286,218 L314,218 L341,265 L327,289 L273,289 L259,265 Z" fill="none" stroke="{ORANGE}" stroke-width="7" filter="url(#g)"/>',
      poly([(300, 240), (316, 269), (284, 269)], ORANGE),
      text(c, 327, "TIBERIUS", 25, WHITE, "middle"), line([(246, 340), (354, 340)], TEAL, 1, .6)]
svg("ring", 600, 600, "".join(b))
svg("tick", 12, 12, poly([(6, 0), (12, 6), (6, 12), (0, 6)], ORANGE))
svg("empty", 2, 2, "")

# --- read-outs left and right of the ring's foot
def bars():
    hs = [44, 34, 12, 27, 41, 43, 27, 12, 31, 44, 39, 19, 16, 37]
    r = [text(0, 14, "SUBSPACE FREQ", 14), line([(0, 24), (182, 24), (194, 36)], TEAL, 2)]
    r.append(rect(2, 38, 182, 48, "#06131a"))
    for i, h in enumerate(hs): r.append(rect(6 + i * 12.6, 84 - h, 8, h, ORANGE if h > 38 else WHITE))
    return "".join(r + [line([(0, 90), (182, 90)], TEAL, 3), poly([(6, 92), (38, 92), (46, 100), (0, 100)], ORANGE)])
def thrust():
    r = [text(194, 14, "THRUST VECTOR", 14, anchor="end"), line([(0, 36), (12, 24), (194, 24)], TEAL, 2)]
    r.append(rect(12, 38, 182, 48, "#06131a"))
    for i in range(11): r.append(line([(16 + i * 15.5, 42), (26 + i * 15.5, 60), (16 + i * 15.5, 78)], WHITE if i < 5 else ORANGE if i == 5 else DIM, 4))
    return "".join(r + [line([(12, 90), (194, 90)], TEAL, 3), poly([(156, 92), (188, 92), (194, 100), (148, 100)], ORANGE)])
svg("freq", 196, 102, bars()); svg("thrust", 196, 102, thrust())

# --- the moving parts. GRUB has no moving pictures and redraws only once a second, when the countdown changes. So the pictures
# are "digits": ten pictures, one for each last digit of the seconds, split into a few flat colours; each colour is a font, drawn by
# a countdown label. They cover the still ring and read-outs below them, which are seen again when a key stops the countdown.
from PIL import ImageDraw
MW, MH, MX, MY = 660, 696, 330, 300                         # size of the moving area and the ring's centre in it (1080p units)
PALETTE = ("#06131a", "#14545f", "#2f8a8c", "#5eeadb", "#d9f6f3", "#8a5a30", "#f28c38")
def moving(n):
    """the picture n seconds later"""
    q = 3 * S; im = Image.new("RGBA", (round(px(MW) * 3), round(px(MH) * 3))); d = ImageDraw.Draw(im)
    def arc(r, a, e, col, w): r = r + w / 2; d.arc([(MX - r) * q, (MY - r) * q, (MX + r) * q, (MY + r) * q], a - 90, e - 90, fill=col, width=round(w * q))
    def ring(r0, r1): d.ellipse([(MX - r1) * q, (MY - r1) * q, (MX + r1) * q, (MY + r1) * q], fill=PALETTE[0]); d.ellipse([(MX - r0) * q, (MY - r0) * q, (MX + r0) * q, (MY + r0) * q], fill=(0, 0, 0, 0))
    ring(108, 204)
    for a, e in ((-18, 30), (38, 72), (96, 158), (178, 214), (220, 244), (252, 310), (316, 334)):
        t = 36 * n; arc(178, a + t, e + t, PALETTE[1], 34); arc(194, a + t, e + t, "#4fb6bf", 2.5)
    for a, e in ((0, 78), (90, 168), (182, 262), (274, 350)): arc(134, a - 36 * n, e - 36 * n, BRIGHT, 11)
    for a in (45, 135, 225, 315):
        a = math.radians(a - 36 * n - 90); f = lambda r, o: ((MX + r * math.cos(a) - o * math.sin(a)) * q, (MY + r * math.sin(a) + o * math.cos(a)) * q)
        d.polygon([f(124, 0), f(111, 7), f(111, -7)], fill=BRIGHT)
    for a, e, col, w in ((200, 246, BRIGHT, 9), (20, 66, BRIGHT, 9), (74, 86, ORANGE, 12), (254, 266, ORANGE, 12)): arc(284, a - 72 * n, e - 72 * n, col, w)
    R = lambda x, y, w, h, col: d.rectangle([x * q, y * q, (x + w) * q - 1, (y + h) * q - 1], fill=col)
    top = MY + 292; R(2, top + 38, 182, 48, PALETTE[0])     # spectrum
    for i in range(14):
        h = round(8 + 36 * abs(math.sin(math.pi * n * (1 + i % 3) / 5 + i * .9 + .35))); R(6 + i * 12.6, top + 84 - h, 8, h, ORANGE if h > 36 else WHITE)
    left = MX + 134; R(left + 12, top + 38, 182, 48, PALETTE[0])   # thrust: a wave of five running to the right
    for i in range(11):
        k = (n * 3 - i) % 10; x = left + 16 + i * 15.5
        d.line([(x * q, (top + 42) * q), ((x + 10) * q, (top + 60) * q), (x * q, (top + 78) * q)], fill=ORANGE if k == 0 else WHITE if k < 5 else DIM, width=round(4 * q))
    return im.resize((px(MW), px(MH)), Image.BOX)
import numpy as np
def motion():
    rgb = np.array([[int(p[i:i + 2], 16) for i in (1, 3, 5)] for p in PALETTE]); w, h = px(MW), px(MH); pics = []
    for digit in range(10):
        a = np.asarray(moving(-digit % 10)).astype(int)
        near = ((a[:, :, None, :3] - rgb) ** 2).sum(3).argmin(2); near[a[:, :, 3] < 110] = 255; pics.append(near)
    names = []
    sec = lambda n, d: n + struct.pack(">I", len(d)) + d
    for k in range(len(PALETTE)):
        name = f"Tiberius Motion {k} {H}"; glyphs = []
        for digit in range(10):                             # two digits are printed; the first one falls outside the label
            m = pics[digit] == k; ys = np.flatnonzero(m.any(1)); xs = np.flatnonzero(m.any(0)); x0, x1, y0, y1 = xs[0], xs[-1] + 1, ys[0], ys[-1] + 1
            glyphs.append((48 + digit, struct.pack(">HHhhh", x1 - x0, y1 - y0, int(x0) - w, int(h - y1), w) + np.packbits(m[y0:y1, x0:x1].ravel()).tobytes()))
        u16 = lambda v: struct.pack(">H", v)
        d = (sec(b"FILE", b"PFF2") + sec(b"NAME", name.encode() + b"\0") + sec(b"FAMI", b"Tiberius\0") + sec(b"WEIG", b"normal\0") + sec(b"SLAN", b"normal\0")
             + sec(b"PTSZ", u16(h)) + sec(b"MAXW", u16(w)) + sec(b"MAXH", u16(h)) + sec(b"ASCE", u16(h)) + sec(b"DESC", u16(1)))
        at = len(d) + 8 + 9 * 10 + 8; ix = data = b""
        for cp, g in glyphs: ix += struct.pack(">IBI", cp, 0, at + len(data)); data += g
        with open(f"{out}/tiberius-motion-{k}.pf2", "wb") as o: o.write(d + sec(b"CHIX", ix) + b"DATA\xff\xff\xff\xff" + data)
        names.append((name, PALETTE[k]))
    return names
MOTION = motion()

# --- menu: header plates and a 9-piece frame with cut corners
svg("header", 840, 54, poly([(0, 8), (190, 8), (190, 30), (178, 42), (0, 42)], WHITE, 1, 'filter="url(#g)"') +
    text(18, 31, "SYSTEM SELECT", 19, "#0b2027", bold=True) + text(210, 31, "[BOOT-01]", 18, BRIGHT) +
    "".join(poly([(318 + i * 20, 18), (332 + i * 20, 18), (325 + i * 20, 30)], ORANGE) for i in range(3)) +
    line([(400, 24), (650, 24)], TEAL, 1.5, .6) + rect(520, 20, 14, 8, ORANGE) +
    "".join(poly([(672 + i * 20, 12), (682 + i * 20, 12), (670 + i * 20, 36), (660 + i * 20, 36)], WHITE if i < 3 else DIM) for i in range(8)))
def box(prefix, e, draw):
    """e = corner size; draw(size) gives the picture of a 3e x 3e box, which is then cut in nine"""
    whole = prefix + "-whole"; svg(whole, 3 * e, 3 * e, draw(3 * e)); k = px(3 * e); p = px(e); m = k - 2 * p
    for n, x, y, w, h in (("nw", 0, 0, p, p), ("n", p, 0, m, p), ("ne", k - p, 0, p, p), ("w", 0, p, p, m), ("c", p, p, m, m),
                          ("e", k - p, p, p, m), ("sw", 0, k - p, p, p), ("s", p, k - p, m, p), ("se", k - p, k - p, p, p)):
        cuts.append((whole, (x, y, x + w, y + h), f"{prefix}_{n}"))
def frame(s):
    o = [(28, 2), (s - 28, 2), (s - 2, 28), (s - 2, s - 28), (s - 28, s - 2), (28, s - 2), (2, s - 28), (2, 28)]
    return (poly(o, "#061319", .82) + line(o + o[:1], "#1d8f96", 3) + line([(9, 32), (32, 9)], BRIGHT, 4) +
            line([(s - 32, s - 9), (s - 9, s - 32)], ORANGE, 4))
box("menu", 34, frame)
def sel(s):
    o = [(1, 1), (s - 1, 1), (s - 1, s - 11), (s - 11, s - 1), (1, s - 1)]
    return poly(o, "#14646b", .85) + line(o + o[:1], BRIGHT, 2) + rect(1, 1, 6, s - 2, ORANGE)
def row(s):                                                 # same corner size, so nothing jumps when the selection moves
    o = [(1, 1), (s - 1, 1), (s - 1, s - 11), (s - 11, s - 1), (1, s - 1)]
    return poly(o, "#0d2a33", .55) + line(o + o[:1], DIM, 1, .8)
box("select", 12, sel); box("item", 12, row)
box("charge", 8, lambda s: rect(0, 0, s, s, "#07181f", .9) + f'<rect x="1" y="1" width="{s - 2}" height="{s - 2}" fill="none" stroke="{TEAL}" stroke-width="2"/>')
svg("fill_c", 12, 12, rect(0, 0, 12, 12, ORANGE))
svg("track_c", 30, 30, rect(12, 0, 6, 30, DIM))
svg("thumb_c", 30, 30, rect(10, 0, 10, 30, BRIGHT))

# --- plates: a three-letter call sign for each system (no logos, so no trademarks)
CODES = dict(fedora="FED", arch="ARC", archlinux="ARC", ubuntu="UBU", kubuntu="KUB", debian="DEB", opensuse="SUS", suse="SUS", manjaro="MAN",
             endeavouros="END", cachyos="CHY", garuda="GAR", nobara="NOB", neon="NEO", linuxmint="MNT", pop="POP", nixos="NIX", gentoo="GEN",
             void="VOI", mageia="MAG", rhel="RHL", centos="COS", rocky="RKY", almalinux="ALM", kali="KAL", slackware="SLK", zorin="ZOR", tuxedo="TUX",
             windows="WIN", macosx="MAC", osx="MAC", linux="LNX")
CODES["gnu-linux"] = "LNX"; WARN = dict(recovery="REC", memtest="MEM", efi="EFI", uefi="EFI", shutdown="OFF", restart="RST", submenu="ADV", tool="TLS")
WARN["uefi-firmware"] = "EFI"
for codes, col in ((CODES, TEAL), (WARN, ORANGE)):
    for n, code in codes.items():
        o = [(2, 2), (54, 2), (54, 22), (46, 30), (2, 30)]
        svg("icons/" + n, 56, 32, poly(o, "#07181f") + line(o + o[:1], col, 2) + rect(2, 2, 5, 28, col) + text(30, 22, code, 16, WHITE, "middle", True))

# one Inkscape run draws everything; then the boxes are cut into their nine pieces
for attempt in range(3):                                    # it can crash when another Inkscape starts at the same moment
    if subprocess.run(["inkscape", "--app-id-tag", f"grub{os.getpid()}n{attempt}", "--actions=" + ";".join(jobs)], env=dict(env, INKSCAPE_PROFILE_DIR=tmp + "/ink"),
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0: break
    time.sleep(1)
else: sys.exit("Inkscape could not draw the theme")
for whole, area, name in cuts: Image.open(f"{out}/{whole}.png").convert("RGBA").crop(area).save(f"{out}/{name}.png")
for whole in {c[0] for c in cuts}: os.remove(f"{out}/{whole}.png")
missing = [j for j in jobs if not os.path.exists(f := j.split("export-filename:")[1].split(";")[0]) and "-whole" not in f]
if missing: sys.exit("not drawn: " + ", ".join(missing))
pc = lambda p, v=0: f"{p}%{'+' if v >= 0 else '-'}{px(abs(v))}"
def image(name, l, t, w, h): return f'+ image {{ left = {l} top = {t} width = {px(w)} height = {px(h)} file = "{name}.png" }}\n'
with open(out + "/theme.txt", "w") as f:
    f.write(f'''# Tiberius GRUB theme, {H}p. Made by Rey Osman. GPL 3 or later; Oxanium font: OFL 1.1.
title-text: ""
desktop-image: "background.png"
desktop-image-scale-method: "stretch"
desktop-color: "{DARK}"
terminal-font: "Unifont Regular 16"
terminal-box: "menu_*.png"
terminal-left: "{pc(48, 34)}"
terminal-top: "{pc(24, 34)}"
terminal-width: "{pc(46, -68)}"
terminal-height: "{pc(50, -68)}"

''' + f'''+ circular_progress {{
  id = "__timeout__"
  left = {pc(25, -240)} top = {pc(48, -240)} width = {px(480)} height = {px(480)}
  center_bitmap = "empty.png" tick_bitmap = "tick.png"
  num_ticks = 60 ticks_disappear = true start_angle = -64
}}
+ label {{ id = "__timeout__" left = {pc(25, -100)} top = {pc(48, 48)} width = {px(200)} height = {px(32)} align = "center" font = "{F_COUNT}" color = "{ORANGE}" text = "T - %d" }}
+ progress_bar {{ id = "__timeout__" left = {pc(25, -120)} top = {pc(48, 346)} width = {px(240)} height = {px(26)} bar_style = "charge_*.png" highlight_style = "fill_*.png" text = "" }}
+ label {{ id = "__timeout__" left = {pc(25, -120)} top = {pc(48, 318)} width = {px(240)} height = {px(22)} align = "center" font = "{F_SMALL}" color = "{TEAL}" text = "LAUNCH SEQUENCE" }}
{"".join(f"""+ label {{ id = "__timeout__" left = {pc(25, -MX)} top = {pc(48, -MY)} width = {px(MW)} height = {px(MH)} align = "left" font = "{n}" color = "{col}" text = "%02d" }}
""" for n, col in MOTION)}# GRUB draws the last one first, so the ring comes after what stands on it
''' + image("ring", pc(25, -300), pc(48, -300), 600, 600) + image("freq", pc(25, -330), pc(48, 292), 196, 102) + image("thrust", pc(25, 134), pc(48, 292), 196, 102)
 + image("header", "48%", pc(24, -60), 840, 54) + f'''+ boot_menu {{
  left = 48% top = 24% width = 46% height = 50%
  menu_pixmap_style = "menu_*.png"
  item_pixmap_style = "item_*.png"
  selected_item_pixmap_style = "select_*.png"
  item_font = "{F_ITEM}" selected_item_font = "{F_SEL}"
  item_color = "#9fc9cb" selected_item_color = "#ffffff"
  icon_width = {px(56)} icon_height = {px(32)} item_icon_space = {px(14)}
  item_height = {px(34)} item_padding = {px(4)} item_spacing = {px(32)}
  scrollbar = true scrollbar_width = {px(30)} scrollbar_frame = "track_*.png" scrollbar_thumb = "thumb_*.png"
}}
+ label {{ left = 48% top = {pc(74, 22)} width = 46% height = {px(24)} align = "center" font = "{F_SMALL}" color = "{TEAL}" text = "UP / DOWN  select      ENTER  launch      E  edit      C  console" }}
''')
shutil.copy(here + "/sources/fonts/OFL.txt", out + "/OFL-Oxanium.txt"); shutil.copy(root + "/LICENSE", out + "/LICENSE")
shutil.rmtree(tmp); print("GRUB theme written to", out)
