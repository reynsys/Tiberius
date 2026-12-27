#!/usr/bin/env python3
"""Tiberius themes for Firefox and Thunderbird (WebExtension "theme" add-ons, published on addons.mozilla.org and
addons.thunderbird.net). Colours from Tiberius.colors; all artwork is drawn here (our own).

Usage: make-tiberius-mozilla.py <output folder> [--png]
  -> Tiberius-firefox.xpi, Tiberius-thunderbird.xpi and theme-firefox/ (the unpacked theme, for testing)
Pictures are drawn at twice the size and wrapped in SVG files, so they stay sharp on scaled screens (150%, 200%).
--still leaves out the moving parts. --png writes plain 1x PNG files instead, in case a store refuses SVG theme pictures.

Layout of the top area, in Firefox's own pixels (default density):
  y 0-7    top band: the rails, above the tabs at any window width
  y 7-41   tab row: tabs, then empty space, then the window buttons at the far right
  y 41-44  seam between the tab row and the toolbar
  y 44-88  toolbar: back/forward/reload, the address bar (solid), the buttons on the right
  y 88-    bookmarks bar, when shown
The toolbar and the open tab are see-through, so the HUD grid and the panels show behind them.
"""
import base64, io, json, math, os, subprocess, sys, tempfile, zipfile
from multiprocessing import get_context
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
PNG_ONLY = "--png" in sys.argv
STILL = "--still" in sys.argv
out = args[0]; os.makedirs(out, exist_ok=True)
VERSION = open(os.path.join(HERE, "VERSION-mozilla")).read().strip()   # own number line, not the KDE one
FONT = next(p for p in (os.path.join(HERE, "sources/fonts/Oxanium.ttf"), os.path.join(HERE, "Oxanium.ttf"),
                        "/usr/share/fonts/tiberius/Oxanium.ttf") if os.path.exists(p))
LOGO = next((p for p in (os.path.join(HERE, "../Icons/tiberius-logo.svg"), os.path.join(HERE, "tiberius-logo.svg"))
             if os.path.exists(p)), None)

BG, HEAD, VIEW, WIN = "#0c0e11", "#1a1e22", "#17191e", "#1e2227"
TEXT, GREY, TEAL, TEAL_L, TEAL_D, ORANGE, PALE = "#dce3e8", "#8a949c", "#22d3c5", "#3fe0d0", "#1aa89d", "#f28c38", "#d6f7f3"
rgba = lambda hexc, a: "rgba({},{},{},{})".format(*(int(hexc[i:i + 2], 16) for i in (1, 3, 5)), a)

