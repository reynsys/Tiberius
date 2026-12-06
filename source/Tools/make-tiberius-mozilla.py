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


def _svg_to_png(parts, path):
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as t:
        t.write("".join(parts + ["</svg>"])); svg = t.name
    subprocess.run(["magick", "-background", "none", svg, path], check=True)
    os.remove(svg)


# Firefox puts the tabs right at the top of the frame, a few pixels down. Everything drawn here stays in the
# top TOP_BAND pixels so no line ever runs behind a tab, whatever the window width.
TOP_BAND = 6


def header_png(path):
    """HUD detail at the top right (theme_frame, right aligned): a bright double-rail segment with angled ends,
    an orange bar on it, dashes, a segment meter and a small orange corner. Sits on the rail of header-rail.png."""
    W, H = 760, 44
    y, y2 = 1, 4                                          # rail line and the lower line of the double rail
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             f'<path d="M{W-620} {y} L{W-617} {y2} H{W-330} L{W-327} {y}" fill="none" stroke="{TEAL_L}" stroke-width="1.4"/>',
             f'<path d="M{W-620} {y} H{W-327}" stroke="{TEAL_L}" stroke-width="2"/>',
             f'<rect x="{W-540}" y="0" width="90" height="3" fill="{ORANGE}"/>',
             f'<path d="M{W-26} 1 H{W-1.5} V{TOP_BAND+2}" fill="none" stroke="{ORANGE}" stroke-width="3"/>']
    for i in range(6):                                    # dashes before the double rail
        parts.append(f'<rect x="{W-720 + i*14}" y="3" width="8" height="1.6" fill="{TEAL}" fill-opacity="0.6"/>')
    for i in range(14):                                   # segment meter
        parts.append(f'<rect x="{W-290 + i*16}" y="3" width="10" height="3" fill="{ORANGE if i < 3 else TEAL}" '
                     f'fill-opacity="{1 if i < 9 else 0.3}"/>')
    _svg_to_png(parts, path)


def header_rail_png(path):
    """The thin teal rail along the very top, as a small tile Firefox repeats across the whole width."""
    W, H = 16, 44
    _svg_to_png([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
                 f'<path d="M0 1 H{W}" stroke="{TEAL}" stroke-opacity="0.55" stroke-width="1.4"/>'], path)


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
                              "additional_backgrounds": ["images/header-rail.png"]},  # full width
                   "properties": {"color_scheme": "dark", "content_color_scheme": "dark",   # Settings and other built-in pages dark
                                  "additional_backgrounds_alignment": ["left top"],
                                  "additional_backgrounds_tiling": ["repeat-x"]},
                   "colors": colours},
    }
    tmp = tempfile.mkdtemp()
    header_png(os.path.join(tmp, "header.png")); header_rail_png(os.path.join(tmp, "header-rail.png"))
    xpi = os.path.join(out, f"Tiberius-{app}.xpi")
    with zipfile.ZipFile(xpi, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, indent=2))
        z.write(os.path.join(tmp, "header.png"), "images/header.png")
        z.write(os.path.join(tmp, "header-rail.png"), "images/header-rail.png")
    print(name, "->", xpi)


build("Firefox", "firefox", FIREFOX, "tiberius-theme@reynsys", "115.0", "https://github.com/reynsys/Tiberius-Firefox")
build("Thunderbird", "thunderbird", THUNDERBIRD, "tiberius-theme-tb@reynsys", "115.0", "https://github.com/reynsys/Tiberius")
