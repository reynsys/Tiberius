"""Weather icons for the Tiberius icon theme (used by make-tiberius-icons.py, added in 1.8).

They keep what makes the Breeze weather icons readable at a glance (a warm sun, pale clouds,
blue rain, white snow, a lightning bolt) but in Tiberius colours, drawn sharp, and set in the
middle of the usual cut-corner HUD plate. Every Breeze weather name is built from the same parts:
sun or moon, cloud type, rain / snow / hail, lightning, wind, fog.
"""
import math
import os
import re

TEAL, TEAL_L, ORANGE = "#22d3c5", "#5ae8dc", "#f28c38"
SUN_IN, MOON = "#ffc46b", "#e0a060"
CLOUD_LIGHT, CLOUD_MID, CLOUD_DARK, CLOUD_BACK = "#dbe9eb", "#a9bcc1", "#7f959b", "#5f757b"
HALO = "#0e1b20"            # dark edge that separates a cloud from what is behind it
RAIN, SNOW = "#5ae8dc", "#eef7f8"


def _sun(cx, cy, r):
    rays = []
    for i in range(8):
        a = i * math.pi / 4
        x1, y1 = cx + math.cos(a) * r * 1.4, cy + math.sin(a) * r * 1.4
        x2, y2 = cx + math.cos(a) * r * 1.9, cy + math.sin(a) * r * 1.9
        rays.append(f"M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}")
    return (f'<path d="{"".join(rays)}" stroke="{ORANGE}" stroke-width="{max(1.4, r * 0.26):.2f}" stroke-linecap="butt"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{ORANGE}"/>'
            f'<circle cx="{cx - r * 0.18:.2f}" cy="{cy - r * 0.18:.2f}" r="{r * 0.62:.2f}" fill="{SUN_IN}"/>')


def _moon(cx, cy, r):
    # crescent: the outer circle minus a circle moved up and to the right
    ox, oy, ir = cx + r * 0.5, cy - r * 0.4, r * 0.86
    d = math.hypot(ox - cx, oy - cy)
    a = (r * r - ir * ir + d * d) / (2 * d)
    h = math.sqrt(max(0.0, r * r - a * a))
    mx, my = cx + a * (ox - cx) / d, cy + a * (oy - cy) / d
    p1 = (mx + h * (oy - cy) / d, my - h * (ox - cx) / d)
    p2 = (mx - h * (oy - cy) / d, my + h * (ox - cx) / d)
    path = (f"M{p1[0]:.2f} {p1[1]:.2f}A{r} {r} 0 1 0 {p2[0]:.2f} {p2[1]:.2f}"
            f"A{ir:.2f} {ir:.2f} 0 0 1 {p1[0]:.2f} {p1[1]:.2f}Z")
    return (f'<path d="{path}" fill="{MOON}"/>'
            f'<circle cx="{cx - r * 0.35:.2f}" cy="{cy + r * 0.3:.2f}" r="{r * 0.12:.2f}" fill="#b97a3e"/>')


def _cloud(x, y, s, fill, halo=True):
    """A cloud whose flat bottom-left corner is at (x, y + 11*s), about 28*s wide."""
    parts = [(x + 7 * s, y + 6 * s, 5.2 * s), (x + 14.5 * s, y + 2.5 * s, 7.4 * s), (x + 21.5 * s, y + 6.6 * s, 4.8 * s)]
    base = (x + 7 * s, y + 6 * s, 14.5 * s, 5 * s)
    out = []
    if halo:
        w = max(1.6, 2.2 * s)
        for cx, cy, r in parts:
            out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{HALO}" stroke="{HALO}" stroke-width="{w:.2f}"/>')
        out.append(f'<rect x="{base[0]:.2f}" y="{base[1]:.2f}" width="{base[2]:.2f}" height="{base[3]:.2f}" '
                   f'fill="{HALO}" stroke="{HALO}" stroke-width="{w:.2f}"/>')
    for cx, cy, r in parts:
        out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}"/>')
    out.append(f'<rect x="{base[0]:.2f}" y="{base[1]:.2f}" width="{base[2]:.2f}" height="{base[3]:.2f}" fill="{fill}"/>')
    # HUD touch: a teal base line with an orange tip
    out.append(f'<path d="M{x + 3 * s:.2f} {y + 11.8 * s:.2f}H{x + 25 * s:.2f}" stroke="{TEAL}" stroke-width="{max(0.8, s):.2f}"/>')
    out.append(f'<path d="M{x + 21 * s:.2f} {y + 11.8 * s:.2f}H{x + 25 * s:.2f}" stroke="{ORANGE}" stroke-width="{max(0.8, s):.2f}"/>')
    return "".join(out)


