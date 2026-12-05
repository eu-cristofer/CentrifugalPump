"""Independently devised schematic geometry, not copied standard figures."""

from html import escape

from pump.vibration import PUMP_TYPES


def group(feature, shapes):
    return f'<g data-feature="{feature}">{shapes}</g>'


def rect(x, y, w, h, fill="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'


def path(d, accent=False):
    color = ' stroke="@accent"' if accent else ""
    return f'<path d="{d}" fill="none"{color}/>'


def circle(x, y, r):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none"/>'


def disk(x, y=120):
    return rect(x - 5, y - 22, 10, 44, "@surface-muted")


def flexible(vertical=False):
    return (
        (rect(207, 72, 26, 14) + path("M210 79l5 -4l5 8l5 -8l5 4"))
        if vertical
        else (rect(132, 109, 25, 22) + path("M136 120l5 -5l5 10l5 -10"))
    )


def bearing_frame():
    return group(
        "single-bearing-housing",
        rect(175, 97, 70, 46, "@surface-alt") + path("M188 106v28M232 106v28"),
    )


def horizontal_oh(code):
    motor = group(
        "driver", rect(40, 94, 72, 52, "@surface-muted") + path("M55 146v44M98 146v44")
    )
    base = group("baseplate", rect(30, 190, 380, 10, "@surface-muted"))
    casing = group(
        "pump-casing", circle(310, 120, 40) + path("M350 120h45M310 80V50h28")
    )
    if code == "OH6":
        frame = group(
            "integral-gearbox",
            rect(175, 87, 86, 72) + circle(197, 112, 17) + circle(235, 120, 22),
        )
        coupling = group("flexible-driver-gear-coupling", flexible())
        rotor = group("gear-output-shaft-impeller", path("M235 120H315") + disk(310))
        support = group("gearbox-mount", path("M180 159v31M255 159v31"))
    else:
        frame = bearing_frame()
        coupling = group("flexible-coupling", flexible())
        rotor = path("M157 120H315") + disk(310)
        support = (
            group("foot-support", rect(280, 160, 12, 30) + rect(328, 160, 12, 30))
            if code == "OH1"
            else group("centerline-support", path("M270 120H260V190M350 120H373V190"))
        )
    return (
        motor
        + base
        + casing
        + frame
        + coupling
        + support
        + group("single-stage", group("overhung-impeller", rotor))
    )


def inline_oh(code):
    motor = group("driver", rect(180, 20, 80, 40, "@surface-muted"))
    casing = group("pump-casing", circle(220, 170, 30))
    nozzles = group(
        "vertical-inline-connections",
        path("M110 160H190M250 160H330M110 180H190M250 180H330"),
    )
    impeller = circle(220, 170, 12) + path("M208 170h24M220 158v24")
    if code == "OH3":
        support = group(
            "separate-bearing-bracket", path("M180 90v54h20M260 90v54h-20")
        ) + group(
            "integral-pump-bearing-housing",
            rect(200, 105, 40, 30) + path("M200 135v15M240 135v15"),
        )
        coupling = group("flexible-coupling", flexible(True))
        shaft = path("M220 60v12M220 86v96")
    elif code == "OH4":
        support = ""
        coupling = group(
            "rigid-shaft-coupling", rect(212, 78, 16, 20) + path("M208 82h24M208 94h24")
        )
        shaft = path("M220 60v18M220 98v84")
    else:
        support = coupling = ""
        shaft = group("direct-driver-shaft-impeller", path("M220 60v122") + impeller)
        impeller = ""
    return (
        motor
        + casing
        + nozzles
        + support
        + coupling
        + group("single-stage", group("overhung-impeller", shaft + impeller))
    )


def between_bearings(code, variant):
    base = group("baseplate", rect(35, 190, 370, 10, "@surface-muted"))
    bearing = rect(75, 100, 25, 40) + rect(355, 100, 25, 40)
    shaft = path("M88 120H368")
    stages = (220,) if code in ("BB1", "BB2") else (165, 220, 275)
    stage_id = "one-or-two-stages" if len(stages) == 1 else "multistage-rotor"
    rotor = group(
        "between-bearings-rotor",
        bearing + shaft + group(stage_id, "".join(disk(x) for x in stages)),
    )
    inner = rect(125, 80, 200, 80)
    if code == "BB4":
        casing = group(
            "single-casing",
            group("ring-section-casing", inner + path("M185 80v80M245 80v80", True)),
        )
    elif code == "BB5":
        casing = group(
            "outer-pressure-casing", group("outer-barrel", rect(115, 65, 220, 110))
        ) + group("inner-pumping-element", inner)
    else:
        casing = group("pump-casing", inner)
    joint = (
        group("axial-casing-joint", path("M125 92H325", True))
        if code in ("BB1", "BB3")
        else group("radial-casing-joint", path("M310 65v110", True))
    )
    if code == "BB1":
        support = (
            group("near-centerline-support", path("M125 120H110V190M325 120H340V190"))
            if variant == "BB1-B"
            else group("foot-support", rect(132, 160, 12, 30) + rect(306, 160, 12, 30))
        )
    else:
        support = group("illustrative-support", path("M88 140v50M368 140v50"))
    return base + casing + joint + rotor + support


def suspended(code):
    motor = group("driver", rect(185, 20, 70, 40, "@surface-muted"))
    shaft = path("M220 60V190")
    deck = group("suspension-deck", path("M120 82H360"))
    bowl = rect(195, 155, 50, 45)
    if code in ("VS6", "VS7"):
        casing = group("outer-pressure-casing", rect(175, 95, 90, 115)) + group(
            "inner-pumping-element", bowl
        )
        discharge = group(
            "illustrative-can-connections", path("M175 110H140M236 155V72H325")
        )
    else:
        casing = group("single-casing", bowl) + group(
            "wet-pit-suspension", path("M140 100v112h205V100")
        )
        discharge = (
            group(
                "column-discharge",
                path(
                    "M205 155V100Q205 68 238 68H325M235 155V100Q235 85 250 85H325", True
                ),
            )
            if code in ("VS1", "VS2", "VS3")
            else group(
                "separate-discharge-line",
                path("M245 175H300V60H335M245 187H312V72H335", True),
            )
        )
    if code == "VS4":
        shaft = group(
            "line-shaft",
            group("vertical-shaft", shaft)
            + group(
                "shaft-guide-bushings", rect(212, 110, 16, 8) + rect(212, 138, 16, 8)
            ),
        )
    elif code == "VS5":
        shaft = group("cantilever-shaft", group("vertical-shaft", shaft)) + group(
            "dry-bearing-housing", rect(208, 62, 24, 15)
        )
    else:
        shaft = group("vertical-shaft", shaft)
    impeller = circle(220, 178, 10)
    if code in ("VS1", "VS6"):
        hydraulic = group(
            "diffuser-hydraulics",
            impeller
            + path(
                "M202 175q0 -16 15 -16M223 159q15 0 15 16M238 181q0 16 -15 16M217 197q-15 0 -15 -16",
                True,
            ),
        )
    elif code == "VS3":
        hydraulic = group(
            "axial-flow-hydraulics",
            path("M220 177q-20 -22 -20 -4q0 16 20 4q20 22 20 4q0 -16 -20 -4", True),
        )
    else:
        hydraulic = group(
            "volute-hydraulics",
            impeller
            + path("M220 163C197 163 197 198 220 198C248 198 248 156 226 156", True),
        )
        if code == "VS7":
            hydraulic = group("volute-or-combined-hydraulics", hydraulic)
    return motor + deck + casing + discharge + shaft + hydraulic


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
        '<svg xmlns="http://www.w3.org/2000/svg" width="440" height="240" viewBox="0 0 440 240" role="img"><title>'
        + title
        + '</title><rect width="440" height="240" fill="@surface"/><g stroke="@chart-ink" stroke-width="2" stroke-linejoin="round">'
        + geometry
        + "</g><!-- MEASUREMENTS --></svg>"
    )
