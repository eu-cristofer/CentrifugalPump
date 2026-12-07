"""Independently devised 3D illustrations, not copied standard figures.

One shaded, exterior view per API 610 construction, made to tell the 18 types
apart at a glance: the silhouette (driver, coupling, bearing housings, casing,
supports, nozzles, pit or can) follows the real arrangement of each type.
Models are original, built from general engineering knowledge of the
arrangements; no standard figure was traced or used as geometry.

Every defining feature is a ``data-feature`` group so tests can check that the
drawing shows what the classification requires (``classification.json``).

Layout: a small 3D kit (convex primitives, orthographic camera, back-face
culling, three-tone shading, painter's order), the part library, one model per
construction, the measurement anchors (projected from 3D points) and
``render_construction``.  Colours are the ``pump-fig-*`` design tokens.
"""

import math
from html import escape

from pump.vibration import PUMP_TYPES

W, H = 440, 240
MARGIN = 12

# ================================================================ palette
#: (lit, mid, shadow) per material; plain names so the token test sees them.
PALETTE = {
    "casing": (
        "@pump-fig-casing-light",
        "@pump-fig-casing-mid",
        "@pump-fig-casing-dark",
    ),
    "motor": ("@pump-fig-motor-light", "@pump-fig-motor-mid", "@pump-fig-motor-dark"),
    "base": ("@pump-fig-base-light", "@pump-fig-base-mid", "@pump-fig-base-dark"),
    "guard": ("@pump-fig-guard-light", "@pump-fig-guard-mid", "@pump-fig-guard-dark"),
    "steel": ("@pump-fig-steel-light", "@pump-fig-steel-mid", "@pump-fig-steel-dark"),
    "ground": (
        "@pump-fig-ground-light",
        "@pump-fig-ground-mid",
        "@pump-fig-ground-dark",
    ),
    "inside": (
        "@pump-fig-inside-light",
        "@pump-fig-inside-mid",
        "@pump-fig-inside-dark",
    ),
    "liquid": (
        "@pump-fig-liquid-light",
        "@pump-fig-liquid-mid",
        "@pump-fig-liquid-dark",
    ),
}
LINE = "@pump-fig-line"

# ================================================================ 3D kit
_TH, _PH = math.radians(30), math.radians(22)  # yaw, pitch
_L = math.sqrt(0.45**2 + 0.75**2 + 0.48**2)
_LIGHT = (-0.45 / _L, 0.75 / _L, 0.48 / _L)  # towards the light, camera space


def _cam(v):
    """World (x right, y up, z towards the viewer) to camera (x, y, depth)."""
    x, y, z = v
    x1 = x * math.cos(_TH) - z * math.sin(_TH)
    z1 = x * math.sin(_TH) + z * math.cos(_TH)
    return (
        x1,
        y * math.cos(_PH) - z1 * math.sin(_PH),
        z1 * math.cos(_PH) + y * math.sin(_PH),
    )


def _dot(a, b):
    return sum(i * j for i, j in zip(a, b))


def _unit(a):
    n = math.sqrt(_dot(a, a)) or 1.0
    return tuple(i / n for i in a)


class Prim:
    """A convex solid: faces as (vertices, outward normal), one material."""

    def __init__(
        self, faces, mat, tags=(), layer=None, outline=True, bias=0.0, inside=False
    ):
        self.faces, self.mat, self.tags = faces, mat, tuple(tags)
        self.layer, self.outline, self.bias, self.inside = layer, outline, bias, inside

    def verts(self):
        return [v for f, _ in self.faces for v in f]


def box(x0, x1, y0, y1, z0, z1, mat, **kw):
    F = [
        ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),
        ([(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)], (0, -1, 0)),
        ([(x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)], (0, 0, 1)),
        ([(x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z0)], (0, 0, -1)),
        ([(x1, y0, z1), (x1, y1, z1), (x1, y1, z0), (x1, y0, z0)], (1, 0, 0)),
        ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)),
    ]
    return Prim(F, mat, **kw)


_FRAMES = {
    "x": ((0, 1, 0), (0, 0, 1), (1, 0, 0)),
    "y": ((0, 0, 1), (1, 0, 0), (0, 1, 0)),
    "z": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
}


