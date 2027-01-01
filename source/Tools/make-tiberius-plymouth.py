#!/usr/bin/env python3
"""Tiberius start-up animation (Plymouth, "script" plugin): the scene of the moving wallpaper, with a launch bar that follows the
start and a password box for encrypted disks. Every moving part is drawn here as its own short loop; Tiberius.script plays them.
Usage: make-tiberius-plymouth.py <output folder> [1080|1440|2160]     Needs: python pillow, numpy"""
import math, os, shutil, sys
from multiprocessing import get_context
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
TEAL, BRIGHT, DIM, WHITE, ORANGE = (34, 211, 197), (94, 234, 219), (20, 84, 95), (217, 246, 243), (242, 140, 56)
out = os.path.abspath(sys.argv[1]); H = int(sys.argv[2]) if len(sys.argv) > 2 else 1080; S = H / 1080
FW, FH = H * 16 // 9, H * 10 // 9                       # the scene is 16:10, so it also fills screens of that shape

# --- the wallpaper's own drawing code, with these changes: no specks and lines that cross other parts (the script moves those), no
# grain, edges that end in one flat colour, and a ring that is the same again after one loop
def wallpaper():
    s = open(here + "/make-hud-wallpaper.py").read()
    def r(a, b):
        nonlocal s
        assert s.count(a) >= 1, a; s = s.replace(a, b)
    r("W, H = 1920, 1200", f"W, H = {FW}, {FH}"); r("K = 1.45", f"K = {1.34 * S}"); r("SCX, SCY = W / 2, H * 0.49", "SCX, SCY = W / 2, H / 2")
    r("1 - d * 1.6", "1 - d * 2.0"); r("    img += edge[..., None] * np.array([6, 30, 40], np.float32)\n", "")
    r("GaussianBlur(4)", f"GaussianBlur({4 * S})"); r("GaussianBlur(16)", f"GaussianBlur({16 * S})")
    r("    # orange pulses running", "    return im\n    # orange pulses running")
    r("SEGS = [(0, 38), (46, 22), (76, 58), (142, 14), (164, 48), (222, 34), (264, 9), (281, 61)]", "SEGS = [(k + a, n) for k in (0, 120, 240) for a, n in ((0, 46), (54, 20), (82, 30))]")
    r("math.sin(tau * t * 2)\n    def top", "math.sin(tau * t)\n    def top"); r("((t * 3) % 1)", "(t % 1)")
    r("rot_ = 360 * t", "rot_ = 120 * t"); r("r2 = -720 * t", "r2 = -180 * t"); r("r3 = 1080 * t", "r3 = 90 * t")
    r("((-70, -18, TEAL_L), (62, 74, TEAL_L), (150, 158, ORG))", "((-70, -18, TEAL_L), (110, 162, TEAL_L), (-8, 2, ORG), (172, 182, ORG))")
    r("    pointer(g, CX0, CY0, c(137) + c(5), -44 + r2, 9, ORG) ", "    for k in (0, 180): pointer(g, CX0, CY0, c(137) + c(5), k - 44 + r2, 9, ORG) ")
    g = {"__name__": "wallpaper", "__file__": here + "/make-hud-wallpaper.py"}; exec(compile(s, "wallpaper", "exec"), g); return g
w = wallpaper()

def bar_frame(g):                                       # also the words that the wallpaper draws together with the moving parts
    t = w["text"]
    for i, (left, right) in enumerate((("HDG", "HULL"), ("VEL", "SHIELD"), ("R.A.", "WARP"), ("DEC", "STARDATE"))):
        t(g, 74, 482 + i * 19, left, 11, w["TEAL"], "SemiBold"); t(g, 904, 482 + i * 19, right, 11, w["TEAL"], "SemiBold")
    t(g, 300, 708, "SUBSPACE FREQ", 9, w["TEAL"], "SemiBold", "lm"); t(g, 880, 708, "THRUST VECTOR", 9, w["TEAL"], "SemiBold", "rm")
    w["frame_box"](g, 450, 730, 726, 750, w["col"](w["TEAL"], .9))
def scene():
    """everything that stands still"""
    st = w["static_layer"]; w["static_layer"] = lambda: (im := st(), bar_frame(ImageDraw.Draw(im)))[0]
    w["init"](); img = w["BG"]
    for l in w["STATIC_GLOW"]: img = ImageChops.add(img, l)
    w["UNDER"] = img; w["STAT"] = w["STATIC"]

