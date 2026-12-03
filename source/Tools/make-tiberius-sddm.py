#!/usr/bin/env python3
"""Tiberius SDDM login theme: copies the QML from sources/sddm/Tiberius and adds the background (the Tiberius HUD
still, softly blurred), the Oxanium font and three HUD power icons, with their licences.
Usage: make-tiberius-sddm.py <output folder, e.g. .../Tiberius>"""
import os, shutil, subprocess, sys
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
shutil.copy(os.path.join(here, "sources/material-symbols-sharp/LICENSE"), os.path.join(out, "icons/LICENSE-glyphs-Apache-2.0.txt"))
shutil.copy(os.path.join(root, "LICENSE"), os.path.join(out, "LICENSE"))
shutil.copy(os.path.join(here, "sources/sddm/preview.png"), os.path.join(out, "preview.png"))   # shown in SDDM settings
print("SDDM theme written to", out)