def frustum(axis, c, r0, r1, a0, a1, mat, n=28, arc=None, **kw):
    """Cone or cylinder along ``axis`` through ``c``, from a0 to a1.

    ``arc=(t0, t1)`` in degrees keeps only that part of the round surface and
    closes it with a flat chord face (t = 0 is the frame's first direction).
    """
    u, w, a = _FRAMES[axis]

    def P(r, t, s):
        return tuple(
            c[i] + r * (math.cos(t) * u[i] + math.sin(t) * w[i]) + s * a[i]
            for i in range(3)
        )

    if arc:
        t0, t1 = (math.radians(v) for v in arc)
        ts = [t0 + (t1 - t0) * k / n for k in range(n + 1)]
        pairs = list(zip(ts, ts[1:]))
    else:
        ts = [2 * math.pi * k / n for k in range(n)]
        pairs = [(ts[k], ts[(k + 1) % n]) for k in range(n)]
    slope = (r0 - r1) / ((a1 - a0) or 1)
    F = []
    for t0, t1 in pairs:
        tm = (t0 + t1) / 2
        nr = tuple(
            math.cos(tm) * u[i] + math.sin(tm) * w[i] + slope * a[i] for i in range(3)
        )
        F.append(
            ([P(r0, t0, a0), P(r0, t1, a0), P(r1, t1, a1), P(r1, t0, a1)], _unit(nr))
        )
    if arc:
        tm = (ts[0] + ts[-1]) / 2
        nc = tuple(-(math.cos(tm) * u[i] + math.sin(tm) * w[i]) for i in range(3))
        F.append(
            (
                [
                    P(r0, ts[-1], a0),
                    P(r0, ts[0], a0),
                    P(r1, ts[0], a1),
                    P(r1, ts[-1], a1),
                ],
                nc,
            )
        )
    if r1 > 0:
        F.append(([P(r1, t, a1) for t in ts], a))
    if r0 > 0:
        F.append(([P(r0, t, a0) for t in reversed(ts)], tuple(-i for i in a)))
    return Prim(F, mat, **kw)


def cyl(axis, c, r, a0, a1, mat, **kw):
    return frustum(axis, c, r, r, a0, a1, mat, **kw)


def prism(axis, c, profile, a0, a1, mat, **kw):
    """Extrude a 2D profile (first, second frame direction) along ``axis``."""
    u, w, a = _FRAMES[axis]

    def P(p, s):
        return tuple(c[i] + p[0] * u[i] + p[1] * w[i] + s * a[i] for i in range(3))

    m = len(profile)
    cu = sum(p[0] for p in profile) / m
    cw = sum(p[1] for p in profile) / m
    F = []
    for k in range(m):
        p, q = profile[k], profile[(k + 1) % m]
        nu, nw = q[1] - p[1], p[0] - q[0]
        if nu * ((p[0] + q[0]) / 2 - cu) + nw * ((p[1] + q[1]) / 2 - cw) < 0:
            nu, nw = -nu, -nw
        F.append(
            (
                [P(p, a0), P(q, a0), P(q, a1), P(p, a1)],
                _unit(tuple(nu * u[i] + nw * w[i] for i in range(3))),
            )
        )
    F.append(([P(p, a1) for p in profile], a))
    F.append(([P(p, a0) for p in reversed(profile)], tuple(-i for i in a)))
    return Prim(F, mat, **kw)