def words(g, left, right=None):                         # the two words above the launch bar
    w["text"](g, 450, 716, left, 9, w["TEAL"], "SemiBold", "lm")
    if right: w["text"](g, 730, 716, right, 9, w["BAR"], "Bold", "rm")
MODES = (("SYSTEM START", "LAUNCH SEQUENCE"), ("SYSTEM SHUTDOWN", "POWER DOWN"), ("SYSTEM RESTART", "POWER DOWN"), ("SYSTEM UPDATE", "INSTALLING  //  DO NOT TURN OFF"))
# name: (area on the wallpaper's 1180 x 814 board, number of pictures, moment of each picture, refreshes (1/50 s) each one stays)
PARTS = {"core": ((424, 304, 756, 636), 72, lambda i: i / 72, 2),
         "sync": ((240, 302, 416, 344), 22, lambda i: (i + .5) / 44, 5), "lock": ((764, 302, 940, 344), 48, lambda i: i / 48, 4),
         "rowsl": ((66, 417, 284, 462), 6, lambda i: i / 2 + .01, 13), "rowsr": ((896, 417, 1114, 462), 6, lambda i: i / 2 + 3.01, 11),
         "slashl": ((170, 403, 240, 417), 6, lambda i: (i + .5) / 60, 7), "slashr": ((930, 403, 1005, 417), 6, lambda i: (i + .5) / 60, 7),
         "navval": ((170, 476, 284, 560), 16, lambda i: i / 16, 12), "shipval": ((966, 476, 1112, 560), 16, lambda i: i / 16, 14),
         "numl": ((390, 660, 495, 696), 16, lambda i: i / 16, 8), "numr": ((706, 660, 811, 696), 16, lambda i: i / 16, 8),
         "freq": ((300, 720, 424, 758), 36, lambda i: i / 72, 4), "thrust": ((758, 722, 884, 754), 16, lambda i: (i + .5) / 90, 4),
         "dockl": ((127, 705, 173, 751), 30, lambda i: i / 60, 4), "dockr": ((1007, 705, 1053, 751), 30, lambda i: i / 60, 4),
         "title": ((470, 97, 710, 117), len(MODES), None, 0), "word": ((446, 708, 690, 723), len(MODES), None, 0), "percent": ((692, 708, 734, 723), 101, None, 0)}
K, CX, CY = 1.34 * S, 590, 470
def place(b): x0, y0 = math.floor(FW / 2 + (b[0] - CX) * K), math.floor(FH / 2 + (b[1] - CY) * K); return x0, y0, math.ceil((b[2] - b[0]) * K), math.ceil((b[3] - b[1]) * K)

def picture(name, i):
    """one picture of one part, drawn on a small canvas that lies over its place in the scene"""
    box, n, when, _ = PARTS[name]; x, y, pw, ph = place(box); m = round(70 * S); full = (FW, FH)
    area = (x - m, y - m, x + pw + m, y + ph + m)
    w["W"], w["H"] = pw + 2 * m, ph + 2 * m; w["W"] += w["W"] % 2; w["H"] += w["H"] % 2; area = (area[0], area[1], area[0] + w["W"], area[1] + w["H"])
    w["SCX"], w["SCY"] = FW / 2 - area[0], FH / 2 - area[1]
    blank = lambda: Image.new("RGB", (w["W"] * w["SS"], w["H"] * w["SS"])); size = (w["W"], w["H"])
    dyn = core = None
    if name == "core": core = w["core_layer"](when(i))
    elif when: dyn = w["dynamic_layer"](when(i))
    else:
        dyn = blank(); g = ImageDraw.Draw(dyn)
        if name == "title": w["text"](g, 590, 106, "TIBERIUS // " + MODES[i][0], 13, w["TEAL_L"], "SemiBold", "mm")
        elif name == "word": words(g, MODES[i][1])
        else: words(g, "", f"{i:03d}%")
    img = w["UNDER"].crop(area)
    if dyn:
        dyn = dyn.resize(size, Image.LANCZOS)
        for l in w["glow"](dyn, .35, .2): img = ImageChops.add(img, l)
    img = shade(img); img = ImageChops.lighter(img, w["STAT"].crop(area))
    for l in (dyn, core.resize(size, Image.LANCZOS) if core else None):
        if l: img = ImageChops.lighter(img, l)
    w["W"], w["H"], w["SCX"], w["SCY"] = *full, FW / 2, FH / 2
    return img.crop((m, m, m + pw, m + ph))