def _drops(xs, y, colour=RAIN):
    return "".join(f'<path d="M{x + 1.6:.2f} {y:.2f}L{x:.2f} {y + 4.6:.2f}" stroke="{colour}" stroke-width="2"/>' for x in xs)


def _flake(x, y, r=2.4):
    d = "".join(f"M{x + math.cos(a) * r:.2f} {y + math.sin(a) * r:.2f}L{x - math.cos(a) * r:.2f} {y - math.sin(a) * r:.2f}"
                for a in (math.pi / 2, math.pi / 6, -math.pi / 6))
    return f'<path d="{d}" stroke="{SNOW}" stroke-width="1.3"/>'


def _hail(xs, y):
    return "".join(f'<circle cx="{x:.2f}" cy="{y + (i % 2) * 2.4:.2f}" r="1.5" fill="{SNOW}"/>' for i, x in enumerate(xs))


def _bolt(x, y):
    pts = [(x + 4, y), (x - 1, y + 7), (x + 2.6, y + 7), (x - 0.6, y + 13), (x + 7, y + 4.6), (x + 3.4, y + 4.6), (x + 6.4, y)]
    return f'<path d="M{"L".join(f"{a:.2f} {b:.2f}" for a, b in pts)}Z" fill="{ORANGE}" stroke="{HALO}" stroke-width="0.8"/>'


def _wind(y):
    return (f'<path d="M4 {y}H24M9 {y + 4}H32M2 {y + 8}H18" stroke="{TEAL_L}" stroke-width="1.8"/>'
            f'<path d="M24 {y}H27M32 {y + 4}H35" stroke="{ORANGE}" stroke-width="1.8"/>')


def _fog(thin):
    w = 1.6 if thin else 2.2
    op = 0.75 if thin else 1
    rows = (14, 19, 24, 29) if not thin else (18, 23, 28)
    out = []
    for i, yy in enumerate(rows):
        x1, x2 = (5, 35) if i % 2 == 0 else (9, 31)
        out.append(f'<path d="M{x1} {yy}H{x2}" stroke="{CLOUD_LIGHT}" stroke-width="{w}" stroke-opacity="{op}"/>')
    out.append(f'<path d="M31 {rows[-1] + 5}H35" stroke="{ORANGE}" stroke-width="{w}"/>')
    return "".join(out)


