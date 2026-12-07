"""Independently devised schematic geometry, not copied standard figures.

Drafting kit for the 18 API 610 constructions: section views (hatched walls,
white cavities), rotating parts in the accent colour, dash-dot centrelines.
Every defining feature is a ``data-feature`` group so tests can check that the
drawing shows what the classification requires (``classification.json``).
Geometry is symbolic: features, not manufacturing proportions.
"""

import math
from html import escape

from pump.vibration import PUMP_TYPES

W, H = 440, 240
SW = 1.4  # outline width
INK, THIN = "@chart-ink", "@chart-tick"
WALL, BODY, PALE = "@surface-muted", "@surface-alt", "@surface"
ROTOR, ROTOR_FILL = "@accent", "@selection-bg"


# --------------------------------------------------------------- primitives
def _n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def _d(pts, close=True):
    d = "M" + " L".join(f"{_n(x)} {_n(y)}" for x, y in pts)
    return d + ("Z" if close else "")


def R(x, y, w, h):
    """Rectangle as a polygon."""
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def mirror_y(pts, cy):
    return [(x, 2 * cy - y) for x, y in pts]


def mirror_x(pts, cx):
    return [(2 * cx - x, y) for x, y in pts]


def bez(p0, c, p1, n=8):
    """Quadratic Bezier sampled as points (excluding p0)."""
    out = []
    for i in range(1, n + 1):
        t = i / n
        a, b, e = (1 - t) ** 2, 2 * (1 - t) * t, t * t
        out.append((a * p0[0] + b * c[0] + e * p1[0], a * p0[1] + b * c[1] + e * p1[1]))
    return out


def group(feature, shapes):
    return f'<g data-feature="{feature}">{shapes}</g>'


def poly(pts, fill="none", stroke=None, width=None, close=True, extra=""):
    attrs = f' fill="{fill}"'
    if stroke:
        attrs += f' stroke="{stroke}"'
    if width is not None:
        attrs += f' stroke-width="{_n(width)}"'
    return f'<path d="{_d(pts, close)}"{attrs}{extra}/>'


def rect(x, y, w, h, fill=BODY, rx=0):
    r = f' rx="{_n(rx)}"' if rx else ""
    return f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}"{r} fill="{fill}"/>'


def line(*pts, stroke=INK, width=SW, extra=""):
    return poly(pts, stroke=stroke, width=width, close=False, extra=extra)


def circle(x, y, r, fill="none", stroke=None, width=None):
    s = f' stroke="{stroke}"' if stroke else ""
    w = f' stroke-width="{_n(width)}"' if width is not None else ""
    return f'<circle cx="{_n(x)}" cy="{_n(y)}" r="{_n(r)}" fill="{fill}"{s}{w}/>'


def centerline(x1, y1, x2, y2):
    return line(
        (x1, y1),
        (x2, y2),
        stroke=THIN,
        width=0.7,
        extra=' stroke-dasharray="9 2.5 1.5 2.5"',
    )


def _hatch(pts, step=5.0, sign=1):
    """45-degree hatch lines clipped to a simple polygon (even-odd)."""
    f = [(x + sign * y) for x, y in pts]
    lo, hi = min(f), max(f)
    segs = []
    c = (int(lo / step) + 1) * step
    while c < hi:
        xs = []
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]
            fp, fq = p[0] + sign * p[1] - c, q[0] + sign * q[1] - c
            if (fp > 0) != (fq > 0):
                t = fp / (fp - fq)
                xs.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            segs.append(f"M{_n(a[0])} {_n(a[1])}L{_n(b[0])} {_n(b[1])}")
        c += step
    return "".join(segs)


def section(solids, cavities=(), sign=1, step=5.0):
    """Sectioned part: solids hatched, cavities cut out; overlaps merge.

    Outlines are drawn at double width first and half covered by the fills,
    so overlapping solids (or cavities) read as one outline.
    """
    out = [poly(p, stroke=INK, width=2 * SW) for p in solids]
    for p in solids:
        out.append(poly(p, fill=WALL))
        out.append(
            f'<path d="{_hatch(p, step, sign)}" fill="none" stroke="{THIN}" stroke-width="0.6"/>'
        )
    out += [poly(p, stroke=INK, width=2 * SW) for p in cavities]
    out += [poly(p, fill=PALE) for p in cavities]
    return "".join(out)


def solid(pts, fill=BODY):
    return poly(pts, fill=fill, stroke=INK, width=SW)


def arrow(x, y, dx, dy, size=6):
    """Small flow arrow head at (x, y) pointing along (dx, dy)."""
    px, py = -dy, dx
    pts = [
        (x + dx * size, y + dy * size),
        (x + px * size * 0.55, y + py * size * 0.55),
        (x - px * size * 0.55, y - py * size * 0.55),
    ]
    return poly(pts, fill=ROTOR, stroke=ROTOR, width=0.8)


# ------------------------------------------------------- rotating elements
def _impeller_half(R_, b, L, re, rh):
    """Meridional half of a closed impeller in (u axial, r radial) coordinates.

    u = 0 is the back shroud; the eye faces +u.
    """
    front = bez((b, R_), (b + 0.15 * (L - b), re + 0.25 * (R_ - re)), (L, re), 8)
    return [(0, rh), (0, R_), (b, R_)] + front + [(L, rh + 1), (L - 3, rh)]