COMMON = {
    "frame": BG, "frame_inactive": BG,
    "tab_background_text": TEXT, "tab_selected": rgba("#14171b", 0.5), "tab_text": ORANGE,
    "tab_line": ORANGE, "tab_loading": TEAL, "tab_background_separator": rgba(TEAL, 0.3),
    "toolbar": rgba("#14171b", 0.4), "toolbar_text": TEXT,
    "toolbar_field": VIEW, "toolbar_field_text": TEXT, "toolbar_field_border": rgba(TEAL, 0.45),
    "toolbar_field_focus": VIEW, "toolbar_field_text_focus": "#ffffff", "toolbar_field_border_focus": ORANGE,
    "toolbar_field_highlight": rgba(ORANGE, 0.85), "toolbar_field_highlight_text": "#ffffff",
    "toolbar_top_separator": rgba(TEAL, 0.5), "toolbar_bottom_separator": rgba(ORANGE, 0.6),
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

S = 2   # drawing scale


class Art:
    """A transparent picture drawn at S times its size; coordinates are given in Firefox pixels."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))

    def _layer(self):
        return Image.new("RGBA", self.im.size, (0, 0, 0, 0))

    @staticmethod
    def _c(col, a):
        return tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (int(255 * a),)

    def _put(self, layer):
        self.im = Image.alpha_composite(self.im, layer)

    def line(self, pts, col, a=1.0, w=1.0):
        l = self._layer(); ImageDraw.Draw(l).line([(x * S, y * S) for x, y in pts], fill=self._c(col, a),
                                                  width=max(1, round(w * S)), joint="curve")
        self._put(l)

    def rect(self, x, y, w, h, col, a=1.0):
        l = self._layer(); ImageDraw.Draw(l).rectangle((x * S, y * S, (x + w) * S - 1, (y + h) * S - 1), fill=self._c(col, a))
        self._put(l)

    def poly(self, pts, col, a=1.0, outline=None, oa=1.0, ow=1.0):
        l = self._layer(); d = ImageDraw.Draw(l)
        d.polygon([(x * S, y * S) for x, y in pts], fill=self._c(col, a) if col else None)
        if outline:
            d.line([(x * S, y * S) for x, y in pts + pts[:1]], fill=self._c(outline, oa), width=max(1, round(ow * S)))
        self._put(l)

    def arc(self, cx, cy, r, start, end, col, a=1.0, w=1.0):
        l = self._layer(); ImageDraw.Draw(l).arc(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), start, end,
                                                 fill=self._c(col, a), width=max(1, round(w * S)))
        self._put(l)

    def text(self, x, y, s, size, col, a=1.0, anchor="ls", spacing=0.0):
        l = self._layer(); d = ImageDraw.Draw(l)
        f = ImageFont.truetype(FONT, int(size * S))
        try:
            f.set_variation_by_name("SemiBold")
        except Exception:
            pass
        if spacing:                                           # letter-spaced, for the HUD labels
            total = sum(d.textlength(ch, font=f) for ch in s) + spacing * S * (len(s) - 1)
            cx = x * S - (total if anchor[0] == "r" else total / 2 if anchor[0] == "m" else 0)
            for ch in s:
                d.text((cx, y * S), ch, font=f, fill=self._c(col, a), anchor="l" + anchor[1])
                cx += d.textlength(ch, font=f) + spacing * S
        else:
            d.text((x * S, y * S), s, font=f, fill=self._c(col, a), anchor=anchor)
        self._put(l)

    def logo(self, x, y, size, a=1.0):
        if not LOGO:
            return
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as t:
            png = t.name
        subprocess.run(["magick", "-background", "none", "-density", str(72 * size * S / 64), LOGO,
                        "-resize", f"{size * S}x{size * S}", png], check=True)
        lg = Image.open(png).convert("RGBA"); os.remove(png)
        if a < 1:
            lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
        l = self._layer(); l.paste(lg, (int(x * S), int(y * S)), lg); self._put(l)

    def save(self, path_noext):
        """Writes <path>.svg (the 2x picture inside an SVG of the 1x size) or, with --png, <path>.png at 1x."""
        if PNG_ONLY:
            self.im.resize((self.w, self.h), Image.LANCZOS).save(path_noext + ".png", optimize=True)
            return os.path.basename(path_noext) + ".png"
        b = io.BytesIO(); self.im.save(b, "PNG", optimize=True)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
               f'width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
               f'<image width="{self.w}" height="{self.h}" xlink:href="data:image/png;base64,'
               f'{base64.b64encode(b.getvalue()).decode()}"/></svg>')
        open(path_noext + ".svg", "w").write(svg)
        return os.path.basename(path_noext) + ".svg"


def segment_meter(a, x, y, n, lit, warn, step=8, w=5, h=3, col=TEAL, alpha=1.0):
    for i in range(n):
        a.rect(x + i * step, y, w, h, ORANGE if i < warn else col, alpha if i < lit else alpha * 0.28)


def ruler(a, x0, x1, y, every=6, col=TEAL, alpha=0.5, long_every=5):
    for i, x in enumerate(range(int(x0), int(x1), every)):
        a.line([(x + 0.5, y), (x + 0.5, y + (4 if i % long_every == 0 else 2))], col, alpha, 1)


BARS = [5, 9, 7, 12, 10, 15, 11, 8, 14, 17, 11]

# ---- the pictures ----------------------------------------------------------------------------------------

def right_panel():
    """theme_frame, anchored top right: rails in the top band, a HUD readout panel in the empty part of the tab row,
    the seam rail, and small readouts beside the toolbar buttons. The window buttons' corner stays clear."""
    W, H = 1200, 120
    a = Art(W, H); R = lambda d: W - d                      # x measured from the right edge
    # top band
    a.line([(R(1200), 1), (R(0), 1)], TEAL, 0.5, 1.2)
    a.line([(R(640), 1), (R(637), 4.5), (R(340), 4.5), (R(337), 1)], TEAL_L, 0.95, 1.3)
    a.rect(R(560), 0, 96, 3, ORANGE)
    a.rect(R(410), 0, 30, 3, ORANGE, 0.55)
    for i in range(7):
        a.rect(R(760) + i * 15, 3, 9, 1.6, TEAL, 0.65)
    segment_meter(a, R(300), 3, 20, 14, 4, step=11, w=7, h=3)
    a.line([(R(30), 1), (R(1.5), 1), (R(1.5), 9)], ORANGE, 1, 3)
    ruler(a, R(1180), R(780), 3, every=8, alpha=0.35)
    # readout panel in the tab row, kept to the right: it sits in the empty tab strip and only goes behind tabs when
    # many are open. Logo and name nearest the window buttons (tabs reach there last); the left end fades out.
    x0, x1, y0, y1, c = R(610), R(140), 10, 38, 7
    frame = [(x0 + c, y0), (x1, y0), (x1, y1 - c), (x1 - c, y1), (x0, y1), (x0, y0 + c)]
    a.poly(frame, TEAL, 0.045, TEAL, 0.32, 1)
    a.line([(x1 + 3, y0 + 2), (x1 + 3, y1 - c - 3)], ORANGE, 0.85, 2)                 # orange edge mark
    a.line([(x0 - 3, y0 + c + 3), (x0 - 3, y1 - 2)], TEAL_L, 0.45, 1.5)
    if STILL:
        for i in range(4):                                                               # chevrons, pointing out
            a.line([(x1 - 46 + i * 8, y0 + 8), (x1 - 40 + i * 8, (y0 + y1) / 2), (x1 - 46 + i * 8, y1 - 8)],
                   ORANGE if i == 3 else TEAL_L, 0.85 if i == 3 else 0.25 + i * 0.15, 1.6)
    lx = x1 - 182                                                                    # logo and name
    a.logo(lx, y0 + 4, 20, 0.9)
    a.text(lx + 27, y0 + 12, "TIBERIUS", 10.5, PALE, 0.8, spacing=2.2)
    a.text(lx + 27, y0 + 24, "NAV-LINK // ONLINE", 7.5, TEAL_L, 0.6, spacing=1.1)
    cx, cy, r = lx - 24, (y0 + y1) / 2, 9                                            # ring gauge
    a.arc(cx, cy, r, 0, 360, TEAL, 0.22, 1.3)
    if STILL:
        a.arc(cx, cy, r, 200, 470, TEAL_L, 0.7, 2)
        a.arc(cx, cy, r + 4, 290, 340, ORANGE, 0.85, 1.6)
    a.rect(cx - 2, cy - 2, 4, 4, ORANGE, 0.85)
    tx = cx - 150                                                                    # data columns
    a.text(tx, y0 + 12, "SYS", 7.5, TEAL, 0.4, spacing=1)
    a.text(tx + 27, y0 + 12, "0x3FE0D0", 7.5, TEAL_L, 0.55, spacing=0.8)
    a.text(tx, y0 + 23, "PWR", 7.5, TEAL, 0.4, spacing=1)
    segment_meter(a, tx + 27, y0 + 18, 10, 8, 0, step=5, w=3, h=5, col=TEAL_L, alpha=0.6)
    a.text(tx + 88, y0 + 12, "TBR-07", 7.5, ORANGE, 0.75, spacing=1)
    a.text(tx + 88, y0 + 23, "MK-IV", 7.5, TEAL_L, 0.45, spacing=1)
    gx = x0 + 10                                                                     # bar graph, fading left
    for i, hgt in enumerate(BARS if STILL else []):
        a.rect(gx + i * 6, y1 - 5 - hgt, 4, hgt, ORANGE if i == 9 else TEAL,
               0.7 if i == 9 else 0.12 + i * 0.03)
    a.line([(gx - 3, y1 - 4.5), (gx + 66, y1 - 4.5)], TEAL, 0.35, 1)
    # seam rail along the bottom of the tab row
    a.line([(R(1000), 42), (R(880), 42), (R(874), 40), (R(160), 40), (R(154), 42), (R(0), 42)], TEAL_L, 0.75, 1.2)
    a.rect(R(700), 39, 120, 2.5, ORANGE, 0.9)
    a.rect(R(560), 39.5, 14, 1.5, ORANGE, 0.7)
    a.rect(R(540), 39.5, 14, 1.5, ORANGE, 0.45)
    a.line([(R(8), 48), (R(3), 48), (R(3), 84)], TEAL, 0.5, 1.2)
    return a


def left_panel():
    """Anchored top left: rails in the top band and on the seam, brackets down the left edge, and a logo plate
    between the reload button and the address bar."""
    W, H = 700, 120
    a = Art(W, H)
    a.line([(1.5, 9), (1.5, 1), (30, 1)], ORANGE, 1, 3)
    a.line([(40, 1), (43, 4.5), (300, 4.5), (303, 1)], TEAL_L, 0.9, 1.3)
    a.rect(120, 0, 70, 3, ORANGE, 0.85)
    for i in range(10):
        a.rect(320 + i * 15, 3, 9, 1.6, TEAL, 0.5 - i * 0.035)
    ruler(a, 50, 110, 3, every=6, alpha=0.4)
    for i in range(5):                                                       # hatching after the dashes
        a.line([(490 + i * 7, 5), (494 + i * 7, 1)], TEAL, 0.55, 1.1)
    a.line([(540, 1), (543, 4.5), (660, 4.5), (663, 1)], TEAL_L, 0.7, 1.2)
    a.rect(580, 0, 30, 2.5, ORANGE, 0.7)
    a.line([(420, 5), (420, 13), (428, 13)], TEAL_L, 0.55, 1.2)                  # hanger into the tab row
    a.rect(418.5, 14.5, 3, 3, ORANGE, 0.65)
    # small bracket at the left end of the tab row (the first tab starts here when Firefox's title bar is on)
    a.line([(1, 12), (1, 36)], TEAL_L, 0.5, 1.2)
    a.rect(0, 19, 3, 10, ORANGE, 0.9)
    # seam rail
    a.line([(0, 42), (40, 42), (46, 40), (520, 40), (526, 42), (700, 42)], TEAL_L, 0.7, 1.2)
    a.rect(60, 39, 70, 2.5, ORANGE, 0.85)
    segment_meter(a, 150, 39.5, 10, 6, 0, step=9, w=6, h=1.5, alpha=0.7)
    a.rect(330, 39.5, 40, 2, TEAL_L, 0.75); a.rect(600, 39, 50, 2.5, ORANGE, 0.7)
    # button console: a frame made for the toolbar buttons to sit in. One bay per button (Firefox's buttons are 36 px
    # apart, the first bay starts at x 2). It has no closed right end: the rails fade out and slide under the address
    # bar, so it fits with 3, 4, 5 or more buttons and at any window width.
    T, B, N = 48, 84, 5
    end = 2 + N * 36
    a.poly([(2, T + 7), (9, T), (end, T), (end, B), (9, B), (2, B - 7)], TEAL, 0.10)
    a.line([(end, T), (9, T), (2, T + 7), (2, B - 7), (9, B), (end, B)], TEAL_L, 1.0, 1.4)
    for i in range(30):                                                      # the rails fade out to the right
        for y in (T, B):
            a.line([(end + i * 4, y), (end + i * 4 + 4, y)], TEAL_L, 1 - i / 30, 1.4)
    for i in range(1, N + 1):                                                # dividers: short stubs, clear of the icons
        x = 2 + i * 36
        a.line([(x, T), (x, T + 7)], TEAL_L, 0.9, 1.3); a.line([(x, B), (x, B - 7)], TEAL_L, 0.9, 1.3)
    for i in range(N):                                                       # a contact under each button
        x = 2 + i * 36
        a.rect(x + 11, B - 1.5, 14, 2.5, ORANGE if i == 0 else TEAL_L, (1.0 if i == 0 else 0.8) if STILL else 0.35)
        a.rect(x + 15, T - 0.5, 6, 1.5, TEAL_L, 0.5)
    a.line([(0.5, T + 12), (0.5, B - 12)], ORANGE, 0.9, 2)
    return a


def centre_piece():
    """Anchored top centre, so it stays in the middle at any window width: a notch in the top rail with an orange
    mark, hatching and rulers either side, two hangers reaching into the tab row, faint reticle corners behind the
    tabs, and a diamond marker with segments on the seam."""
    W, H = 1000, 48
    a = Art(W, H); cx = W / 2
    # top band
    a.line([(cx - 190, 1), (cx - 184, 5), (cx + 184, 5), (cx + 190, 1)], TEAL_L, 0.95, 1.3)
    a.rect(cx - 24, 0, 48, 3.5, ORANGE)
    a.rect(cx - 70, 0, 22, 2, ORANGE, 0.55); a.rect(cx + 48, 0, 22, 2, ORANGE, 0.55)
    for sgn in (-1, 1):
        for i in range(6):                                                   # hatching
            x = cx + sgn * (210 + i * 7)
            a.line([(x, 5), (x + 4 * sgn, 1)], TEAL, 0.6, 1.1)
        ruler(a, cx + sgn * 270 - (130 if sgn < 0 else 0), cx + sgn * 270 + (130 if sgn > 0 else 0), 2,
              every=7, alpha=0.4)
        hx = cx + sgn * 160                                                  # hangers into the tab row
        a.line([(hx, 5), (hx, 13), (hx + sgn * 8, 13)], TEAL_L, 0.6, 1.2)
        a.rect(hx - 1.5, 14.5, 3, 3, ORANGE, 0.7)
        for x, y, dx, dy in ((cx + sgn * 95, 11, -sgn, 1), (cx + sgn * 95, 36, -sgn, -1)):   # reticle corners
            a.line([(x + dx * 7, y), (x, y), (x, y + dy * 5)], TEAL, 0.28, 1)
    # seam
    a.poly([(cx, 37.5), (cx + 4, 41), (cx, 44.5), (cx - 4, 41)], ORANGE, 0.95)
    for sgn in (-1, 1):
        a.rect(cx + sgn * 14 - (34 if sgn < 0 else 0), 40, 34, 2, TEAL_L, 0.8)
        segment_meter(a, cx + sgn * 60 - (56 if sgn < 0 else 0), 40, 6, 6, 0, step=10, w=6, h=1.5, alpha=0.6)
        a.rect(cx + sgn * 130 - (30 if sgn < 0 else 0), 39.5, 30, 2.5, ORANGE, 0.75)
    return a


def grid_tile():
    """Repeated over the whole top area: a faint HUD grid with crosshairs, and scanlines."""
    W, H = 48, 48
    a = Art(W, H)
    for y in range(0, H, 4):
        a.rect(0, y, W, 1, TEAL, 0.03)
    a.rect(0, 0, W, 0.5, TEAL, 0.09); a.rect(0, 0, 0.5, H, TEAL, 0.09)
    a.rect(0, 0, 4, 0.5, TEAL_L, 0.22); a.rect(0, 0, 0.5, 4, TEAL_L, 0.22)
    a.rect(W - 3, 0, 3, 0.5, TEAL_L, 0.22); a.rect(0, H - 3, 0.5, 3, TEAL_L, 0.22)
    return a


def bottom_rail_tile():
    """Repeated along the bottom edge of the top area (under the toolbar, or under the bookmarks bar)."""
    W, H = 30, 6
    a = Art(W, H)
    a.line([(0, 4.5), (W, 4.5)], TEAL, 0.25, 1)
    for x, hgt in ((0.5, 3), (10.5, 1.5), (20.5, 1.5)):
        a.line([(x, 4.5 - hgt), (x, 4.5)], TEAL, 0.35, 1)
    return a


def bottom_right():
    W, H = 520, 6
    a = Art(W, H)
    segment_meter(a, W - 300, 1.5, 18, 12, 3, step=12, w=8, h=2.5, alpha=0.75)
    a.rect(W - 420, 2, 100, 2, ORANGE, 0.6)
    a.line([(W - 30, 4.5), (W - 1.5, 4.5), (W - 1.5, 0)], ORANGE, 0.9, 2)
    return a


# ---- the moving parts: animated PNGs laid over the still pictures --------------------------------------------
# Animated PNG on purpose: 30 steps a second cost far less processor time than animated SVG (which redraws 60 times
# a second). Everything runs on whole numbers of turns per loop, so the loop closes without a jump. No flashing.
SECONDS, FPS = 6, next((int(a[6:]) for a in sys.argv if a.startswith("--fps=")), 30)
FRAMES = SECONDS * FPS


def wave(t, turns=1, shift=0.0):
    """Soft breathing between 0 and 1."""
    return 0.5 + 0.5 * math.sin(2 * math.pi * (turns * t + shift))


class Moving(Art):
    """One frame. Lights are collected on one layer, which gets a blurred copy underneath as the glow."""

    def __init__(self, w, h):
        super().__init__(w, h)
        self.lights = self._layer(); self.d = ImageDraw.Draw(self.lights)

    def light(self, x, y, w, h, col, a=1.0):
        self.d.rectangle((x * S, y * S, (x + w) * S - 1, (y + h) * S - 1), fill=self._c(col, max(0, min(1, a))))

    def comet(self, pts, t, col=PALE, tail=46, w=1.8):
        """A point of light with a fading tail, running along the line pts; t 0-1 = start to end."""
        t %= 1
        seg = [math.dist(p, q) for p, q in zip(pts, pts[1:])]; total = sum(seg)

        def at(d):
            for (p, q), n in zip(zip(pts, pts[1:]), seg):
                if d <= n:
                    return p[0] + (q[0] - p[0]) * d / n, p[1] + (q[1] - p[1]) * d / n
                d -= n
            return pts[-1]
        head = t * (total + tail)                               # the tail runs out at the end before it starts again
        for i in range(tail):
            d = head - tail + i
            if 0 <= d <= total - 1:
                (x0, y0), (x1, y1) = at(d), at(d + 1)
                self.d.line((x0 * S, y0 * S, x1 * S, y1 * S), fill=self._c(col, ((i + 1) / tail) ** 1.6), width=round(w * S))

    def done(self):
        glow = self.lights.filter(ImageFilter.GaussianBlur(3 * S))
        glow.putalpha(glow.getchannel("A").point(lambda v: min(255, int(v * 2.6))))
        self._put(glow); self._put(self.lights)
        return self.im.resize((self.w, self.h), Image.LANCZOS)


def moving_left(t):
    a = Moving(700, 90); T, B, N = 48, 84, 5; end = 2 + N * 36
    a.comet([(40, 1), (43, 4.5), (300, 4.5), (303, 1)], t)                                        # top rail
    a.comet([(540, 1), (543, 4.5), (660, 4.5), (663, 1)], t + 0.45, ORANGE)
    a.comet([(0, 42), (40, 42), (46, 40), (520, 40), (526, 42), (700, 42)], t + 0.3, tail=70)     # seam
    a.comet([(2, 66), (2, T + 7), (9, T), (end + 60, T)], t, tail=70, w=3.2)                        # button frame: two lights
    a.comet([(2, 66), (2, B - 7), (9, B), (end + 60, B)], t, ORANGE, tail=70, w=3.2)                # part and run round it
    for i in range(N):                                                                            # contacts, in turn
        a.light(2 + i * 36 + 9, B - 2.5, 18, 3.5, ORANGE if i == 0 else PALE, wave(t, 2, -i / 7) ** 3)
    a.light(0, T + 12, 2, B - T - 24, ORANGE, wave(t, 2))                                          # left edge marks
    a.light(0, 19, 3, 10, ORANGE, wave(t, 2, 0.5))
    for i in range(10):                                                                           # dashes, a running light
        a.light(320 + i * 15, 3, 9, 1.6, TEAL_L, wave(t, 2, -i / 10) ** 5)
    a.light(418.5, 14.5, 3, 3, ORANGE, wave(t, 3))
    return a.done()


def moving_centre(t):
    W = 1000; a = Moving(W, 48); cx = W / 2
    for sgn in (-1, 1):                                                                           # out from the middle
        a.comet([(cx + sgn * 24, 5), (cx + sgn * 184, 5), (cx + sgn * 190, 1)], t, tail=40)
        a.comet([(cx + sgn * 8, 41), (cx + sgn * 250, 41)], t + 0.5, tail=50)
        for i in range(6):
            x = cx + sgn * (210 + i * 7)
            a.d.line((x * S, 5 * S, (x + 4 * sgn) * S, S), fill=a._c(TEAL_L, wave(t, 2, -i / 7) ** 3), width=round(1.4 * S))
        a.light(cx + sgn * 160 - 1.5, 14.5, 3, 3, ORANGE, wave(t, 3, 0.25))
    a.light(cx - 24, 0, 48, 3.5, ORANGE, wave(t, 2) * 0.9)
    k = 3 + 2.2 * wave(t, 2, 0.5)                                                                 # the diamond breathes
    a.d.polygon([((cx + dx * k) * S, (41 + dy * k) * S) for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0))], fill=a._c(ORANGE, 1))
    return a.done()


