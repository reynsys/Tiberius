#!/usr/bin/env python3
"""Tiberius themes for Firefox and Thunderbird (WebExtension "theme" add-ons, published on addons.mozilla.org and
addons.thunderbird.net). Colours from Tiberius.colors; the header strip is drawn here (our own artwork).
Usage: make-tiberius-mozilla.py <output folder>   -> Tiberius-firefox.xpi, Tiberius-thunderbird.xpi"""
import json, os, subprocess, sys, tempfile, zipfile

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
VERSION = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "VERSION")).read().strip()
BG, HEAD, VIEW, WIN = "#0c0e11", "#1a1e22", "#17191e", "#1e2227"
TEXT, GREY, TEAL, TEAL_L, TEAL_D, ORANGE = "#dce3e8", "#8a949c", "#22d3c5", "#3fe0d0", "#1aa89d", "#f28c38"
rgba = lambda hexc, a: "rgba({},{},{},{})".format(*(int(hexc[i:i + 2], 16) for i in (1, 3, 5)), a)

COMMON = {
    "frame": BG, "frame_inactive": BG,
    "tab_background_text": TEXT, "tab_selected": HEAD, "tab_text": "#ffffff",
    "tab_line": ORANGE, "tab_loading": TEAL, "tab_background_separator": rgba(TEAL, 0.3),
    "toolbar": HEAD, "toolbar_text": TEXT,
    "toolbar_field": VIEW, "toolbar_field_text": TEXT, "toolbar_field_border": rgba(TEAL, 0.45),
    "toolbar_field_focus": VIEW, "toolbar_field_text_focus": "#ffffff", "toolbar_field_border_focus": TEAL,
    "toolbar_field_highlight": TEAL_D, "toolbar_field_highlight_text": "#ffffff",
    "toolbar_top_separator": rgba(TEAL, 0.35), "toolbar_bottom_separator": rgba(TEAL, 0.35),
    "toolbar_vertical_separator": rgba(TEAL, 0.25),
    "icons": TEAL_L, "icons_attention": ORANGE,
    "button_background_hover": rgba(TEAL, 0.15), "button_background_active": rgba(TEAL, 0.28),
    "popup": WIN, "popup_text": TEXT, "popup_border": rgba(TEAL, 0.6),
    "popup_highlight": TEAL_D, "popup_highlight_text": "#ffffff",
    "sidebar": VIEW, "sidebar_text": TEXT, "sidebar_border": rgba(TEAL, 0.3),
    "sidebar_highlight": TEAL_D, "sidebar_highlight_text": "#ffffff",
}
FIREFOX = dict(COMMON, ntp_background=BG, ntp_text=TEXT)
THUNDERBIRD = dict(COMMON)
for k in ("tab_background_separator",):          # Firefox-only keys Thunderbird would warn about
    THUNDERBIRD.pop(k, None)


def header_png(path):
    """HUD strip across the top right of the window frame: a teal rail with a notch, orange ticks and dashes."""
    W, H = 1600, 44
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             # rail with a notch (like the top of the wallpaper)
             f'<path d="M0 5 H{W-520} L{W-500} 15 H{W-260} L{W-240} 5 H{W}" fill="none" stroke="{TEAL}" stroke-opacity="0.55" stroke-width="1.4"/>',
             f'<path d="M{W-500} 15 H{W-260}" stroke="{TEAL_L}" stroke-width="2.4"/>',
             f'<rect x="{W-420}" y="13" width="80" height="4" fill="{ORANGE}"/>']
    for i in range(12):                                   # segment bar
        parts.append(f'<rect x="{W-200 + i*12}" y="9" width="8" height="3" fill="{ORANGE if i < 3 else TEAL}" '
                     f'fill-opacity="{1 if i < 8 else 0.3}"/>')
    for i in range(6):                                    # dashes on the left part
        parts.append(f'<rect x="{W-700 + i*14}" y="9" width="8" height="1.6" fill="{TEAL}" fill-opacity="0.6"/>')
    parts.append("</svg>")
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as t:
        t.write("".join(parts)); svg = t.name
    subprocess.run(["magick", "-background", "none", svg, path], check=True)
    os.remove(svg)


def build(name, app, colours, gecko_id, min_version):
    manifest = {
        "manifest_version": 2,
        "name": "Tiberius",
        "version": VERSION,
        "description": "Sci-fi HUD theme in teal and orange, matching the Tiberius theme for KDE Plasma.",
        "author": "Rey Osman",
        "homepage_url": "https://github.com/reynsys/Tiberius",
        "browser_specific_settings": {"gecko": {"id": gecko_id, "strict_min_version": min_version}},
        "theme": {"images": {"theme_frame": "images/header.png"}, "colors": colours},   # the frame image sits top right
    }
    tmp = tempfile.mkdtemp()
    header_png(os.path.join(tmp, "header.png"))
    xpi = os.path.join(out, f"Tiberius-{app}.xpi")
    with zipfile.ZipFile(xpi, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, indent=2))
        z.write(os.path.join(tmp, "header.png"), "images/header.png")
    print(name, "->", xpi)


build("Firefox", "firefox", FIREFOX, "tiberius-theme@reynsys", "115.0")
build("Thunderbird", "thunderbird", THUNDERBIRD, "tiberius-theme-tb@reynsys", "115.0")