def impeller(ox, oy, axis, R_=30, b=7, L=18, re=11, rh=5, double=False, halves=(1, -1)):
    """Closed impeller section (both halves) with a passage line.

    ``axis`` is the unit vector the eye faces; ``double`` mirrors it into a
    double-suction impeller (eyes facing both ways).
    """
    ax, ay = axis
    rx, ry = (
        (0, -1) if ax else (1, 0)
    )  # radial: screen-up (horizontal), right (vertical)
    out = []
    sides = (1, -1) if double else (1,)
    for side in sides:
        for sr in halves:
            half = _impeller_half(R_, b, L, re, rh)
            pts = [
                (ox + side * u * ax + sr * r * rx, oy + side * u * ay + sr * r * ry)
                for u, r in half
            ]
            out.append(poly(pts, fill=ROTOR_FILL, stroke=ROTOR, width=1.2))
            # vane passage line: tip mid-width to the eye
            mid = bez(
                (b * 0.5, R_ - 2),
                (b * 0.5 + 0.2 * L, re + 0.35 * (R_ - re)),
                (L - 3, re - 2.5),
                6,
            )
            mid = [(b * 0.5, R_ - 2)] + mid
            out.append(
                line(
                    *[
                        (
                            ox + side * u * ax + sr * r * rx,
                            oy + side * u * ay + sr * r * ry,
                        )
                        for u, r in mid
                    ],
                    stroke=ROTOR,
                    width=0.8,
                )
            )
    return "".join(out)


def shaft_h(x1, x2, cy, r=4.5):
    return poly(R(x1, cy - r, x2 - x1, 2 * r), fill=ROTOR_FILL, stroke=ROTOR, width=1.2)


def shaft_v(cx, y1, y2, r=4.5):
    return poly(R(cx - r, y1, 2 * r, y2 - y1), fill=ROTOR_FILL, stroke=ROTOR, width=1.2)


def bearing(x, y, s=8):
    """Rolling-bearing symbol: square with crossed diagonals."""
    return poly(R(x, y, s, s), fill=PALE, stroke=INK, width=1.0) + line(
        (x, y), (x + s, y + s), (x + s, y), (x, y + s), width=0.8
    )


def bearings_h(x, cy, r=4.5, s=8):
    return bearing(x, cy - r - s, s) + bearing(x, cy + r, s)


def bearings_v(cx, y, r=4.5, s=8):
    return bearing(cx - r - s, y, s) + bearing(cx + r, y, s)


def seal_h(x, cy, r=4.5):
    return poly(R(x, cy - r - 5, 7, 5), fill="@steel", stroke=INK, width=0.8) + poly(
        R(x, cy + r, 7, 5), fill="@steel", stroke=INK, width=0.8
    )


def seal_v(cx, y, r=4.5):
    return poly(R(cx - r - 5, y, 5, 7), fill="@steel", stroke=INK, width=0.8) + poly(
        R(cx + r, y, 5, 7), fill="@steel", stroke=INK, width=0.8
    )


def coupling_flex_h(x1, x2, cy, h=11):
    """Two hubs and a flexible element (zigzag) between them."""
    hub = (x2 - x1 - 6) / 2
    zig = [(x1 + hub + 0.5, cy - h + 2)]
    for i in range(1, 7):
        zig.append(
            (x1 + hub + (5.5 if i % 2 else 0.5), cy - h + 2 + i * (2 * h - 4) / 6)
        )
    return (
        poly(R(x1, cy - h, hub, 2 * h), fill=ROTOR_FILL, stroke=ROTOR, width=1.2)
        + poly(
            R(x2 - hub, cy - h, hub, 2 * h), fill=ROTOR_FILL, stroke=ROTOR, width=1.2
        )
        + line(*zig, stroke=ROTOR, width=1.0)
    )


def coupling_flex_v(cx, y1, y2, h=11):
    hub = (y2 - y1 - 6) / 2
    zig = [(cx - h + 2, y1 + hub + 0.5)]
    for i in range(1, 7):
        zig.append(
            (cx - h + 2 + i * (2 * h - 4) / 6, y1 + hub + (5.5 if i % 2 else 0.5))
        )
    return (
        poly(R(cx - h, y1, 2 * h, hub), fill=ROTOR_FILL, stroke=ROTOR, width=1.2)
        + poly(
            R(cx - h, y2 - hub, 2 * h, hub), fill=ROTOR_FILL, stroke=ROTOR, width=1.2
        )
        + line(*zig, stroke=ROTOR, width=1.0)
    )


def coupling_rigid_v(cx, y1, y2, h=13):
    """Flanged rigid coupling with through-bolts."""
    mid = (y1 + y2) / 2
    out = poly(R(cx - h, y1, 2 * h, mid - y1), fill=ROTOR_FILL, stroke=ROTOR, width=1.2)
    out += poly(
        R(cx - h, mid, 2 * h, y2 - mid), fill=ROTOR_FILL, stroke=ROTOR, width=1.2
    )
    for bx in (cx - h + 4, cx + h - 4):
        out += line((bx, y1 + 2), (bx, y2 - 2), stroke=INK, width=1.6)
    return out


# ------------------------------------------------------- stationary bodies
def motor_h(x0, x1, cy, r, base_y=None, feet=True):
    """Horizontal electric motor: fan cowl, finned frame, terminal box, feet."""
    out = rect(x0, cy - r + 4, 12, 2 * r - 8, BODY, 3)
    out += rect(x0 + 10, cy - r, x1 - x0 - 16, 2 * r, BODY, 3)
    out += rect(x1 - 6, cy - r * 0.62, 6, r * 1.24, BODY)
    fins = "".join(
        f"M{_n(x)} {_n(cy - r + 4)}V{_n(cy + r - 4)}"
        for x in range(int(x0 + 18), int(x1 - 12), 7)
    )
    out += f'<path d="{fins}" fill="none" stroke="{THIN}" stroke-width="0.7"/>'
    tb = (x0 + x1) / 2
    out += rect(tb - 12, cy - r - 9, 24, 9, BODY, 1)
    if feet and base_y is not None:
        for fx in (x0 + 18, x1 - 30):
            out += solid(
                [(fx, cy + r), (fx + 12, cy + r), (fx + 16, base_y), (fx - 4, base_y)]
            )
    return group("driver", f'<g stroke="{INK}" stroke-width="{SW}">{out}</g>')