def shade(img):                                         # the dark disc under the ring
    r = 190 * w["CS"] * K; mask = Image.new("L", img.size); cx, cy = w["SCX"], w["SCY"]
    ImageDraw.Draw(mask).ellipse([cx - r, cy - r, cx + r, cy + r], fill=170)
    return Image.composite(Image.new("RGB", img.size, (6, 14, 19)), img, mask.filter(ImageFilter.GaussianBlur(30 * S)))
PER = 12                                                # pictures on one sheet
def sheet(job):
    name, k = job; n = PARTS[name][1]; per = PER if name == "core" else n; pics = [picture(name, i) for i in range(k * per, min(n, (k + 1) * per))]
    pw, ph = pics[0].size; im = Image.new("RGB", (pw, ph * len(pics)))
    for i, p in enumerate(pics): im.paste(p, (0, i * ph))
    im.quantize(256, method=Image.MEDIANCUT, dither=0).save(f"{out}/{name}{k}.png", optimize=True)   # 256 colours: half the size, no visible difference

def font(size, w=500):
    f = ImageFont.truetype(here + "/sources/fonts/Oxanium.ttf", round(size)); f.set_variation_by_axes([w]); return f
def small():
    k = 4
    def pic(name, w, h, draw):
        im = Image.new("RGBA", (w * k, h * k)); draw(ImageDraw.Draw(im), im); im.resize((round(w * S), round(h * S)), Image.LANCZOS).save(f"{out}/{name}.png")
    S_ = lambda pts: [(x * k, y * k) for x, y in pts]
    def entry(d, im):
        o = S_([(1, 1), (339, 1), (339, 32), (328, 43), (1, 43)]); d.polygon(o, fill=(13, 42, 51, 255)); d.line(o + o[:1], fill=TEAL, width=2 * k); d.rectangle(S_([(1, 1), (6, 43)]), fill=ORANGE)
    pic("entry", 340, 44, entry)
    def box(d, im):                                     # panel behind the password field
        o = S_([(26, 2), (594, 2), (618, 26), (618, 214), (594, 238), (26, 238), (2, 214), (2, 26)])
        d.polygon(o, fill=(6, 19, 25, 235)); d.line(o + o[:1], fill=(29, 143, 150), width=3 * k)
        d.line(S_([(8, 32), (32, 8)]), fill=BRIGHT, width=4 * k); d.line(S_([(588, 232), (612, 208)]), fill=ORANGE, width=4 * k)
        d.polygon(S_([(40, 22), (220, 22), (220, 42), (210, 52), (40, 52)]), fill=WHITE); d.text((54 * k, 37.5 * k), "ACCESS REQUIRED", font=font(17 * k, 700), fill=(11, 32, 39), anchor="lm")
        for i in range(8): d.polygon(S_([(446 + i * 17, 26), (455 + i * 17, 26), (445 + i * 17, 48), (436 + i * 17, 48)]), fill=WHITE if i < 3 else DIM)
    pic("box", 620, 240, box)
    pic("bullet", 12, 12, lambda d, im: d.polygon(S_([(6, 0), (12, 6), (6, 12), (0, 6)]), fill=ORANGE))
    def lock(d, im):
        d.arc(S_([(9, 3), (25, 25)]), 180, 360, fill=BRIGHT, width=3 * k); d.line(S_([(10.5, 14), (10.5, 20)]), fill=BRIGHT, width=3 * k); d.line(S_([(23.5, 14), (23.5, 20)]), fill=BRIGHT, width=3 * k)
        d.polygon(S_([(5, 19), (29, 19), (29, 35), (24, 40), (5, 40)]), fill=BRIGHT); d.rectangle(S_([(15, 26), (19, 33)]), fill=(7, 24, 31, 255))
    pic("lock", 34, 44, lock)
    pic("capslock", 30, 30, lambda d, im: (d.polygon(S_([(15, 3), (27, 15), (20, 15), (20, 21), (10, 21), (10, 15), (3, 15)]), fill=ORANGE), d.rectangle(S_([(10, 24), (20, 27)]), fill=ORANGE)))
    def dot(col, r, soft):                              # a speck of light
        def draw(d, im):
            c = im.width / 2
            for q in range(20): a = soft * (q / 19) ** 2; R = c * (1 - q / 24); d.ellipse([c - R, c - R, c + R, c + R], fill=(*col, round(a)))
            d.ellipse([c - r * k, c - r * k, c + r * k, c + r * k], fill=(*col, 255))
        return draw
    pic("speckt", 12, 12, dot(TEAL, 2, 60)); pic("specko", 12, 12, dot(ORANGE, 2, 60)); pic("pulse", 22, 22, dot(ORANGE, 3.5, 110))
    def scan(d, im):
        for x in range(im.width): a = min(1, x / (im.width * .12), (im.width - x) / (im.width * .12)); d.line([(x, 0), (x, im.height)], fill=(40, 130, 138, round(150 * a)))
    pic("scan", 1420, 2, scan)
    Image.new("RGB", (round(K * 268), round(K * 12)), ORANGE).save(f"{out}/fill.png")