MASKS = {}


def logo_lights(a, lx, y0, t):
    """Logo and name: a light circles the logo, a gleam passes over the name, ONLINE breathes."""
    if not MASKS:                                           # the same drawing calls as right_panel(), as masks
        for k, f in (("logo", lambda m: m.logo(lx, y0 + 4, 20)),
                     ("name", lambda m: m.text(lx + 27, y0 + 12, "TIBERIUS", 10.5, PALE, spacing=2.2)),
                     ("link", lambda m: m.text(lx + 27, y0 + 24, "NAV-LINK // ONLINE", 7.5, PALE, spacing=1.1))):
            m = Art(a.w, a.h); f(m); MASKS[k] = m.im.getchannel("A")
    size = (a.w * S, a.h * S)

    def lit(mask, shade, col):
        l = Image.new("RGBA", size, a._c(col, 0)); l.putalpha(ImageChops.multiply(mask, shade))
        a.lights.alpha_composite(l)
    cx, cy = (lx + 10) * S, (y0 + 14.5) * S
    shade = Image.new("L", size, 0); d = ImageDraw.Draw(shade)                                    # light circling, long tail
    for i in range(90):
        ang = 360 * 2 * t - i * 2.5
        d.pieslice((cx - 40, cy - 40, cx + 40, cy + 40), ang - 2.7, ang, fill=int(255 * (1 - i / 90) ** 1.5))
    lit(MASKS["logo"], shade, PALE)
    k = wave(t, 2)                                                                                # the core glows
    a.d.ellipse((cx - 1.8 * S, cy - 1.8 * S, cx + 1.8 * S, cy + 1.8 * S), fill=a._c(ORANGE, 0.25 + 0.55 * k))
    shade = Image.new("L", size, 0); d = ImageDraw.Draw(shade)                                    # gleam over the name
    g = lx + 10 + 130 * ((2 * t) % 1)
    for i in range(-32, 33):
        x = g * S + i
        d.line((x + 6, (y0 + 2) * S, x - 6, (y0 + 14) * S), fill=int(255 * math.cos(i / 32 * math.pi / 2) ** 2), width=2)
    lit(MASKS["name"], shade, "#ffffff")
    shade = Image.new("L", size, 0); half = (lx + 27 + 56) * S                                    # ONLINE (second half)
    ImageDraw.Draw(shade).rectangle((half, 0, size[0], size[1]), fill=int(255 * wave(t, 2, 0.25)))
    lit(MASKS["link"], shade, TEAL_L)