def motor_v(cx, y0, y1, r):
    """Vertical motor: fan cowl on top, finned frame, flange at the bottom."""
    out = rect(cx - r + 4, y0, 2 * r - 8, 10, BODY, 3)
    out += rect(cx - r, y0 + 8, 2 * r, y1 - y0 - 14, BODY, 3)
    fins = "".join(
        f"M{_n(cx - r + 4)} {_n(y)}H{_n(cx + r - 4)}"
        for y in range(int(y0 + 15), int(y1 - 8), 6)
    )
    out += f'<path d="{fins}" fill="none" stroke="{THIN}" stroke-width="0.7"/>'
    out += rect(cx + r, y0 + 18, 9, 18, BODY, 1)
    out += rect(cx - r - 6, y1 - 6, 2 * r + 12, 6, BODY)
    return group("driver", f'<g stroke="{INK}" stroke-width="{SW}">{out}</g>')


def baseplate(x1, x2, y):
    return group("baseplate", solid(R(x1, y, x2 - x1, 9), WALL))


def flange_v(x, cy, h, t=7):
    """Flange seen edge-on on a horizontal pipe end (vertical bar)."""
    return R(x, cy - h, t, 2 * h)


def flange_h(cx, y, w, t=7):
    return R(cx - w, y, 2 * w, t)


def nozzle_face(x, y, r=12):
    """Flange seen face-on: rim, bore and bolt circle."""
    out = circle(x, y, r, PALE, INK, SW) + circle(x, y, r * 0.55, WALL, INK, 1.0)
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        out += circle(x + 0.8 * r * math.cos(a), y + 0.8 * r * math.sin(a), 1.2, INK)
    return out


def ground(x1, x2, y):
    """Floor line with short soil ticks under it."""
    ticks = "".join(
        f"M{_n(x)} {_n(y)}l-5 6" for x in range(int(x1) + 6, int(x2) + 1, 8)
    )
    return line((x1, y), (x2, y)) + (
        f'<path d="{ticks}" fill="none" stroke="{THIN}" stroke-width="0.7"/>'
    )


def liquid(x1, x2, y):
    """Liquid level: dashed line and the inverted-triangle level mark."""
    tx = x2 - 16
    return (
        line((x1, y), (x2, y), stroke=ROTOR, width=1.0, extra=' stroke-dasharray="5 3"')
        + poly(
            [(tx - 5, y - 8), (tx + 5, y - 8), (tx, y - 1)],
            fill=PALE,
            stroke=ROTOR,
            width=1.0,
        )
        + line((tx - 4, y + 4), (tx + 4, y + 4), stroke=ROTOR, width=1.0)
        + line((tx - 2, y + 7), (tx + 2, y + 7), stroke=ROTOR, width=1.0)
    )


# ------------------------------------------------- horizontal overhung (OH)
def oh_casing(x0, cy, up=None):
    """End-suction volute casing in section: impeller chamber, top discharge,
    axial suction to the right; ``x0`` is the back-cover face."""
    up = up if up is not None else cy - 88
    top, bot = cy - 54, cy + 52
    right = x0 + 78
    solids = [
        [(x0, top), (right - 16, top)]
        + bez((right - 16, top), (right, top), (right, top + 16), 4)
        + [(right, cy + 36)]
        + bez((right, cy + 36), (right, bot), (right - 16, bot), 4)
        + [(x0, bot)],
        R(x0 + 20, up + 6, 24, top - up),  # discharge neck
        flange_h(x0 + 32, up, 21),
        R(right - 2, cy - 21, 48, 42),  # suction neck
        flange_v(right + 46, cy, 29),
    ]
    cavities = [
        [(x0 + 8, top + 8), (right - 18, top + 8)]
        + bez((right - 18, top + 8), (right - 8, top + 8), (right - 8, top + 18), 4)
        + [(right - 8, cy + 34)]
        + bez((right - 8, cy + 34), (right - 8, bot - 8), (right - 18, bot - 8), 4)
        + [(x0 + 8, bot - 8)],
        R(x0 + 26, up, 12, top - up + 10),
        R(right - 10, cy - 14, 63, 28),
    ]
    flow = arrow(right + 62, cy, -1, 0) + arrow(x0 + 32, up - 6, 0, -1)
    return (
        group("pump-casing", section(solids, cavities) + flow),
        (x0 + 6, cy),
    )


def horizontal_oh(code):
    cy, base = 116, 199
    out = [baseplate(14, 426, base), centerline(8, cy, 432, cy)]
    if code == "OH6":
        return gear_oh6(out, base)
    out.append(motor_h(14, 120, cy, 27, base))
    out.append(
        group(
            "flexible-coupling", shaft_h(120, 132, cy) + coupling_flex_h(130, 156, cy)
        )
    )
    # single bearing housing (section): DE and NDE bearings
    hx0, hx1 = 160, 248
    housing = section(
        [R(hx0, cy - 25, hx1 - hx0, 50), R(hx0 + 20, cy + 22, 48, 10)],
        [R(hx0 + 7, cy - 15, hx1 - hx0 - 14, 30)],
    )
    housing += bearings_h(hx0 + 10, cy) + bearings_h(hx1 - 18, cy)
    out.append(group("single-bearing-housing", housing))
    if code == "OH1":
        out.append(
            group(
                "bearing-frame-foot",
                solid(
                    [
                        (hx0 + 30, cy + 32),
                        (hx0 + 58, cy + 32),
                        (hx0 + 62, base),
                        (hx0 + 26, base),
                    ]
                ),
            )
        )
    casing, eye = oh_casing(268, cy)
    cover = section([R(248, cy - 32, 20, 64)], [R(252, cy - 14, 16, 28)])
    out.append(group("back-cover", cover + seal_h(255, cy)))
    out.append(casing)
    rotor = shaft_h(132, 290, cy) + impeller(
        276, cy, (1, 0), R_=40, b=8, L=26, re=14, rh=6
    )
    rotor += poly(R(302, cy - 5, 6, 10), fill=ROTOR_FILL, stroke=ROTOR, width=1.2)
    out.append(group("single-stage", group("overhung-impeller", rotor)))
    if code == "OH1":
        feet = "".join(
            solid([(fx, cy + 52), (fx + 16, cy + 52), (fx + 22, base), (fx - 6, base)])
            for fx in (276, 318)
        )
        out.append(group("foot-support", feet))
    else:
        pads = solid(R(256, cy - 1, 22, 8)) + solid(R(332, cy - 1, 22, 8))
        legs = solid(R(261, cy + 7, 11, base - cy - 7)) + solid(
            R(337, cy + 7, 11, base - cy - 7)
        )
        out.append(group("centerline-support", legs + pads))
    return "".join(out)


