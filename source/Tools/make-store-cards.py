#!/usr/bin/env python3
"""KDE Store pictures, one set per product: the item itself on a dark Tiberius HUD card.
  <key>-card.png   1920x1080, first gallery picture
  <key>-logo.png   1024x1024, product logo (the store uses it as the Discover / Get New thumbnail)
  main-logo.png    1024x1024, logo of the main Tiberius page (the desktop on a HUD card)
The second gallery picture of every product is the wallpaper (Wallpapers/tiberius-hud.png).
Usage: make-store-cards.py <output folder> [sddm preview png]"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
PICS = os.path.join(root, "Store/pictures")
TEAL, TEAL_L, ORANGE, TEXT, GREY, BG = (34, 211, 197), (63, 224, 208), (242, 140, 56), (220, 227, 232), (138, 148, 156), (12, 14, 17)
FONT = os.path.join(here, "sources/fonts/Oxanium.ttf")


def font(px):
    return ImageFont.truetype(FONT, px)


def colors_panel():
    """swatches of the Tiberius colour scheme"""
    roles = [("BACKGROUND", (20, 23, 26)), ("VIEW", (26, 30, 34)), ("BUTTON", (42, 48, 55)),
             ("TEXT", TEXT), ("TEAL // FOCUS", TEAL), ("TEAL // HOVER", TEAL_L),
             ("ORANGE // NEUTRAL", ORANGE), ("POSITIVE", (60, 203, 138)), ("NEGATIVE", (232, 86, 70))]
    w, h = 1500, 640
    im = Image.new("RGB", (w, h), (16, 19, 22)); d = ImageDraw.Draw(im)
    cw = (w - 80 - 8 * 20) // 9
    for i, (name, c) in enumerate(roles):
        x = 40 + i * (cw + 20)
        d.polygon([(x + 18, 60), (x + cw, 60), (x + cw, 440), (x + cw - 18, 458), (x, 458), (x, 78)], fill=c, outline=TEAL)
        d.line([(x + cw, 440), (x + cw - 18, 458)], fill=ORANGE, width=4)
        d.text((x, 480), name, font=font(17), fill=GREY)
        d.text((x, 510), "#%02x%02x%02x" % c, font=font(22), fill=TEXT)
    return im


def hud_frame(d, box, cut, width=3):
    x0, y0, x1, y1 = box
    pts = [(x0 + cut, y0), (x1, y0), (x1, y1 - cut), (x1 - cut, y1), (x0, y1), (x0, y0 + cut), (x0 + cut, y0)]
    d.line(pts, fill=TEAL, width=width, joint="curve")
    d.line([(x1, y1 - cut), (x1 - cut, y1)], fill=ORANGE, width=width * 2)      # orange bottom-right cut
    d.line([(x0, y0 + cut), (x0 + cut, y0)], fill=TEAL_L, width=width * 2)      # bright top-left cut
    d.line([(x1 - 120, y0 + 10), (x1 - 12, y0 + 10)], fill=ORANGE, width=width)  # orange tick top-right
    for i in range(3):                                                           # dash ticks bottom-left
        d.line([(x0 + 14 + i * 18, y1 - 10), (x0 + 26 + i * 18, y1 - 10)], fill=TEAL, width=width)


def backdrop(w, h):
    wp = Image.open(os.path.join(root, "Wallpapers/tiberius-hud.png")).convert("RGB")
    s = max(w / wp.width, h / wp.height)
    wp = wp.resize((round(wp.width * s), round(wp.height * s)), Image.LANCZOS)
    wp = wp.crop(((wp.width - w) // 2, (wp.height - h) // 2, (wp.width - w) // 2 + w, (wp.height - h) // 2 + h))
    wp = wp.filter(ImageFilter.GaussianBlur(14))
    return Image.blend(Image.new("RGB", (w, h), BG), wp, 0.35)


def card(item, title, sub, w, h, out, crop=True):
    im = backdrop(w, h); d = ImageDraw.Draw(im)
    m = round(min(w, h) * 0.04)
    hud_frame(d, (m, m, w - m, h - m), round(m * 1.4))
    ts = round(min(w, h) * 0.05)
    d.rectangle([2 * m, 2 * m + ts * 0.25, 2 * m + ts * 0.45, 2 * m + ts * 0.7], fill=ORANGE)
    d.text((2 * m + ts * 0.8, 2 * m), "TIBERIUS // " + title, font=font(ts), fill=TEXT)
    d.text((2 * m + ts * 0.8, 2 * m + ts * 1.25), sub, font=font(round(ts * 0.45)), fill=TEAL)
    top = 2 * m + ts * 2.2
    aw, ah = w - 4 * m, h - top - 2.5 * m                      # area for the item
    it = item.convert("RGBA")
    if crop and it.width / it.height > 1.5 * aw / ah:                  # square logo: show the middle part, bigger
        cw = round(it.height * 1.25 * aw / ah)
        it = it.crop(((it.width - cw) // 2, 0, (it.width - cw) // 2 + cw, it.height))
    s = min(aw / it.width, ah / it.height)
    it = it.resize((round(it.width * s), round(it.height * s)), Image.LANCZOS)
    x, y = round((w - it.width) / 2), round(top + (ah - it.height) / 2)
    im.paste(it, (x, y), it)
    d.rectangle([x - 2, y - 2, x + it.width + 1, y + it.height + 1], outline=(*TEAL, ), width=1)
    im.save(out)


def main(dst, sddm_png=None):
    os.makedirs(dst, exist_ok=True)
    P = lambda n: Image.open(os.path.join(PICS, n))
    widgets = P("08-widgets.png")
    products = {
        "icons": (P("07-icons.png"), "ICONS", "SHARP HUD ICONS  ·  FOLDERS  ·  FILE TYPES  ·  WEATHER  ·  MENUS"),
        "cursors": (P("05-cursors.png"), "CURSORS", "CUT-CORNER HUD CURSOR SET"),
        "window-decoration": (P("12-windows.png"), "WINDOW DECORATION", "CUT CORNERS  ·  HUD BUTTONS  ·  ACTIVE + INACTIVE WINDOW"),
        "kvantum": (P("13-app-style.png"), "KVANTUM APP STYLE", "INSIDE APPS  ·  TABS  ·  CHECKBOXES  ·  BUTTONS  ·  DROP-DOWNS"),
        "plasma-style": (P("11-plasma-style.png"), "PLASMA STYLE", "PANEL  ·  POPUPS  ·  CALENDAR  ·  SYSTEM TRAY"),
        "clock": (P("14-desktop-clock.png"), "CLOCK", "HUD DESKTOP CLOCK  ·  MOON  ·  PANEL CLOCK + CALENDAR"),
        "astro": (P("15-astrometrics.png"), "ASTROMETRICS", "SUN  ·  MOON  ·  PLANETS  ·  DISTANCE  ·  RISE AND SET"),
        "keyboard": (widgets.crop((585, 0, 700, widgets.height)), "KEYBOARD LAYOUT", "LAYOUT INDICATOR FOR THE PANEL"),
        "konsole": (P("09-konsole.png"), "KONSOLE", "TERMINAL COLOUR SCHEME"),
        "colors": (colors_panel(), "COLOURS", "DARK COLOUR SCHEME IN TEAL AND ORANGE"),
        "wallpaper": (Image.open(os.path.join(root, "Wallpapers/tiberius-hud.png")), "HUD WALLPAPER",
                      "MOVING VIDEO + STILL PICTURE"),
        "grub": (P("16-grub.png"), "GRUB", "START-UP MENU  ·  MOVING DIALS  ·  LIVE COUNTDOWN  ·  FULL HD TO 4K"),
        "plymouth": (P("17-plymouth.png"), "START-UP ANIMATION", "PLYMOUTH  ·  THE WHOLE SCENE MOVES  ·  PASSWORD SCREEN"),
        "sddm": (Image.open(sddm_png) if sddm_png else P("10-sddm-login.png"), "SDDM LOGIN",
                 "PROFILE PICTURE  ·  4 COLOUR SETS"),
    }
    for key, (item, title, sub) in products.items():
        card(item, title, sub, 1920, 1080, os.path.join(dst, key + "-card.png"))
        logo_item = item.crop((0, 0, item.height, item.height)) if key == "clock" else item   # clock logo: the ring
        if key == "astro":
            logo_item = item.crop((0, 64, 292, 356))                                           # astro logo: the map
        if key == "grub":
            logo_item = item.crop((190, 285, 770, 865))                                        # grub logo: the ring
        if key == "plymouth":
            logo_item = item.crop((735, 375, 1185, 825))                                       # animation logo: the ring
        card(logo_item, title, sub, 1024, 1024, os.path.join(dst, key + "-logo.png"), crop=key not in ("colors", "plasma-style"))
    # main page (Tiberius global theme): a SQUARE first picture. KDE's Get New dialog (KNewStuff 6.33) puts wide pictures
    # at the top of a square box with a centred white backing, which shows as a white band under them.
    card(P("01-desktop.png"), "GLOBAL THEME", "WHOLE DESKTOP  ·  ONE CLICK  ·  SCI-FI HUD", 1024, 1024,
         os.path.join(dst, "main-logo.png"), crop=False)
    print("store cards ->", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