def script():
    """the sizes and places the drawing used go into the script, so the two always agree"""
    L = []
    for name, (box, n, when, hold) in PARTS.items():
        x, y, pw, ph = place(box); per = PER if name == "core" else n
        L.append(f'Part("{name}", {x}, {y}, {pw}, {ph}, {n}, {per}, {hold});')
    at = lambda x, y: (round(FW / 2 + (x - CX) * K), round(FH / 2 + (y - CY) * K)); paths = []
    for p in ([(100, 330), (236, 330)], [(30, 690), (196, 690), (246, 740), (292, 740)]):
        for q in (p, [(2 * CX - x, y) for x, y in p]): paths.append([at(*c) for c in q])
    for n, q in enumerate(paths):
        L.append(f"path[{n}].n = {len(q)}; " + " ".join(f"path[{n}][{i}].x = {x}; path[{n}][{i}].y = {y};" for i, (x, y) in enumerate(q)))
    bg = w["BG"].getpixel((1, FH // 2)); fx, fy = at(456, 732); sx, sy = at(60, 200); cx, cy = at(CX, CY)
    head = f"BASEW = {FW}; BASEH = {H}; SCENEH = {FH}; U = {S:.4f}; FILLX = {fx}; FILLY = {fy}; SCANX = {cx} - {round(710 * S)}; SCANY = {sy}; SCANH = {round(600 * K)}; CX = {cx}; CY = {cy};\n"
    head += f"Window.SetBackgroundTopColor({bg[0] / 255:.4f}, {bg[1] / 255:.4f}, {bg[2] / 255:.4f}); Window.SetBackgroundBottomColor({bg[0] / 255:.4f}, {bg[1] / 255:.4f}, {bg[2] / 255:.4f});\n"
    t = open(here + "/sources/plymouth/Tiberius.script").read(); assert "//PLACES" in t and "//PARTS" in t
    open(f"{out}/Tiberius.script", "w").write(t.replace("//PLACES", head).replace("//PARTS", "\n".join(L)))

if __name__ == "__main__":
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out); scene(); small(); script()
    img = shade(w["UNDER"]); ImageChops.lighter(img, w["STAT"]).save(out + "/scene.png", optimize=True)
    jobs = [(name, k) for name, (b, n, _, _) in PARTS.items() for k in range(math.ceil(n / (PER if name == "core" else n)))]
    with get_context("fork").Pool(6) as p: p.map(sheet, jobs, chunksize=1)
    with open(f"{out}/Tiberius.plymouth", "w") as f:
        f.write("""[Plymouth Theme]
Name=Tiberius
Description=Sci-fi HUD start-up animation in teal and orange, by Rey Osman
ModuleName=script

[script]
ImageDir=/usr/share/plymouth/themes/Tiberius
ScriptFile=/usr/share/plymouth/themes/Tiberius/Tiberius.script
Font=Sans 12
""")
    shutil.copy(here + "/sources/fonts/OFL.txt", out + "/OFL-Oxanium.txt"); shutil.copy(root + "/LICENSE", out + "/LICENSE")
    print("Plymouth theme written to", out)