def gear_oh6(out, base):
    ci, cp = 150, 98  # input and pinion (output) shaft heights
    out[1] = centerline(8, ci, 160, ci) + centerline(150, cp, 432, cp)
    out.append(motor_h(14, 104, ci, 23, base))
    out.append(
        group(
            "flexible-driver-gear-coupling",
            shaft_h(104, 116, ci) + coupling_flex_h(114, 138, ci, 10),
        )
    )
    gx0, gx1, gy0, gy1 = 142, 262, 56, 186
    box = section(
        [R(gx0, gy0, gx1 - gx0, gy1 - gy0)],
        [R(gx0 + 7, gy0 + 7, gx1 - gx0 - 14, gy1 - gy0 - 14)],
        sign=-1,
    )
    bull = circle(196, ci, 36, ROTOR_FILL, ROTOR, 1.2) + circle(
        196, ci, 31, "none", ROTOR, 0.6
    )
    pinion = circle(228, cp, 13, ROTOR_FILL, ROTOR, 1.2) + circle(
        228, cp, 9.5, "none", ROTOR, 0.6
    )
    feet = solid(
        [(gx0 + 8, gy1), (gx0 + 30, gy1), (gx0 + 34, base), (gx0 + 4, base)]
    ) + solid([(gx1 - 30, gy1), (gx1 - 8, gy1), (gx1 - 4, base), (gx1 - 34, base)])
    out.append(
        group(
            "integral-gearbox",
            box
            + feet
            + shaft_h(138, gx1 - 6, ci)
            + bull
            + bearings_h(gx0 + 8, ci)
            + bearings_h(gx1 - 15, ci)
            + bearings_h(gx1 - 15, cp),
        )
    )
    casing, _ = oh_casing(274, cp, up=22)
    out.append(
        group(
            "seal",
            section([R(262, cp - 24, 12, 48)], [R(266, cp - 12, 8, 24)])
            + seal_h(266, cp),
        )
    )
    out.append(casing)
    rotor = (
        shaft_h(214, 296, cp, 4)
        + pinion
        + impeller(282, cp, (1, 0), R_=38, b=8, L=24, re=14, rh=5)
    )
    out.append(
        group(
            "single-stage",
            group("overhung-impeller", group("gear-output-shaft-impeller", rotor)),
        )
    )
    out.append(
        group(
            "casing-support",
            solid([(286, cp + 52), (330, cp + 52), (336, base), (280, base)]),
        )
    )
    return "".join(out)


# ------------------------------------------------- vertical in-line (OH3-5)
def inline_oh(code):
    cx, ny = 220, 204  # shaft axis, nozzle centreline
    out = [centerline(cx, 4, cx, 236), centerline(48, ny, 392, ny)]
    top = 154
    solids = [
        [
            (172, top + 8),
            (180, top),
            (260, top),
            (268, top + 8),
            (268, 230),
            (172, 230),
        ],
        R(62, ny - 16, 112, 32),
        flange_v(56, ny, 26),
        R(266, ny - 16, 112, 32),
        flange_v(377, ny, 26),
    ]
    cavities = [
        [(184, top + 10), (256, top + 10), (256, ny - 12), (184, ny - 12)],  # volute
        R(56, ny - 9, 182, 18),  # suction passage under the eye
        R(cx - 9, ny - 14, 18, 8),  # eye opening
        R(246, ny - 14, 10, 6),
        R(246, ny - 9, 138, 18),  # discharge passage
    ]
    flow = arrow(46, ny, 1, 0) + arrow(392, ny, 1, 0)
    casing = section(solids, cavities)
    out.append(group("pump-casing", casing))
    out.append(
        group(
            "vertical-inline-connections",
            poly(flange_v(56, ny, 26), stroke=INK, width=SW)
            + poly(flange_v(377, ny, 26), stroke=INK, width=SW)
            + flow,
        )
    )
    out.append(group("foot", solid(R(196, 230, 48, 8), WALL)))
    cover = section([R(196, top - 12, 48, 14)], [R(cx - 8, top - 12, 16, 14)]) + seal_v(
        cx, top - 10
    )
    out.append(group("casing-cover", cover))
    imp = impeller(cx, ny - 13, (0, 1), R_=30, b=7, L=16, re=9, rh=5)
    if code == "OH3":
        out.append(motor_v(cx, 6, 74, 32))
        legs = solid(R(178, 74, 10, top - 74)) + solid(R(252, 74, 10, top - 74))
        legs += solid(R(172, 140, 96, 6), WALL)
        out.append(group("separate-bearing-bracket", legs))
        bh = section([R(202, 102, 36, 40)], [R(cx - 9, 108, 18, 28)], sign=-1)
        bh += bearings_v(cx, 110) + bearings_v(cx, 124)
        out.append(group("integral-pump-bearing-housing", bh))
        out.append(
            group(
                "flexible-coupling",
                shaft_v(cx, 74, 82) + coupling_flex_v(cx, 80, 100, 10),
            )
        )
        shaft = shaft_v(cx, 100, ny - 13)
    elif code == "OH4":
        out.append(motor_v(cx, 8, 84, 32))
        legs = solid(R(182, 84, 10, top - 84 - 12)) + solid(
            R(248, 84, 10, top - 84 - 12)
        )
        out.append(group("motor-bracket", legs))
        out.append(
            group(
                "rigid-shaft-coupling",
                shaft_v(cx, 84, 104) + coupling_rigid_v(cx, 102, 126),
            )
        )
        shaft = shaft_v(cx, 126, ny - 13)
    else:
        out.append(motor_v(cx, 24, 112, 34))
        adapter = section(
            [[(184, 112), (256, 112), (248, top - 12), (192, top - 12)]],
            [R(cx - 10, 112, 20, top - 124)],
        )
        out.append(group("motor-adapter", adapter))
        out.append(group("direct-driver-shaft-impeller", shaft_v(cx, 112, ny - 13)))
        shaft = ""
    out.append(group("single-stage", group("overhung-impeller", shaft + imp)))
    return "".join(out)