def moving_right(t):
    W = 760; a = Moving(W, 90); R = lambda d: W - d
    x0, x1, y0, y1 = R(610), R(140), 10, 38
    lx = x1 - 182; cx, cy, r = lx - 24, 24, 9; tx = cx - 150
    a.arc(cx, cy, r, 200 + 360 * t, 470 + 360 * t, TEAL_L, 0.8, 2)                                # ring gauge
    a.arc(cx, cy, r + 4, 290 - 360 * t, 340 - 360 * t, ORANGE, 0.95, 1.6)
    for i, b in enumerate(BARS):                                                                  # bar graph
        h = max(3, min(18, b + 3.5 * math.sin(2 * math.pi * ((1 + i % 3) * t + i * 0.37))))
        f = int(h); col, al = (ORANGE, 0.7) if i == 9 else (TEAL, 0.16 + i * 0.035)
        a.rect(x0 + 10 + i * 6, y1 - 5 - f, 4, f, col, al)
        a.rect(x0 + 10 + i * 6, y1 - 6 - f, 4, 1, col, al * (h - f))                               # part of a pixel: no hopping
    for i in range(4):                                                                            # chevrons
        on = wave(t, 2, -i / 6) ** 3
        a.d.line([((x1 - 46 + i * 8 + d) * S, y * S) for d, y in ((0, y0 + 8), (6, cy), (0, y1 - 8))],
                 fill=a._c(ORANGE if i == 3 else TEAL_L, 0.3 + 0.7 * on), width=round(1.6 * S), joint="curve")
    for i in range(10):                                                                           # PWR meter fills and empties
        a.light(tx + 27 + i * 5, y0 + 18, 3, 5, PALE, 0.75 * max(0, min(1, wave(t) * 11 - i)))
    f = x0 + 7 + (x1 - x0 - 14) * t; fade = min(1, 6 * t, 6 * (1 - t))                            # scan beam over the panel
    for i in range(44):
        x = f - 44 + i
        if x > x0 + 2:
            a.rect(x, y0 + 1, 1, y1 - y0 - 2, TEAL_L, 0.22 * fade * (i / 44) ** 2)
    a.rect(f, y0 + 1, 1.2, y1 - y0 - 2, PALE, 0.45 * fade)
    a.comet([(R(640), 1), (R(637), 4.5), (R(340), 4.5), (R(337), 1)], t + 0.6)                    # top rail
    for i in range(20):
        a.light(R(300) + i * 11, 3, 7, 3, ORANGE if i < 4 else TEAL_L, wave(t, 2, -i / 20) ** 6)
    a.comet([(R(760), 40), (R(160), 40), (R(154), 42), (R(0), 42)], t + 0.15, tail=70)            # seam
    a.light(x1 + 2, y0 + 2, 2, y1 - y0 - 12, ORANGE, wave(t, 2))
    logo_lights(a, lx, y0, t)
    a.light(R(3), 1, 3, 9, ORANGE, wave(t, 2, 0.5))
    return a.done()


