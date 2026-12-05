#!/usr/bin/env python3
"""Tiberius themes for Firefox and Thunderbird (WebExtension "theme" add-ons, published on addons.mozilla.org and
addons.thunderbird.net). Colours from Tiberius.colors; the header strip is drawn here (our own artwork).
Usage: make-tiberius-mozilla.py <output folder>   -> Tiberius-firefox.xpi, Tiberius-thunderbird.xpi"""
import json, os, subprocess, sys, tempfile, zipfile

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
VERSION = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "VERSION-mozilla")).read().strip()   # own number line, not the KDE one
BG, HEAD, VIEW, WIN = "#0c0e11", "#1a1e22", "#17191e", "#1e2227"
TEXT, GREY, TEAL, TEAL_L, TEAL_D, ORANGE = "#dce3e8", "#8a949c", "#22d3c5", "#3fe0d0", "#1aa89d", "#f28c38"
rgba = lambda hexc, a: "rgba({},{},{},{})".format(*(int(hexc[i:i + 2], 16) for i in (1, 3, 5)), a)

COMMON = {
    "frame": BG, "frame_inactive": BG,
    "tab_background_text": TEXT, "tab_selected": HEAD, "tab_text": ORANGE,
    "tab_line": ORANGE, "tab_loading": TEAL, "tab_background_separator": rgba(TEAL, 0.3),
    "toolbar": HEAD, "toolbar_text": TEXT,
    "toolbar_field": VIEW, "toolbar_field_text": TEXT, "toolbar_field_border": rgba(TEAL, 0.45),
    "toolbar_field_focus": VIEW, "toolbar_field_text_focus": "#ffffff", "toolbar_field_border_focus": ORANGE,
    "toolbar_field_highlight": rgba(ORANGE, 0.85), "toolbar_field_highlight_text": "#ffffff",
    "toolbar_top_separator": rgba(TEAL, 0.35), "toolbar_bottom_separator": rgba(ORANGE, 0.6),
    "toolbar_vertical_separator": rgba(TEAL, 0.25),
    "icons": TEAL_L, "icons_attention": ORANGE,
    "button_background_hover": rgba(TEAL, 0.15), "button_background_active": rgba(ORANGE, 0.35),
    "popup": WIN, "popup_text": TEAL_L, "popup_border": rgba(ORANGE, 0.7),
    "popup_highlight": rgba(ORANGE, 0.35), "popup_highlight_text": "#ffffff",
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
             f'<rect x="{W-420}" y="13" width="80" height="4" fill="{ORANGE}"/>',
             f'<path d="M{W-24} 1 H{W-1} V22" fill="none" stroke="{ORANGE}" stroke-width="3"/>']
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


def header_left_png(path):
    """HUD rail at the top left of the frame, kept clear of the tabs (Firefox starts them at the left edge):
    a thin rail along the very top with a notch, an orange bar and ticks."""
    W, H = 900, 44
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             # rail along the very top with a notch (no left edge or corner: the first tab sits there)
             f'<path d="M0 2 H520 L540 13 H760 L776 2 H{W}" fill="none" stroke="{TEAL}" stroke-opacity="0.55" stroke-width="1.4"/>',
             f'<path d="M540 13 H760" stroke="{TEAL_L}" stroke-width="2.2"/>',
             # orange bar in the notch
             f'<rect x="600" y="11" width="60" height="4" fill="{ORANGE}"/>']
    for i in range(5):                                    # ticks
        parts.append(f'<rect x="{790 + i*10}" y="6" width="6" height="2" fill="{ORANGE if i < 2 else TEAL}" fill-opacity="0.9"/>')
    parts.append("</svg>")
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as t:
        t.write("".join(parts)); svg = t.name
    subprocess.run(["magick", "-background", "none", svg, path], check=True)
    os.remove(svg)


def build(name, app, colours, gecko_id, min_version, homepage):
    manifest = {
        "manifest_version": 2,
        "name": "Tiberius",
        "version": VERSION,
        "description": "Sci-fi HUD theme in teal and orange, matching the Tiberius theme for KDE Plasma.",
        "author": "Rey Osman",
        "homepage_url": homepage,
        "browser_specific_settings": {"gecko": {"id": gecko_id, "strict_min_version": min_version}},
        "theme": {"images": {"theme_frame": "images/header.png",                        # top right
                              "additional_backgrounds": ["images/header-left.png"]},  # top left
                   "properties": {"color_scheme": "dark", "content_color_scheme": "dark",   # Settings and other built-in pages dark
                                  "additional_backgrounds_alignment": ["left top"],
                                  "additional_backgrounds_tiling": ["no-repeat"]},
                   "colors": colours},
    }
    tmp = tempfile.mkdtemp()
    header_png(os.path.join(tmp, "header.png")); header_left_png(os.path.join(tmp, "header-left.png"))
    xpi = os.path.join(out, f"Tiberius-{app}.xpi")
    with zipfile.ZipFile(xpi, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, indent=2))
        z.write(os.path.join(tmp, "header.png"), "images/header.png")
        z.write(os.path.join(tmp, "header-left.png"), "images/header-left.png")
    print(name, "->", xpi)


build("Firefox", "firefox", FIREFOX, "tiberius-theme@reynsys", "115.0", "https://github.com/reynsys/Tiberius-Firefox")
build("Thunderbird", "thunderbird", THUNDERBIRD, "tiberius-theme-tb@reynsys", "115.0", "https://github.com/reynsys/Tiberius")