# ----------------------------------------------------- between bearings (BB)
def bb_bearing(x, cy, base, w=30):
    """Bearing housing (section) on its pedestal."""
    housing = section([R(x, cy - 22, w, 44)], [R(x + 5, cy - 13, w - 10, 26)])
    housing += bearings_h(x + w / 2 - 4, cy)
    ped = solid([(x + 4, cy + 22), (x + w - 4, cy + 22), (x + w, base), (x, base)])
    return ped + housing


def between_bearings(code, variant):
    cy, base = 112, 199
    multistage = code in ("BB3", "BB4", "BB5")
    out = [baseplate(10, 430, base), centerline(6, cy, 434, cy)]
    out.append(motor_h(10, 84, cy, 23, base))
    out.append(
        group(
            "flexible-coupling", shaft_h(84, 94, cy) + coupling_flex_h(92, 114, cy, 10)
        )
    )
    x0, x1 = 152, 330  # casing ends
    if code == "BB5":
        hr, wall = 56, 9
    elif multistage:
        hr, wall = 44, 8
    else:
        hr, wall = 52, 8
    # casing silhouette (upper half); the lower half is shown in elevation
    neck = 22
    if multistage:
        upper = [
            (x0, cy),
            (x0, cy - neck),
            (x0 + 14, cy - neck),
            (x0 + 20, cy - hr),
            (x1 - 20, cy - hr),
            (x1 - 14, cy - neck),
            (x1, cy - neck),
            (x1, cy),
        ]
    else:
        mid = (x0 + x1) / 2
        upper = [
            (x0, cy),
            (x0, cy - neck),
            (x0 + 18, cy - neck),
            (x0 + 26, cy - hr + 12),
        ]
        upper += bez(
            (x0 + 26, cy - hr + 12), (mid - 30, cy - hr + 4), (mid, cy - hr), 5
        )
        upper += bez(
            (mid, cy - hr), (mid + 30, cy - hr + 4), (x1 - 26, cy - hr + 12), 5
        )
        upper += [(x1 - 18, cy - neck), (x1, cy - neck), (x1, cy)]
    inner = [
        (x0 + 22, cy - 6),
        (x0 + 24, cy - hr + wall + 6),
        (x1 - 24, cy - hr + wall + 6),
        (x1 - 22, cy - 6),
    ]
    if not multistage:
        inner = [(x0 + 26, cy - 6), (x0 + 30, cy - hr + wall + 10)]
        inner += bez(
            (x0 + 30, cy - hr + wall + 10),
            ((x0 + x1) / 2, cy - hr + wall - 6),
            (x1 - 30, cy - hr + wall + 10),
            8,
        )
        inner += [(x1 - 26, cy - 6)]
    lower = mirror_y(upper, cy)
    solids, cavities = [upper], [inner + [(x1 - 22, cy), (x0 + 22, cy)]]
    nozzle_x = (x0 + 46, x1 - 46) if multistage else (x0 + 50, x1 - 50)
    top_nozzles = code in ("BB2", "BB4", "BB5")
    if top_nozzles:
        ny = 24
        for nx in nozzle_x:
            solids += [R(nx - 13, ny + 6, 26, cy - hr - ny), flange_h(nx, ny, 20)]
            cavities += [R(nx - 7, ny, 14, cy - hr - ny + wall + 6)]
    casing_parts = solid(lower, BODY) + section(solids, cavities)
    if top_nozzles:
        casing_parts += arrow(nozzle_x[0], ny - 2, 0, 1) + arrow(
            nozzle_x[1], ny - 6, 0, -1
        )
    else:
        casing_parts += nozzle_face(nozzle_x[0], cy + hr * 0.55, 12) + nozzle_face(
            nozzle_x[1], cy + hr * 0.55, 12
        )
    # stages
    if multistage:
        n = 6 if code != "BB4" else 5
        pitch = (x1 - x0 - 60) / (n - 1)
        xs = [x0 + 30 + i * pitch for i in range(n)]
        if code == "BB3":  # opposed impellers: two groups facing outward
            imps = "".join(
                impeller(
                    x - 6,
                    cy,
                    (-1, 0) if i < n // 2 else (1, 0),
                    R_=hr - wall - 6,
                    b=5,
                    L=13,
                    re=9,
                    rh=5,
                    halves=(1,),
                )
                for i, x in enumerate(xs)
            )
        else:
            imps = "".join(
                impeller(
                    x + 6,
                    cy,
                    (-1, 0),
                    R_=hr - wall - 6,
                    b=5,
                    L=13,
                    re=9,
                    rh=5,
                    halves=(1,),
                )
                for x in xs
            )
        stages = group("multistage-rotor", imps)
    else:
        stages = group(
            "one-or-two-stages",
            impeller(
                (x0 + x1) / 2,
                cy,
                (1, 0),
                R_=hr - wall - 10,
                b=5,
                L=18,
                re=13,
                rh=5,
                double=True,
                halves=(1,),
            ),
        )
    # casing kind and joint
    if code == "BB4":
        rings = ""
        pitch = (x1 - x0 - 40) / 5
        for i in range(1, 5):
            jx = x0 + 20 + i * pitch
            rings += line((jx, cy - hr), (jx, cy + hr), stroke=ROTOR, width=1.6)
        bolts = solid(R(x0 + 10, cy - hr - 7, x1 - x0 - 20, 4), "@steel") + solid(
            R(x0 + 10, cy + hr + 3, x1 - x0 - 20, 4), "@steel"
        )
        joint = group("radial-casing-joint", rings)
        casing = group(
            "single-casing",
            group(
                "ring-section-casing", group("tie-bolts", bolts) + casing_parts + joint
            ),
        )
    elif code == "BB5":
        cart = section(
            [
                [
                    (x0 + 30, cy - 4),
                    (x0 + 30, cy - hr + wall + 4),
                    (x1 - 34, cy - hr + wall + 4),
                    (x1 - 34, cy - 4),
                ]
            ],
            [
                [
                    (x0 + 36, cy - 4),
                    (x0 + 36, cy - hr + wall + 12),
                    (x1 - 40, cy - hr + wall + 12),
                    (x1 - 40, cy - 4),
                ]
            ],
            sign=-1,
            step=4,
        )
        cover = solid(R(x1 - 20, cy - hr - 4, 10, 2 * hr + 8), WALL)
        studs = "".join(
            line((x1 - 26, y), (x1 - 6, y), width=1.8)
            for y in (cy - hr + 2, cy - hr + 16, cy + hr - 16, cy + hr - 2)
        )
        joint = group(
            "radial-casing-joint",
            cover
            + studs
            + line(
                (x1 - 20, cy - hr - 4), (x1 - 20, cy + hr + 4), stroke=ROTOR, width=1.6
            ),
        )
        casing = group(
            "outer-pressure-casing", group("outer-barrel", casing_parts) + joint
        ) + group("inner-pumping-element", cart)
    else:
        casing = group("pump-casing", casing_parts)
        if code in ("BB1", "BB3"):
            flange = solid(R(x0 + 14, cy, x1 - x0 - 28, 6), WALL)
            nuts = "".join(
                rect(x, cy + 6, 5, 4, "@steel")
                for x in range(int(x0 + 22), int(x1 - 20), 18)
            )
            joint = group(
                "axial-casing-joint",
                flange
                + f'<g stroke="{INK}" stroke-width="0.8">{nuts}</g>'
                + line((x0, cy), (x1, cy), stroke=ROTOR, width=1.8),
            )
        else:
            cover = solid(R(x1 - 22, cy - hr + 8, 8, 2 * hr - 16), WALL)
            studs = "".join(
                line((x1 - 26, y), (x1 - 10, y), width=1.8)
                for y in (cy - hr + 14, cy - 26, cy + 26, cy + hr - 14)
            )
            joint = group(
                "radial-casing-joint",
                cover
                + studs
                + line(
                    (x1 - 22, cy - hr + 8),
                    (x1 - 22, cy + hr - 8),
                    stroke=ROTOR,
                    width=1.6,
                ),
            )
        casing += joint
    # supports
    if code == "BB1" and variant != "BB1-B":
        feet = "".join(
            solid(
                [
                    (fx, cy + hr - 6),
                    (fx + 18, cy + hr - 6),
                    (fx + 24, base),
                    (fx - 6, base),
                ]
            )
            for fx in (x0 + 34, x1 - 52)
        )
        support = group("foot-support", feet)
    else:
        name = "near-centerline-support" if code == "BB1" else "illustrative-support"
        pads = solid(R(x0 - 2, cy + 6, 20, 7)) + solid(R(x1 - 18, cy + 6, 20, 7))
        legs = solid(R(x0 + 2, cy + 13, 11, base - cy - 13)) + solid(
            R(x1 - 13, cy + 13, 11, base - cy - 13)
        )
        support = group(name, legs + pads)
    seals = seal_h(x0 + 4, cy) + seal_h(x1 - 11, cy)
    rotor = group(
        "between-bearings-rotor",
        bb_bearing(120, cy, base)
        + bb_bearing(338, cy, base)
        + shaft_h(94, 374, cy)
        + seals
        + stages,
    )
    out += [support, casing, rotor]
    return "".join(out)