def save_moving(draw, path):
    draw(0)                                                 # prepares the logo masks once, before the helpers start
    with get_context("fork").Pool(4) as pool:
        fr = pool.map(draw, [n / FRAMES for n in range(FRAMES)], chunksize=FRAMES // 4)
    fr[0].save(path, save_all=True, append_images=fr[1:], duration=round(1000 / FPS), loop=0, disposal=0, blend=0)


def build(name, app, colours, gecko_id, min_version, homepage, keep_dir=None):
    tmp = tempfile.mkdtemp()
    img = os.path.join(tmp, "images"); os.makedirs(img)
    global STILL
    asked, STILL = STILL, STILL or app != "firefox"
    files = {k: f().save(os.path.join(img, k)) for k, f in
             (("header", right_panel), ("left", left_panel), ("centre", centre_piece), ("bottom-right", bottom_right),
              ("bottom-rail", bottom_rail_tile), ("grid", grid_tile))}
    STILL = asked
    moving = []
    if app == "firefox" and not STILL:                      # Thunderbird stays still
        for k, f, side in (("left", moving_left, "left top"), ("right", moving_right, "right top"), ("centre", moving_centre, "center top")):
            save_moving(f, os.path.join(img, f"moving-{k}.png")); moving.append((f"moving-{k}.png", side))
    top, under = files["header"], []
    if moving:                                              # the moving right panel lies over the still one
        top, under = "moving-right.png", ["header"]
        moving = [m for m in moving if m[0] != top]
    manifest = {
        "manifest_version": 2,
        "name": "Tiberius",
        "version": VERSION,
        "description": "Sci-fi HUD theme in teal and orange, matching the Tiberius theme for KDE Plasma.",
        "author": "Rey Osman",
        "homepage_url": homepage,
        "browser_specific_settings": {"gecko": {"id": gecko_id, "strict_min_version": min_version}},
        "theme": {"images": {"theme_frame": "images/" + top,                          # top right, on top
                              "additional_backgrounds": ["images/" + m for m, _ in moving] + ["images/" + files[k] for k in under +
                                                         ["left", "centre", "bottom-right", "bottom-rail", "grid"]]},
                   "properties": {"color_scheme": "dark", "content_color_scheme": "dark",   # Settings and other built-in pages dark
                                  "additional_backgrounds_alignment": [side for _, side in moving] + ["right top"] * len(under) + ["left top", "center top", "right bottom", "left bottom", "left top"],
                                  "additional_backgrounds_tiling": ["no-repeat"] * (len(moving) + len(under)) + ["no-repeat", "no-repeat", "no-repeat", "repeat-x", "repeat"]},
                   "colors": colours},
    }
    open(os.path.join(tmp, "manifest.json"), "w").write(json.dumps(manifest, indent=2))
    xpi = os.path.join(out, f"Tiberius-{app}.xpi")
    with zipfile.ZipFile(xpi, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(os.path.join(tmp, "manifest.json"), "manifest.json")
        for f in sorted(os.listdir(img)):
            z.write(os.path.join(img, f), "images/" + f)
    if keep_dir:
        import shutil
        shutil.rmtree(keep_dir, ignore_errors=True); shutil.copytree(tmp, keep_dir)
    print(name, "->", xpi)


build("Firefox", "firefox", FIREFOX, "tiberius-theme@reynsys", "115.0", "https://github.com/reynsys/Tiberius-Firefox",
      keep_dir=os.path.join(out, "theme-firefox"))
build("Thunderbird", "thunderbird", THUNDERBIRD, "tiberius-theme-tb@reynsys", "115.0", "https://github.com/reynsys/Tiberius")