def _hull(pts):
    pts = sorted(set((round(x, 1), round(y, 1)) for x, y in pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def _d(pts):
    return "M" + "L".join(f"{_n(x)} {_n(y)}" for x, y in pts) + "Z"


def _fit(prims):
    """Projection that fits every part inside the canvas, centred."""
    cs = [_cam(v) for p in prims for v in p.verts()]
    x0, x1 = min(c[0] for c in cs), max(c[0] for c in cs)
    y0, y1 = min(-c[1] for c in cs), max(-c[1] for c in cs)
    s = min((W - 2 * MARGIN) / (x1 - x0), (H - 2 * MARGIN) / (y1 - y0))
    ox = (W - s * (x1 - x0)) / 2 - s * x0
    oy = (H - s * (y1 - y0)) / 2 - s * y0

    def proj(v):
        c = _cam(v)
        return (ox + s * c[0], oy - s * c[1])

    return proj


def draw(prims, proj):
    """Painter's order: whole parts back to front, faces back to front."""

    def depth(p):
        if p.layer is not None:
            return p.layer
        cs = [_cam(v)[2] for v in p.verts()]
        return sum(cs) / len(cs) + p.bias

    out = []
    for p in sorted(prims, key=depth):
        lit, mid, dark = PALETTE[p.mat]
        faces = []
        for f, nrm in p.faces:
            nc = _cam(nrm)
            if p.inside:  # cut-away shell: only the far inner wall shows
                if nc[2] >= -1e-6 or len(f) != 4:
                    continue
                nc = tuple(-i for i in nc)
            elif nc[2] <= 1e-6:
                continue
            lum = _dot(nc, _LIGHT)
            col = lit if lum > 0.55 else mid if lum > 0.12 else dark
            faces.append((sum(_cam(v)[2] for v in f) / len(f), f, col))
        body = "".join(
            f'<path d="{_d([proj(v) for v in f])}" fill="{col}" stroke="{col}" stroke-width="0.6"/>'
            for _, f, col in sorted(faces, key=lambda t: t[0])
        )
        if p.outline:
            body += f'<path d="{_d(_hull([proj(v) for v in p.verts()]))}" fill="none" stroke="{LINE}" stroke-width="1"/>'
        for t in reversed(p.tags):
            body = f'<g data-feature="{t}">{body}</g>'
        out.append(body)
    return "".join(out)


# ============================================================ part library
def baseplate(x0, x1, z=70, h=16):
    return [box(x0, x1, -h, 0, -z, z, "base", layer=-1e9, tags=("baseplate",))]


def motor_x(x0, x1, y, r):
    """Horizontal foot-mounted motor, fan cowl towards -x."""
    L = x1 - x0
    t = ("driver",)
    P = [
        cyl("x", (0, y, 0), r * 0.9, x0 - 16, x0, "motor", tags=t),
        cyl("x", (0, y, 0), r, x0, x1, "motor", tags=t),
        frustum("x", (0, y, 0), r * 0.92, r * 0.5, x1, x1 + 12, "motor", tags=t),
        box(
            x0 + 0.3 * L, x0 + 0.55 * L, y + r - 6, y + r + 20, -18, 18, "motor", tags=t
        ),
    ]
    for c in (x0 + 0.18 * L, x1 - 0.18 * L):
        P.append(box(c - 14, c + 14, 0, y - r + 10, -r * 0.9, r * 0.9, "motor", tags=t))
    return P


def motor_y(y0, y1, r):
    """Vertical flange-mounted motor with its terminal box."""
    t = ("driver",)
    return [
        cyl("y", (0, 0, 0), r * 1.12, y0, y0 + 8, "motor", tags=t),
        cyl("y", (0, 0, 0), r, y0 + 8, y1, "motor", tags=t),
        cyl("y", (0, 0, 0), r * 0.88, y1, y1 + 14, "motor", tags=t),
        box(
            r - 4,
            r + 18,
            y0 + 0.45 * (y1 - y0),
            y0 + 0.75 * (y1 - y0),
            -14,
            14,
            "motor",
            tags=t,
        ),
    ]


def guard_x(x0, x1, y, r):
    return [cyl("x", (0, y, 0), r, x0, x1, "guard", tags=("flexible-coupling",))]


def volute(n=40, r0=48, r1=70, start=95):
    """Growing spiral outline closed by the discharge throat."""
    pts = []
    for k in range(n + 1):
        t = math.radians(start + 335 * k / n)
        r = r0 + (r1 - r0) * k / n
        pts.append((r * math.cos(t), r * math.sin(t)))
    return pts


def nozzle(axis, c, r, a0, a1, tags=()):
    """Pipe stub ending in a flange at a1."""
    lo, hi = sorted((a0, a1))
    f0, f1 = (a1 - 8, a1) if a1 > a0 else (a1, a1 + 8)
    return [
        cyl(axis, c, r, lo, hi, "casing", tags=tags),
        cyl(axis, c, r * 1.5, f0, f1, "casing", tags=tags),
    ]


def lantern(y0, y1, r0, r1, tag):
    """Closed driver stand or bearing bracket with an access window."""
    rr = (r0 + r1) / 2
    h0, h1 = y0 + 0.22 * (y1 - y0), y0 + 0.8 * (y1 - y0)
    return [
        frustum("y", (0, 0, 0), r0, r1, y0, y1, "casing", tags=(tag,)),
        cyl("y", (0, 0, 0), r1 * 1.12, y1 - 8, y1, "casing", tags=(tag,)),
        cyl("y", (0, 0, 0), r0 * 1.15, y0, y0 + 8, "casing", tags=(tag,)),
        frustum(
            "y",
            (0, 0, 0),
            rr + 0.6,
            rr + 0.6,
            h0,
            h1,
            "inside",
            arc=(-12, 72),
            tags=(tag,),
            bias=500,
            outline=False,
        ),
    ]


def seen_inside(prim, order=1000):
    """A part inside a lantern, drawn over its window."""
    prim.bias = order
    return prim


# ======================================================= horizontal OH1/OH2
def _oh_end(y, x0, mounting):
    """Bearing housing, end-suction volute casing, top discharge; supports."""
    P = [
        cyl(
            "x", (0, y, 0), 28, x0, x0 + 96, "casing", tags=("single-bearing-housing",)
        ),
        box(
            x0 + 12,
            x0 + 84,
            y - 44,
            y - 8,
            -24,
            24,
            "casing",
            tags=("single-bearing-housing",),
        ),
        frustum("x", (0, y, 0), 28, 46, x0 + 96, x0 + 120, "casing"),
    ]
    xc = x0 + 120
    prof = [(q, p) for p, q in volute()]
    P.append(
        prism(
            "x",
            (0, y, 0),
            prof,
            xc,
            xc + 48,
            "casing",
            tags=("pump-casing", "single-stage", "overhung-impeller"),
        )
    )
    P += nozzle("y", (xc + 24, 0, 0), 22, y + 52, y + 104)
    P += nozzle("x", (0, y, 0), 26, xc + 48, xc + 96)
    if mounting == "foot":
        P += [
            box(
                x0 + 30,
                x0 + 66,
                0,
                y - 44,
                -26,
                26,
                "base",
                tags=("bearing-frame-foot",),
            ),
            box(xc + 2, xc + 46, 0, y - 60, -56, 56, "casing", tags=("foot-support",)),
        ]
    else:
        for z in (-1, 1):
            P += [
                box(
                    xc + 14,
                    xc + 34,
                    0,
                    y - 6,
                    z * 74 - 7,
                    z * 74 + 7,
                    "base",
                    tags=("centerline-support",),
                ),
                box(
                    xc + 6,
                    xc + 42,
                    y - 6,
                    y + 4,
                    min(0, z * 83),
                    max(0, z * 83),
                    "casing",
                    tags=("centerline-support",),
                ),
            ]
    return P


def oh1():
    y = 66
    return (
        baseplate(-30, 450, 62)
        + motor_x(0, 120, y, 38)
        + guard_x(132, 172, y, 30)
        + _oh_end(y, 178, "foot")
    )


def oh2():
    y = 74
    return (
        baseplate(-30, 480, 66)
        + motor_x(0, 140, y, 44)
        + guard_x(152, 200, y, 34)
        + _oh_end(y, 206, "centreline")
    )


# ============================================================ vertical OH3-OH6
def _inline_casing(y=46, r0=40, r1=58):
    """In-line volute casing: suction and discharge on one horizontal line."""
    prof = [(q, -p) for p, q in volute(r0=r0, r1=r1)]
    conn = ("vertical-inline-connections",)
    return (
        [
            prism(
                "y",
                (0, 0, 0),
                prof,
                y - 24,
                y + 26,
                "casing",
                tags=("pump-casing", "single-stage", "overhung-impeller"),
            )
        ]
        + nozzle("x", (0, y, 0), 24, -40, -120, tags=conn)
        + nozzle("x", (0, y, 0), 24, 40, 120, tags=conn)
        + [
            box(-30, 30, 0, y - 22, -30, 30, "base", tags=("foot",)),
            box(-150, 150, -10, 0, -60, 60, "base", layer=-1e9),
        ]
    )


def oh3():
    """Bearing bracket (lantern) carries the motor; pump has its own bearings."""
    P = _inline_casing()
    P += [
        cyl(
            "y",
            (0, 0, 0),
            30,
            72,
            84,
            "casing",
            tags=("integral-pump-bearing-housing",),
        )
    ]
    P += lantern(84, 214, 48, 40, "separate-bearing-bracket")
    P += [
        seen_inside(
            cyl(
                "y",
                (0, 0, 0),
                22,
                110,
                150,
                "casing",
                tags=("integral-pump-bearing-housing",),
            )
        ),
        seen_inside(
            cyl("y", (0, 0, 0), 18, 160, 196, "guard", tags=("flexible-coupling",))
        ),
    ]
    return P + motor_y(214, 330, 60)


def oh4():
    """Motor stand on the casing; rigid coupling, no pump bearings."""
    P = _inline_casing() + lantern(72, 190, 46, 44, "motor-bracket")
    P += [
        seen_inside(cyl("y", (0, 0, 0), 8, 96, 170, "steel")),
        seen_inside(
            cyl("y", (0, 0, 0), 20, 124, 132, "steel", tags=("rigid-shaft-coupling",)),
            1001,
        ),
        seen_inside(
            cyl("y", (0, 0, 0), 20, 133, 141, "steel", tags=("rigid-shaft-coupling",)),
            1001,
        ),
    ]
    return P + motor_y(190, 300, 58)


def oh5():
    """Close-coupled: impeller on the motor shaft, motor on a short adapter."""
    P = _inline_casing()
    P += [
        frustum("y", (0, 0, 0), 38, 50, 72, 96, "casing", tags=("motor-adapter",)),
        cyl(
            "y",
            (0, 0, 0),
            6,
            72,
            96,
            "steel",
            tags=("direct-driver-shaft-impeller",),
            bias=-50,
        ),
    ]
    return P + motor_y(96, 210, 54)


def oh6():
    """Integrally geared: casing, gearbox with lube pump, motor stand, motor."""
    P = _inline_casing(y=40)
    P[0].tags = (
        "pump-casing",
        "single-stage",
        "overhung-impeller",
        "gear-output-shaft-impeller",
    )
    g = ("integral-gearbox",)
    P += [
        cyl("y", (0, 0, 0), 50, 66, 78, "casing", tags=g),
        box(-72, 72, 78, 150, -62, 62, "casing", tags=g),
        box(-78, 78, 150, 160, -68, 68, "casing", tags=g),
        cyl("z", (30, 112, 0), 16, 62, 86, "casing", tags=g),
    ]
    P += lantern(160, 262, 42, 42, "integral-gearbox")
    P += [
        seen_inside(
            cyl(
                "y",
                (0, 0, 0),
                18,
                196,
                230,
                "guard",
                tags=("flexible-driver-gear-coupling",),
            )
        )
    ]
    return P + motor_y(262, 360, 56)


# ====================================================== between bearings
def _bb_drive(x_end, y):
    return (
        baseplate(-30, x_end + 40, 80)
        + motor_x(0, 140, y, 44)
        + guard_x(152, 198, y, 32)
    )


def _bearing_on_pedestal(x, y):
    t = ("between-bearings-rotor",)
    return [
        box(x + 4, x + 34, 0, y - 20, -24, 24, "base", tags=t),
        cyl("x", (0, y, 0), 24, x, x + 38, "casing", tags=t),
    ]


def _bearing_on_bracket(x, y, xc):
    """Bearing housing carried by a bracket cast on the casing."""
    t = ("between-bearings-rotor",)
    lo, hi = sorted((x, xc))
    return [
        box(lo, hi, y - 30, y - 18, -12, 12, "casing", tags=t),
        cyl("x", (0, y, 0), 24, x, x + 38, "casing", tags=t),
    ]


def _side_nozzles(xs, y, z0, radii):
    P = []
    for x, r in zip(xs, radii):
        P += [
            cyl("z", (x, y, 0), r, z0, z0 + 46, "casing"),
            cyl("z", (x, y, 0), r * 1.5, z0 + 46, z0 + 56, "casing"),
        ]
    return P


def _top_nozzles(xs, y0, radii):
    P = []
    for x, r in zip(xs, radii):
        P += nozzle("y", (x, 0, 0), r, y0, y0 + 56)
    return P


BB1_SPAN = (300, 500)


def bb1(variant=""):
    """Axially split, one or two stages: deep lower half, tall upper half."""
    y, (x0, x1) = 112, BB1_SPAN
    P = (
        _bb_drive(600, y)
        + _bearing_on_bracket(214, y, x0)
        + _bearing_on_bracket(548, y, x1)
    )
    P += [
        box(x0, x1, y - 84, y, -60, 60, "casing", tags=("pump-casing",)),
        box(
            x0 - 10,
            x1 + 10,
            y - 4,
            y + 4,
            -72,
            72,
            "casing",
            tags=("axial-casing-joint",),
            bias=0.5,
        ),
        cyl(
            "x",
            (0, y + 4, 0),
            60,
            x0 + 18,
            x1 - 18,
            "casing",
            arc=(-90, 90),
            tags=("one-or-two-stages",),
            bias=1,
        ),
        cyl(
            "x",
            (0, y + 46, 0),
            28,
            (x0 + x1) / 2 - 36,
            (x0 + x1) / 2 + 36,
            "casing",
            tags=("one-or-two-stages",),
            bias=1.5,
        ),
    ]
    P += _side_nozzles((360, 440), y - 50, 60, (28, 24))
    if variant == "BB1-B":
        for x in (x0 + 6, x1 - 40):
            for z in (-1, 1):
                P.append(
                    box(
                        x,
                        x + 34,
                        0,
                        y - 10,
                        z * 84 - 8,
                        z * 84 + 8,
                        "base",
                        tags=("near-centerline-support",),
                    )
                )
    else:
        P += [
            box(x0 + 10, x0 + 56, 0, y - 84, -66, 66, "casing", tags=("foot-support",)),
            box(x1 - 56, x1 - 10, 0, y - 84, -66, 66, "casing", tags=("foot-support",)),
        ]
    return P


def bb2():
    """Radially split, one or two stages: short tall volute, centreline feet."""
    y, x0, x1 = 104, 330, 430
    P = (
        _bb_drive(600, y)
        + _bearing_on_bracket(214, y, x0 - 40)
        + _bearing_on_bracket(538, y, x1 + 40)
    )
    P += [
        frustum("x", (0, y, 0), 30, 50, x0 - 44, x0, "casing", tags=("pump-casing",)),
        frustum("x", (0, y, 0), 50, 30, x1, x1 + 44, "casing", tags=("pump-casing",)),
        prism(
            "x",
            (0, y, 0),
            [(q, p) for p, q in volute(r0=62, r1=86)],
            x0,
            x1,
            "casing",
            tags=("pump-casing", "one-or-two-stages"),
        ),
        cyl(
            "x", (0, y, 0), 68, x1 - 2, x1 + 8, "casing", tags=("radial-casing-joint",)
        ),
    ]
    P += nozzle("y", ((x0 + x1) / 2, 0, 74), 26, y + 30, y + 100)
    P += [cyl("y", ((x0 + x1) / 2, 0, -10), 30, 10, y - 60, "casing")]
    for z in (-1, 1):
        P.append(
            box(
                x0 + 40,
                x1 - 40,
                0,
                y - 6,
                z * 96 - 7,
                z * 96 + 7,
                "base",
                tags=("illustrative-support",),
            )
        )
    return P


def bb3():
    """Axially split multistage: long casing, crossovers on the upper half."""
    y, x0, x1 = 100, 290, 670
    P = (
        _bb_drive(760, y)
        + _bearing_on_bracket(214, y, x0)
        + _bearing_on_bracket(708, y, x1)
    )
    P += [
        box(x0, x1, y - 60, y, -52, 52, "casing", tags=("pump-casing",)),
        box(
            x0 - 8,
            x1 + 8,
            y - 4,
            y + 4,
            -64,
            64,
            "casing",
            tags=("axial-casing-joint",),
            bias=0.5,
        ),
        cyl(
            "x",
            (0, y + 4, 0),
            48,
            x0 + 12,
            x1 - 12,
            "casing",
            arc=(-90, 90),
            tags=("multistage-rotor",),
            bias=1,
        ),
    ]
    for xa, xb in ((x0 + 60, x0 + 200), (x0 + 200, x1 - 40)):
        P.append(
            cyl(
                "x",
                (0, y + 40, 30),
                16,
                xa,
                xb,
                "casing",
                tags=("multistage-rotor",),
                bias=2,
            )
        )
    P += _side_nozzles((x0 + 40, x1 - 60), y - 34, 52, (26, 22))
    P += [
        box(x0 + 10, x0 + 50, 0, y - 60, -56, 56, "casing"),
        box(x1 - 50, x1 - 10, 0, y - 60, -56, 56, "casing"),
    ]
    return P


BB4_STAGES, BB4_STAGE = 5, 48


def bb4():
    """Ring-section multistage: stage rings between heads, tie bolts."""
    y = 96
    P = _bb_drive(760, y) + _bearing_on_pedestal(212, y)
    ring = ("single-casing", "ring-section-casing")
    P += [cyl("x", (0, y, 0), 80, 262, 322, "casing", tags=ring)]
    x = 322
    for _ in range(BB4_STAGES):
        P.append(
            cyl(
                "x",
                (0, y, 0),
                60,
                x,
                x + BB4_STAGE - 2,
                "casing",
                tags=ring + ("multistage-rotor",),
            )
        )
        P.append(
            cyl(
                "x",
                (0, y, 0),
                64,
                x + BB4_STAGE - 4,
                x + BB4_STAGE,
                "casing",
                tags=("radial-casing-joint",),
            )
        )
        x += BB4_STAGE
    P += [cyl("x", (0, y, 0), 80, x, x + 60, "casing", tags=ring)]
    P += _bearing_on_pedestal(x + 66, y)
    for a in (40, 140):
        yy, zz = y + 70 * math.sin(math.radians(a)), 70 * math.cos(math.radians(a))
        P.append(
            cyl("x", (0, yy, zz), 4, 256, x + 66, "steel", tags=("tie-bolts",), bias=2)
        )
    P += _top_nozzles((292, x + 30), y + 66, (28, 22))
    P += [
        box(272, 312, 0, y - 80, -60, 60, "casing"),
        box(x + 10, x + 50, 0, y - 80, -60, 60, "casing"),
    ]
    return P


def bb5():
    """Barrel (double casing): heavy cylinder, bolted end cover, top nozzles."""
    y = 104
    P = _bb_drive(760, y) + _bearing_on_pedestal(212, y) + _bearing_on_pedestal(708, y)
    oc = ("outer-pressure-casing",)
    P += [
        cyl("x", (0, y, 0), 46, 262, 290, "casing", tags=oc),
        cyl(
            "x",
            (0, y, 0),
            86,
            290,
            640,
            "casing",
            tags=oc + ("outer-barrel", "multistage-rotor"),
        ),
        cyl(
            "x", (0, y, 0), 100, 640, 680, "casing", tags=oc + ("radial-casing-joint",)
        ),
        cyl("x", (0, y, 0), 46, 680, 706, "casing", tags=oc),
    ]
    for k in range(12):
        a = math.radians(90 + 30 * k)
        P.append(
            cyl(
                "x",
                (0, y + 92 * math.sin(a), 92 * math.cos(a)),
                6,
                680,
                690,
                "steel",
                tags=("radial-casing-joint",),
                bias=3,
            )
        )
    P += _top_nozzles((410, 530), y + 64, (32, 28))
    for x in (300, 610):
        for z in (-1, 1):
            P.append(
                box(
                    x,
                    x + 30,
                    0,
                    y - 6,
                    z * 100 - 9,
                    z * 100 + 9,
                    "base",
                    tags=("illustrative-support",),
                )
            )
    return P


# =================================================== vertically suspended
def _pit(tag, depth=-240, half=120, liquid=-70):
    """Floor cut away around a pit or sump, with the liquid level."""
    t = (tag,)
    return [
        box(-270, -half, -30, 0, -150, 130, "ground", layer=-1e9, tags=t),
        box(half, 270, -30, 0, -150, 130, "ground", layer=-1e9, tags=t),
        box(-half, half, depth, 0, -170, -130, "ground", layer=-2e9, tags=t),
        box(-half - 30, -half, depth, -30, -130, 130, "ground", layer=-1.5e9, tags=t),
        box(-half, half, depth - 20, depth, -130, 130, "ground", layer=-1.8e9, tags=t),
        box(
            -half,
            half,
            liquid - 2,
            liquid,
            -128,
            128,
            "liquid",
            layer=-1.2e9,
            outline=False,
        ),
    ]


def _sole_plate():
    return [box(-110, 110, 0, 10, -100, 100, "base", tags=("sole-plate",), layer=-1e8)]


def _discharge_head(col_bottom, col_r=22):
    """Surface discharge head with side nozzle; column down to the bowls."""
    t = ("column-discharge",)
    return (
        _sole_plate()
        + [cyl("y", (0, 0, 0), 44, 10, 118, "casing", tags=t)]
        + nozzle("x", (0, 70, 0), 26, 40, 112, tags=t)
        + [cyl("y", (0, 0, 0), col_r, col_bottom, 0, "casing", tags=t)]
    )


def _bowls(y_top, n, r=36, tags=("single-casing", "diffuser-hydraulics")):
    """Stacked diffuser bowls and the suction bell."""
    P = []
    y = y_top
    for _ in range(n):
        P += [
            cyl("y", (0, 0, 0), r + 4, y - 6, y, "casing", tags=tags),
            cyl("y", (0, 0, 0), r, y - 30, y - 6, "casing", tags=tags),
        ]
        y -= 30
    return P + [
        frustum("y", (0, 0, 0), r * 1.55, r * 0.9, y - 28, y, "casing", tags=tags)
    ]


def _volute_v(y, r0=36, r1=52, tags=("single-casing", "volute-hydraulics")):
    """Volute casing on a vertical shaft, bottom suction."""
    prof = [(q, -p) for p, q in volute(r0=r0, r1=r1)]
    return [
        prism("y", (0, 0, 0), prof, y - 20, y + 20, "casing", tags=tags),
        frustum(
            "y", (0, 0, 0), r0 * 0.95, r0 * 0.6, y - 40, y - 20, "casing", tags=tags
        ),
    ]


def _vs_motor(y0):
    return [
        cyl("y", (0, 0, 0), 8, y0, y0 + 14, "steel", tags=("vertical-shaft",))
    ] + motor_y(y0 + 14, y0 + 110, 50)


def vs1():
    return (
        _pit("wet-pit-suspension")
        + _discharge_head(-120)
        + _bowls(-120, 3)
        + _vs_motor(118)
    )


def vs2():
    t = ("single-casing", "volute-hydraulics")
    return (
        _pit("wet-pit-suspension")
        + _discharge_head(-120)
        + [frustum("y", (0, 0, 0), 46, 22, -150, -120, "casing", tags=t)]
        + _volute_v(-170, r0=40, r1=58, tags=t)
        + _vs_motor(118)
    )


def vs3():
    t = ("column-discharge",)
    s = ("single-casing", "axial-flow-hydraulics")
    P = _pit("wet-pit-suspension") + _sole_plate()
    P += [
        cyl("y", (0, 0, 0), 36, -130, 64, "casing", tags=t),
        cyl("x", (0, 64, 0), 34, 0, 120, "casing", tags=t),
        cyl("x", (0, 64, 0), 48, 120, 130, "casing", tags=t),
        cyl("y", (0, 0, 0), 40, 64, 104, "casing", tags=t),
        cyl("y", (0, 0, 0), 46, -176, -130, "casing", tags=s),
        frustum("y", (0, 0, 0), 40, 46, -186, -176, "casing", tags=s),
        frustum("y", (0, 0, 0), 72, 40, -214, -186, "casing", tags=s),
    ]
    return P + _vs_motor(104)


def _separate_discharge(bottom):
    t = ("separate-discharge-line",)
    return [
        cyl("y", (64, 0, 30), 14, bottom, 60, "casing", tags=t),
        cyl("x", (0, 60, 30), 14, 64, 120, "casing", tags=t),
        cyl("x", (0, 60, 30), 22, 120, 128, "casing", tags=t),
        box(40, 64, bottom - 8, bottom + 8, 18, 42, "casing", tags=t),
    ]


def vs4():
    """Line shaft in a support column with guide bushings; motor stand."""
    P = _pit("sump") + _sole_plate()
    P += [cyl("y", (0, 0, 0), 30, 10, 70, "casing", tags=("thrust-bearing-housing",))]
    P += [
        cyl(
            "y", (0, 0, 0), 20, -160, 0, "casing", tags=("line-shaft", "vertical-shaft")
        )
    ]
    for y in (-50, -105):
        P.append(
            cyl(
                "y",
                (0, 0, 0),
                26,
                y - 4,
                y + 4,
                "casing",
                tags=("line-shaft", "shaft-guide-bushings"),
            )
        )
    P += _volute_v(-180) + _separate_discharge(-170)
    P += lantern(70, 160, 32, 40, "thrust-bearing-housing")
    return P + motor_y(160, 260, 50)


def vs5():
    """Cantilever: short shaft from a heavy bearing housing, no bushings."""
    P = _pit("sump", depth=-170) + _sole_plate()
    P += [
        cyl("y", (0, 0, 0), 38, 10, 96, "casing", tags=("dry-bearing-housing",)),
        cyl(
            "y",
            (0, 0, 0),
            26,
            -100,
            0,
            "casing",
            tags=("cantilever-shaft", "vertical-shaft"),
        ),
    ]
    P += _volute_v(-120) + _separate_discharge(-110)
    return P + _vs_motor(96)


def _can_pump(hydraulics):
    """VS6/VS7: suction can below grade, head with both nozzles."""
    P = [
        box(-260, -70, -40, 0, -150, 130, "ground", layer=-1e9),
        box(70, 260, -40, 0, -150, 130, "ground", layer=-1e9),
        box(-70, 70, -260, 0, -170, -60, "ground", layer=-2e9),
        box(-100, -70, -260, -40, -60, 130, "ground", layer=-1.5e9),
    ]
    oc = ("outer-pressure-casing",)
    P += [
        cyl("y", (0, 0, 0), 56, -250, 0, "casing", tags=oc, inside=True, bias=-1e7),
        cyl("y", (0, 0, 0), 66, 0, 10, "casing", tags=oc),
        cyl("y", (0, 0, 0), 46, 10, 100, "casing", tags=oc),
    ]
    P += nozzle("x", (0, 50, 0), 26, -40, -116, tags=oc) + nozzle(
        "x", (0, 70, 0), 22, 40, 112, tags=oc
    )
    P += [cyl("y", (0, 0, 0), 18, -120, 0, "casing", tags=("inner-pumping-element",))]
    return P + hydraulics + _vs_motor(100)


def vs6():
    inner = ("inner-pumping-element", "diffuser-hydraulics")
    return _can_pump(_bowls(-120, 3, r=30, tags=inner))


def vs7():
    inner = ("inner-pumping-element", "volute-or-combined-hydraulics")
    return _can_pump(
        _volute_v(-150, r0=26, r1=38, tags=inner)
        + _volute_v(-195, r0=26, r1=38, tags=inner)
    )


_MODELS = {
    "OH1": oh1,
    "OH2": oh2,
    "OH3": oh3,
    "OH4": oh4,
    "OH5": oh5,
    "OH6": oh6,
    "BB2": bb2,
    "BB3": bb3,
    "BB4": bb4,
    "BB5": bb5,
    "VS1": vs1,
    "VS2": vs2,
    "VS3": vs3,
    "VS4": vs4,
    "VS5": vs5,
    "VS6": vs6,
    "VS7": vs7,
}


def _model(code, variant=""):
    return bb1(variant) if code == "BB1" else _MODELS[code]()


# ================================================================ anchors
#: Measurement points in model space and label offsets on screen (dx, dy).
#: Presentation only: membership and order come from ``locations_for``.
_OH_FRAME = {"OH1": (178, 66), "OH2": (206, 74)}  # bearing housing start, shaft height
_BB_BEARINGS = {  # (DE housing x, NDE housing x, shaft height)
    "BB1": (214, 548, 112),
    "BB2": (214, 538, 104),
    "BB3": (214, 708, 100),
    "BB4": (212, 322 + BB4_STAGES * BB4_STAGE + 66, 96),
    "BB5": (212, 708, 104),
}
_VERTICAL = {  # OH3-OH5: (motor lower bearing height, pump bearing height, radius)
    "OH3": (222, 78, 60),
    "OH4": (198, 100, 58),
    "OH5": (160, 84, 54),
}
#: ``tbh`` (height, radius): the motor mounting flange (VS1-VS3, VS6, VS7) or
#: the pump's own thrust bearing housing (VS4, VS5).
_TBH = {
    "VS1": (136, 56),
    "VS2": (136, 56),
    "VS3": (122, 56),
    "VS4": (40, 30),
    "VS5": (60, 38),
    "VS6": (118, 56),
    "VS7": (118, 56),
}


def _anchor_points(code):
    if code in _OH_FRAME:
        x0, y = _OH_FRAME[code]
        return {
            "de": ((x0 + 18, y + 28, 0), (-30, -34)),
            "nde": ((x0 + 80, y + 28, 0), (20, -40)),
        }
    if code in _BB_BEARINGS:
        xd, xn, y = _BB_BEARINGS[code]
        return {
            "de": ((xd + 19, y + 24, 0), (-14, -42)),
            "nde": ((xn + 19, y + 24, 0), (16, -42)),
        }
    if code in _VERTICAL:
        drv, pbh, r = _VERTICAL[code]
        return {"drv": ((0, drv, r), (-70, -8)), "pbh": ((0, pbh, 46), (70, 8))}
    if code == "OH6":
        return {"gb": ((-72, 120, 30), (-50, -30))}
    y, r = _TBH[code]
    return {"tbh": ((0, y, r), (70, -10))}


def anchors(code, variant=""):
    """``{key: (x, y, label_x, label_y)}``: marker point and label centre."""
    code = code.strip().upper()
    proj = _fit(_model(code, variant))
    out = {}
    for key, (pt, (dx, dy)) in _anchor_points(code).items():
        x, y = proj(pt)
        tx = min(max(x + dx, 28), W - 28)
        ty = min(max(y + dy, 14), H - 14)
        out[key] = (round(x, 1), round(y, 1), round(tx, 1), round(ty, 1))
    return out


# ================================================================= render
def render_construction(code, lang="en", variant=""):
    """Token template of the 3D illustration; no standard image inputs."""
    code = code.strip().upper()
    if code not in PUMP_TYPES:
        raise ValueError("Unknown pump construction")
    if variant and (code != "BB1" or variant not in ("BB1-A", "BB1-B")):
        raise ValueError("Unsupported construction variant")
    prims = _model(code, variant)
    geometry = draw(prims, _fit(prims))
    title = escape(
        (variant or code)
        + (" — ilustração original" if lang == "pt" else " — original illustration")
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img"><title>{title}</title>'
        f'<rect width="{W}" height="{H}" fill="@surface"/>'
        f'<g stroke-linejoin="round">{geometry}</g><!-- MEASUREMENTS --></svg>'
    )