# ------------------------------------------------- vertically suspended (VS)
def suspended(code):
    cx = 220
    out = [centerline(cx, 2, cx, 238)]
    double = code in ("VS6", "VS7")
    deck = 98
    if double:
        out.append(ground(40, 160, deck) + ground(280, 400, deck))
    else:
        pit = (
            solid(R(108, deck + 2, 8, 136), WALL)
            + solid(R(324, deck + 2, 8, 136), WALL)
            + solid(R(108, 232, 224, 6), WALL)
        )
        out.append(ground(30, 108, deck) + ground(332, 410, deck))
        sump = pit + liquid(118, 322, 128)
        out.append(
            group(
                "wet-pit-suspension" if code in ("VS1", "VS2", "VS3") else "sump", sump
            )
        )
    out.append(motor_v(cx, 2, 50, 28))
    # hydraulic end
    if code in ("VS1", "VS6"):
        stages = 3 if code == "VS1" else 2
        bottom = 214 if code == "VS1" else 206
        hyd = diffuser_bowls(cx, bottom, stages)
        hyd_name = "diffuser-hydraulics"
        top_of_hyd = bottom - stages * 18 - 4
    elif code == "VS3":
        hyd = axial_bowl(cx, 214)
        hyd_name = "axial-flow-hydraulics"
        top_of_hyd = 168
    else:
        bottom = 212 if not double else 206
        hyd = volute_end(
            cx,
            bottom,
            side_discharge=code in ("VS4", "VS5"),
            w=44 if not double else 34,
        )
        hyd_name = "volute-hydraulics"
        top_of_hyd = bottom - 40
    if not double:
        out.append(group("sole-plate", solid(R(110, deck - 6, 220, 8), WALL)))
    if code in ("VS1", "VS2", "VS3"):
        head = section(
            [
                R(cx - 30, 50, 60, deck - 48),
                R(cx + 24, 58, 70, 28),
                flange_v(cx + 92, 72, 20),
            ],
            [R(cx - 18, 62, 36, deck - 60), R(cx + 10, 64, 89, 16)],
        )
        column = section(
            [R(cx - 17, deck - 4, 34, top_of_hyd - deck + 6), R(cx - 22, 142, 44, 6)],
            [R(cx - 11, deck - 8, 22, top_of_hyd - deck + 12)],
        )
        out.append(group("column-discharge", head + column + arrow(cx + 104, 72, 1, 0)))
        out.append(group("single-casing", group(hyd_name, hyd)))
        out.append(
            group(
                "vertical-shaft",
                shaft_v(cx, 50, top_of_hyd + 30, 3.5) + bearings_v(cx, 54, 3.5, 7),
            )
        )
        out.append(group("discharge-head-seal", seal_v(cx, 88, 3.5)))
    elif code in ("VS4", "VS5"):
        if code == "VS4":
            bh = section(
                [R(cx - 18, 52, 36, deck - 58)], [R(cx - 11, 58, 22, deck - 70)]
            )
            bh += bearings_v(cx, 62, 3.5, 7)
            column = section(
                [R(cx - 15, deck + 2, 30, top_of_hyd - deck)],
                [R(cx - 9, deck + 2, 18, top_of_hyd - deck)],
            )
            bushes = "".join(
                poly(R(cx - 9, y, 18, 7), fill="@steel", stroke=INK, width=0.8)
                for y in (124, 150)
            )
            shaft = group(
                "line-shaft",
                group("vertical-shaft", shaft_v(cx, 50, top_of_hyd + 22, 3.5))
                + group("shaft-guide-bushings", bushes),
            )
            out.append(group("thrust-bearing-housing", bh))
            out.append(group("support-column", column))
        else:
            bh = section(
                [R(cx - 22, 50, 44, deck - 54)], [R(cx - 14, 56, 28, deck - 64)]
            )
            bh += bearings_v(cx, 58, 5, 8) + bearings_v(cx, 78, 5, 8)
            column = section(
                [
                    R(cx - 24, deck + 2, 6, top_of_hyd - deck),
                    R(cx + 18, deck + 2, 6, top_of_hyd - deck),
                ]
            )
            shaft = group(
                "cantilever-shaft",
                group("vertical-shaft", shaft_v(cx, 50, top_of_hyd + 22, 5)),
            )
            out.append(group("dry-bearing-housing", bh))
            out.append(group("open-support", column))
        pipe = section(
            [
                R(cx + 40, 74, 16, top_of_hyd + 20 - 74),
                R(cx + 40, 66, 66, 16),
                flange_v(cx + 104, 74, 18),
            ],
            [R(cx + 45, 71, 6, top_of_hyd + 20 - 71), R(cx + 45, 71, 66, 6)],
        )
        out.append(group("separate-discharge-line", pipe + arrow(cx + 118, 74, 1, 0)))
        out.append(group("single-casing", group(hyd_name, hyd)))
        out.append(shaft)
    else:
        # double casing: suction can below grade, head with both nozzles
        can = section(
            [R(cx - 46, deck - 4, 92, 138), R(cx - 56, deck - 6, 112, 8)],
            [R(cx - 38, deck + 4, 76, 126)],
        )
        head = section(
            [
                R(cx - 30, 52, 60, deck - 56),
                R(cx - 92, 58, 66, 26),
                flange_v(cx - 98, 71, 20),
                R(cx + 26, 58, 66, 26),
                flange_v(cx + 91, 71, 20),
            ],
            [
                R(cx - 18, 62, 36, deck - 64),
                R(cx - 99, 64, 80, 14),
                R(cx + 18, 64, 81, 14),
            ],
        )
        flow = arrow(cx - 112, 71, 1, 0) + arrow(cx + 104, 71, 1, 0)
        out.append(
            group(
                "outer-pressure-casing",
                can + head + flow + liquid(cx - 36, cx + 36, deck + 22),
            )
        )
        column = section(
            [R(cx - 15, deck - 4, 30, top_of_hyd - deck + 6)],
            [R(cx - 9, deck - 8, 18, top_of_hyd - deck + 12)],
        )
        name = hyd_name if code == "VS6" else "volute-or-combined-hydraulics"
        inner = column + (
            group(name, group(hyd_name, hyd)) if code == "VS7" else group(name, hyd)
        )
        out.append(group("inner-pumping-element", inner))
        out.append(
            group(
                "vertical-shaft",
                shaft_v(cx, 50, top_of_hyd + 30, 3.5) + bearings_v(cx, 54, 3.5, 7),
            )
        )
    return "".join(out)


