#!/usr/bin/env python3
"""Tiberius for Konsole: a colour scheme (Tiberius.colorscheme) and a profile that uses it (Tiberius.profile).
Colours come from the Tiberius palette (Tiberius.colors): teal 34,211,197, orange 242,140,56, HUD black 12,14,17.
Usage: make-tiberius-konsole.py <output folder>"""
import os, sys

out = sys.argv[1]; os.makedirs(out, exist_ok=True)

# name: (normal, intense). ANSI order: black red green yellow blue magenta cyan white
ANSI = [
    ("62,69,77",    "98,108,118"),     # 0 black  (dim grey, still readable on the HUD black)
    ("232,86,70",   "255,124,104"),    # 1 red    (ForegroundNegative)
    ("60,203,138",  "108,232,172"),    # 2 green  (ForegroundPositive)
    ("242,140,56",  "255,178,98"),     # 3 yellow -> Tiberius orange (ForegroundNeutral)
    ("64,150,230",  "110,182,255"),    # 4 blue
    ("178,112,224", "208,152,246"),    # 5 magenta
    ("34,211,197",  "112,240,226"),    # 6 cyan   -> Tiberius teal (DecorationFocus)
    ("200,208,214", "255,255,255"),    # 7 white
]
lines = ["[General]", "Description=Tiberius", "Opacity=1", "Wallpaper=", "",
         "[Background]", "Color=12,14,17", "", "[BackgroundIntense]", "Color=20,23,26", "",
         "[BackgroundFaint]", "Color=12,14,17", "",
         "[Foreground]", "Color=220,227,232", "", "[ForegroundIntense]", "Color=63,224,208", "",  # bold text in teal
         "[ForegroundFaint]", "Color=138,148,156", ""]
for i, (normal, intense) in enumerate(ANSI):
    faint = ",".join(str(int(int(c) * 0.6)) for c in normal.split(","))
    lines += [f"[Color{i}]", f"Color={normal}", "", f"[Color{i}Intense]", f"Color={intense}", "",
              f"[Color{i}Faint]", f"Color={faint}", ""]
open(os.path.join(out, "Tiberius.colorscheme"), "w").write("\n".join(lines))

open(os.path.join(out, "Tiberius.profile"), "w").write("""[Appearance]
ColorScheme=Tiberius

[Cursor Options]
CursorShape=0
CustomCursorColor=242,140,56
CustomCursorTextColor=12,14,17
UseCustomCursorColor=true

[General]
Name=Tiberius
Parent=FALLBACK/
""")
print("Konsole scheme and profile written to", out)
