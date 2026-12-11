#!/usr/bin/env python3
"""Tiberius SDDM login theme: copies the QML from sources/sddm/Tiberius and adds the background (the Tiberius HUD
still, softly blurred), the Oxanium font and three HUD power icons, with their licences. Each colour set
(Crimson, Ice, Toxic) gets its own recoloured background and icons: teal becomes the set's main colour,
orange its accent.
Usage: make-tiberius-sddm.py <output folder, e.g. .../Tiberius>"""
import colorsys, os, shutil, subprocess, sys

# must match the palettes in Main.qml: main, bright, accent
SETS = {"crimson": ("#e0303c", "#ff5c66", "#ffb22e"),
        "ice": ("#3d9cff", "#8ccbff", "#eef5ff"),
        "toxic": ("#4fdc2c", "#94ff66", "#ffe03c")}
TIBERIUS = ("#22d3c5", "#3fe0d0", "#f28c38")


def hsv(h):
    return colorsys.rgb_to_hsv(*(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def recolour(src, dst, main, accent):
    """teal-ish pixels take the main colour's hue, orange-ish ones the accent's; brightness is kept"""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(src).convert("HSV")).astype(np.float32)
    h, sat = a[..., 0] * 360 / 255, a[..., 1]
    teal = (h > 120) & (h < 230)
    orange = (h > 5) & (h < 60)
    for mask, col in ((teal, main), (orange, accent)):
        th, ts, _ = hsv(col)
        a[..., 0] = np.where(mask, th * 255, a[..., 0])
        a[..., 1] = np.where(mask, sat * min(1.0, ts / 0.85), a[..., 1])
    Image.fromarray(a.clip(0, 255).astype(np.uint8), "HSV").convert("RGB").save(dst, quality=88)
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
out = sys.argv[1]; icons_tar = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, "Store/Tiberius-icons.tar.gz")
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(os.path.join(here, "sources/sddm/Tiberius"), out)
subprocess.run(["magick", os.path.join(root, "Wallpapers/tiberius-hud.png"), "-blur", "0x5", "-quality", "88",
                os.path.join(out, "background.jpg")], check=True)
os.makedirs(os.path.join(out, "fonts"))
shutil.copy(os.path.join(here, "sources/fonts/Oxanium.ttf"), os.path.join(out, "fonts"))
shutil.copy(os.path.join(here, "sources/fonts/OFL.txt"), os.path.join(out, "fonts/OFL.txt"))
os.makedirs(os.path.join(out, "icons"))
names = ["system-suspend.svg", "system-reboot.svg", "system-shutdown.svg"]
subprocess.run(["tar", "xzf", icons_tar, "-C", os.path.join(out, "icons"), "--strip-components=3"]
               + [f"Tiberius/scalable/actions/{n}" for n in names], check=True)
for key, cols in SETS.items():
    recolour(os.path.join(out, "background.jpg"), os.path.join(out, f"background-{key}.jpg"), cols[0], cols[2])
    os.makedirs(os.path.join(out, "icons-" + key))
    for n in names:
        with open(os.path.join(out, "icons", n)) as f:
            svg = f.read()
        for old, new in zip(TIBERIUS, cols):
            svg = svg.replace(old, new)
        with open(os.path.join(out, "icons-" + key, n), "w") as f:
            f.write(svg)
shutil.copy(os.path.join(here, "sources/material-symbols-sharp/LICENSE"), os.path.join(out, "icons/LICENSE-glyphs-Apache-2.0.txt"))
shutil.copy(os.path.join(root, "LICENSE"), os.path.join(out, "LICENSE"))
shutil.copy(os.path.join(here, "sources/sddm/preview.png"), os.path.join(out, "preview.png"))   # shown in SDDM settings
print("SDDM theme written to", out)