def bell(cx, y, w=30, h=12):
    pts = [(cx - w + 10, y - 6), (cx - w + 10, y)] + bez(
        (cx - w + 10, y), (cx - w + 8, y + h), (cx - w, y + h), 4
    )
    pts += (
        [(cx - w + 6, y + h)]
        + bez((cx - w + 6, y + h), (cx - w + 16, y + h - 2), (cx - w + 16, y), 4)
        + [(cx - w + 16, y - 6)]
    )
    return pts


def diffuser_bowls(cx, bottom, stages):
    out = ""
    h = 18
    solids, cavs = [], []
    for i in range(stages):
        y = bottom - (i + 1) * h
        solids.append(R(cx - 30, y, 60, h))
        cavs.append(R(cx - 24, y + 3, 48, h - 3))
    solids += [bell(cx, bottom), mirror_x(bell(cx, bottom), cx)]
    out += section(solids, cavs)
    for i in range(stages):
        y = bottom - (i + 1) * h
        out += impeller(cx, y + 5, (0, 1), R_=18, b=4, L=10, re=7, rh=4)
        for s in (1, -1):
            out += line(
                (cx + s * 24, y + 14),
                (cx + s * 20, y + 8),
                (cx + s * 22, y + 3),
                stroke=ROTOR,
                width=1.0,
            )
    return out + shaft_v(cx, bottom - stages * h, bottom - 2, 3.5)


