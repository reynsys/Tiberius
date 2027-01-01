#!/usr/bin/env python3
"""Advert film: GRUB countdown (pictures filmed by test-grub-in-vm.sh with FILM=8 TIMEOUT=6), start-up animation, desktop, end card.
Usage: make-startup-film.py <folder with film000.ppm...> <Plymouth theme folder> <output.mp4> [folder with the start-up scene s0000.png..., 30 a second]"""
import glob, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
grub, T, out = sys.argv[1:4]; scene = sorted(glob.glob(sys.argv[4] + "/s*.png")) if len(sys.argv) > 4 else None; W, H, FPS = 1920, 1080, 30
def font(s, w):
    f = ImageFont.truetype(here + "/sources/fonts/Oxanium.ttf", s); f.set_variation_by_axes([w]); return f
def back():
    a, b = np.array([0x0b, 0x1f, 0x28]), np.array([3, 8, 0xc])
    g = (a + (b - a) * np.linspace(0, 1, H)[:, None]).round().astype("uint8"); return Image.fromarray(np.repeat(g[:, None, :], W, 1)).convert("RGBA")
def rings(): return [Image.open(f"{T}/throbber-{i + 1:04d}.png").convert("RGBA") for i in range(60)]
def clean(f): return max(Image.open(f).convert("RGB").crop((1000, 350, 1800, 700)).resize((1, 1), Image.BOX).getpixel((0, 0))) > 15
menu = [f for f in sorted(glob.glob(grub + "/film*.ppm"))[6:] if clean(f)]
def grubs():                                            # 10 pictures a second, from T - 5
    # stop before GRUB empties the menu panel (black box with boot text), then hold the last clean picture
    for f in menu + menu[-1:] * 5:
        im = Image.open(f).convert("RGB")
        for _ in range(3): yield im
def ring():                                             # exactly what Plymouth draws: 60 pictures in 2 seconds
    base = back(); wm = Image.open(T + "/watermark.png").convert("RGBA"); base.alpha_composite(wm, ((W - wm.width) // 2, (H - wm.height) // 2))
    R = rings(); y = round(.81 * (H - 8))
    for i in range(190):
        im = base.copy(); im.alpha_composite(R[i % 60], ((W - 440) // 2, (H - 440) // 2))
        im.paste((0x14, 0x34, 0x3d), (780, y, 1140, y + 8)); im.paste((0xf2, 0x8c, 0x38), (780, y, 780 + max(1, round(360 * min(1, i / 165))), y + 8)); yield im.convert("RGB")
def card(n, lines):                                     # title and end card, with the ring turning
    base = back(); d = ImageDraw.Draw(base)
    for y, t, size, w, col in lines: d.text((W / 2, y), t, font=font(size, w), fill=col, anchor="mm")
    d.rectangle([810, 806, 1110, 809], fill=(242, 140, 56)); R = rings()
    for i in range(n): im = base.copy(); im.alpha_composite(R[i % 60], ((W - 440) // 2, 130)); yield im.convert("RGB")
WHITE, TEAL, ORANGE = (217, 246, 243), (34, 211, 197), (242, 140, 56)
OPEN = [(660, "TIBERIUS", 110, 600, WHITE), (750, "FROM THE FIRST SECOND", 36, 500, TEAL)]
END = [(660, "TIBERIUS", 110, 600, WHITE), (750, "THE SCI-FI HUD THEME FOR LINUX", 36, 500, TEAL), (870, "FREE  ·  KDE PLASMA  ·  GRUB  ·  START-UP ANIMATION  ·  BROWSERS", 26, 500, WHITE), (930, "www.reynsys.com", 34, 600, ORANGE)]
def panel(t):                                           # the real panel, with Tiberius icons only (no personal apps)
    im = Image.open(root + "/Store/pictures/01-desktop.png").convert("RGB").crop((0, 1144, 1920, 1200)); clean = im.crop((800, 0, 860, 56))
    icons = os.path.expanduser("~/.local/share/icons/Tiberius/")
    for x in range(68, 760, 60): im.paste(clean, (x, 0))
    im.paste(clean.crop((0, 0, 34, 56)), (1496, 0))
    def put(name, x, size):
        subprocess.run(["magick", "-background", "none", "-density", "400", icons + name + ".svg", "-resize", f"{size}x{size}", t + "/i.png"], check=True)
        k = Image.open(t + "/i.png").convert("RGBA"); im.paste(k, (round(x - k.width / 2), round(25 - k.height / 2)), k)
    for n, name in enumerate(("actions/configure", "categories/applications-system", "places/folder", "categories/applications-internet", "actions/mail-message-new", "actions/view-calendar",
                              "categories/applications-office", "categories/applications-graphics", "categories/applications-multimedia", "categories/applications-games")): put("scalable/" + name, 93 + n * 58, 36)
    put("22/status/notification-active-symbolic", 1513, 24); im.save(t + "/panel.png")
def write(frames, name):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "ultrafast", "-qp", "8", name], stdin=subprocess.PIPE)
    for im in frames: p.stdin.write(im.tobytes())
    p.stdin.close(); assert p.wait() == 0
with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(out))) as t:
    parts = [(card(75, OPEN), "0"), (grubs(), "1"), ((Image.open(f).convert("RGB") for f in scene) if scene else ring(), "2"), (card(135, END), "4")]; panel(t)
    for frames, n in parts: write(frames, f"{t}/{n}.mkv")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", root + "/Wallpapers/tiberius-hud.webm", "-i", t + "/panel.png", "-filter_complex",
                    "[0:v]trim=0:7,setpts=PTS-STARTPTS,crop=1920:1080:0:16[w];[w][1:v]overlay=0:1024,fps=30", "-c:v", "libx264", "-preset", "ultrafast", "-qp", "8", t + "/3.mkv"], check=True)
    # crossfades: each part starts just before the one before it ends
    length = [2.5, (len(menu) + 5) / 10, (len(scene) if scene else 190) / 30, 7, 4.5]; fade = 0.5; fc = "".join(f"[{i}:v]format=yuv420p,settb=AVTB,fps=30[p{i}];" for i in range(5)); last, at = "p0", 0
    for i in range(1, 5): at += length[i - 1] - fade; fc += f"[{last}][p{i}]xfade=fade:duration={fade}:offset={at:.3f}[x{i}];"; last = f"x{i}"
    end = at + length[4]; fc += f"[{last}]fade=t=out:st={end - 0.5:.2f}:d=0.5[v]"
    src = sum((["-i", f"{t}/{i}.mkv"] for i in range(5)), [])
    subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-filter_complex", fc, "-map", "[v]", "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-map_metadata", "-1", out], check=True)