def art(name):
    """Weather picture in a 40 x 40 box for one Breeze weather icon name (without -symbolic)."""
    n = name
    night = "night" in n
    if "none-available" in n:
        return (_cloud(6, 9, 1.0, CLOUD_BACK, halo=False)
                + f'<path d="M15 34H25" stroke="{ORANGE}" stroke-width="2.4"/>')
    if n.startswith("weather-fog"):
        return _fog(False)
    if n.startswith("weather-mist"):
        return _fog(True)

    storm = "storm" in n
    wind = "wind" in n
    snow = "snow" in n
    hail = "hail" in n
    freezing = "freezing" in n
    rain = "showers" in n or "rain" in n
    scattered = "scattered" in n
    precip = snow or hail or rain or freezing or storm
    clear = n.startswith("weather-clear")
    few = n.startswith("weather-few-clouds")
    clouds = n.startswith("weather-clouds")
    many = n.startswith("weather-many-clouds")
    overcast = n.startswith("weather-overcast")
    # sun / moon: clear, few clouds and clouds always; rain, snow and storms only for the -day / -night names
    sky = clear or few or clouds or n.endswith("-day") or n.endswith("-night") or "-day-" in n or "-night-" in n
    out = []

    if clear:
        out.append(_moon(20, 17 if wind else 20, 11) if night else _sun(19 if wind else 20, 15 if wind else 20, 7.4 if wind else 8.6))
        if wind:
            out.append(_wind(28))
        return "".join(out)
    if few:
        out.append(_moon(16, 15, 10) if night else _sun(15, 15, 7.6))
        out.append(_cloud(12, 19 if not wind else 15, 0.92, CLOUD_LIGHT))
        if wind:
            out.append(_wind(30))
        return "".join(out)

    top = 6 if precip else 12                     # clouds move up to make room for rain or snow
    if sky:
        out.append(_moon(10, top + 3, 8) if night else _sun(10, top + 3, 6))
    if many or overcast:
        out.append(_cloud(11, top - 4, 0.95, CLOUD_BACK if overcast else CLOUD_MID))
        out.append(_cloud(2, top + 2, 1.18, CLOUD_MID if overcast else CLOUD_LIGHT))
    else:
        fill = CLOUD_DARK if storm else (CLOUD_MID if precip else CLOUD_LIGHT)
        out.append(_cloud(3, top + 1, 1.22, fill))
    by = top + 17                                  # just under the cloud
    if wind and not precip:
        out.append(_wind(by + 3))
    if storm:
        out.append(_bolt(16, by - 2))
    if hail:
        out.append(_hail((9, 16, 23, 30), by + 2))
    elif snow and ("rain" in n):
        out.append(_drops((9, 23), by + 1) + _flake(17, by + 4) + _flake(31, by + 4))
    elif snow:
        out.append("".join(_flake(x, by + 3 + (i % 2) * 3) for i, x in enumerate((10, 30) if scattered or storm else (8, 16, 24, 32))))
    elif freezing:
        out.append(_drops((9, 24) if scattered or storm else (8, 15, 22), by + 1) + _flake(31, by + 4))
    elif rain:
        xs = (10, 27) if (scattered or storm) else (8, 15, 22, 29)
        if storm:
            xs = (8, 30)
        out.append(_drops(xs, by + 1))
    return "".join(out)


def plate(inner):
    p = "M14 3H61V48L48 61H3V16Z"
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            f'<path d="{p}" fill="{TEAL}" fill-opacity="0.08" stroke="{TEAL}" stroke-width="1.6" stroke-linejoin="miter"/>'
            f'<path d="M61 48L48 61" stroke="{ORANGE}" stroke-width="3.2"/>'
            f'<path d="M3 16L14 3" stroke="{TEAL_L}" stroke-width="3.2"/>'
            f'<path d="M40 7H56" stroke="{ORANGE}" stroke-width="1.6"/>'
            f'<path d="M8 57H12M15 57H19M22 57H26" stroke="{TEAL}" stroke-width="1.6" stroke-opacity="0.7"/>'
            f'<g transform="translate(12 11)">{inner}</g></svg>')


def small(inner, px):
    # small sizes: no plate, and the picture fills the square (the art uses about 2..38)
    k = px / 36
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {px} {px}">'
            f'<g transform="scale({k:.4f}) translate(-2 -2)">{inner}</g></svg>')


def names(breeze_root):
    found = set()
    for root, _, files in os.walk(breeze_root):
        for f in files:
            if f.startswith("weather-") and f.endswith(".svg"):
                found.add(re.sub(r"-symbolic$", "", f[:-4]))
    return sorted(found)


def write(dst, breeze_root, small_sizes=(16, 22, 24)):
    """Write every weather icon (and its -symbolic twin) into <dst>/<size>/status. Returns the count."""
    count = 0
    for n in names(breeze_root):
        a = art(n)
        for suffix in ("", "-symbolic"):
            with open(os.path.join(dst, "scalable", "status", n + suffix + ".svg"), "w") as f:
                f.write(plate(a))
            for size in small_sizes:
                with open(os.path.join(dst, str(size), "status", n + suffix + ".svg"), "w") as f:
                    f.write(small(a, size))
        count += 1
    return count