def axial_bowl(cx, bottom):
    solids = [
        R(cx - 26, bottom - 46, 52, 46),
        bell(cx, bottom),
        mirror_x(bell(cx, bottom), cx),
    ]
    cavs = [R(cx - 20, bottom - 46, 40, 46)]
    out = section(solids, cavs)
    y = bottom - 14
    blade = (
        [(cx, y - 2)]
        + bez((cx, y - 2), (cx + 10, y - 12), (cx + 18, y - 4), 5)
        + bez((cx + 18, y - 4), (cx + 10, y + 4), (cx, y + 2), 5)
    )
    out += poly(blade, fill=ROTOR_FILL, stroke=ROTOR, width=1.2) + poly(
        mirror_x(blade, cx), fill=ROTOR_FILL, stroke=ROTOR, width=1.2
    )
    out += poly(R(cx - 5, y - 8, 10, 14), fill=ROTOR_FILL, stroke=ROTOR, width=1.2)
    for s in (1, -1):
        out += line(
            (cx + s * 20, bottom - 34),
            (cx + s * 12, bottom - 28),
            stroke=ROTOR,
            width=1.0,
        )
    return out + shaft_v(cx, bottom - 46, y - 8, 3.5)


def volute_end(cx, bottom, side_discharge=False, w=44):
    top = bottom - 40
    solids = [
        [(cx - w, bottom - 8), (cx - w, top + 14)]
        + bez((cx - w, top + 14), (cx - w, top), (cx - w + 14, top), 4)
        + [(cx + w - 14, top)]
        + bez((cx + w - 14, top), (cx + w, top), (cx + w, top + 14), 4)
        + [(cx + w, bottom - 8), (cx - w, bottom - 8)],
        R(cx - 16, bottom - 10, 32, 10),
    ]
    cavs = [
        [(cx - w + 8, bottom - 14), (cx - w + 8, top + 14)]
        + bez((cx - w + 8, top + 14), (cx - w + 8, top + 7), (cx - w + 16, top + 7), 3)
        + [(cx + w - 16, top + 7)]
        + bez((cx + w - 16, top + 7), (cx + w - 8, top + 7), (cx + w - 8, top + 14), 3)
        + [(cx + w - 8, bottom - 14), (cx - w + 8, bottom - 14)],
        R(cx - 10, bottom - 16, 20, 16),
    ]
    if side_discharge:
        solids.append(R(cx + w - 4, top + 4, 16, 14))
        cavs.append(R(cx + w - 14, top + 9, 21, 6))
    out = section(solids, cavs)
    out += impeller(cx, bottom - 26, (0, 1), R_=w - 16, b=6, L=12, re=9, rh=4)
    return out


# ---------------------------------------------------------------- anchors
#: Measurement-marker positions (point on the part, label position), per code.
#: Presentation only: membership and order come from ``locations_for``.
_ANCHOR = {
    "OH1": {"de": (174, 91, 150, 58), "nde": (234, 91, 236, 58)},
    "OH6": {"gb": (150, 64, 112, 40)},
    "BB": {"de": (135, 90, 128, 52), "nde": (353, 90, 378, 52)},
    "OH3": {"drv": (188, 60, 128, 60), "pbh": (238, 122, 306, 122)},
    "OH4": {"drv": (188, 72, 128, 72), "pbh": (258, 114, 306, 114)},
    "OH5": {"drv": (186, 98, 128, 98), "pbh": (250, 132, 306, 132)},
    "VS": {"tbh": (248, 50, 306, 30)},
}


def anchors(code, variant=""):
    """``{key: (x, y, label_x, label_y)}``: marker point and label centre."""
    code = code.strip().upper()
    if code in ("OH1", "OH2"):
        return _ANCHOR["OH1"]
    if code in _ANCHOR:
        return _ANCHOR[code]
    return _ANCHOR[code[:2]]


def render_construction(code, lang="en", variant=""):
    """Token template, original symbolic shapes; no standard image inputs."""
    code = code.strip().upper()
    if code not in PUMP_TYPES:
        raise ValueError("Unknown pump construction")
    if variant and (code != "BB1" or variant not in ("BB1-A", "BB1-B")):
        raise ValueError("Unsupported construction variant")
    if code in ("OH1", "OH2", "OH6"):
        geometry = horizontal_oh(code)
    elif code.startswith("OH"):
        geometry = inline_oh(code)
    elif code.startswith("BB"):
        geometry = between_bearings(code, variant)
    else:
        geometry = suspended(code)
    title = escape(
        (variant or code)
        + (" — esquema original" if lang == "pt" else " — original schematic")
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img"><title>'
        + title
        + f'</title><rect width="{W}" height="{H}" fill="@surface"/>'
        + f'<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round">'
        + geometry
        + "</g><!-- MEASUREMENTS --></svg>"
    )
