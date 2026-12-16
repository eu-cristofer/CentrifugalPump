# Construction review — sprint 2

Original geometry lives in the packaged `renderer.py`, with semantic groups that
contain actual shapes. A QtSvg contact sheet of all 18 codes was inspected on
2026-12-03. No API figure coordinates/layout or owner SVGs were drafting inputs.

Reviewed distinctions: OH1 feet/OH2 centreline support and one bearing housing;
OH3 bracket/flexible coupling/OH4 rigid coupling/OH5 continuous driver shaft;
OH6 integral output without pump/gear coupling; BB stage/split/ring/barrel
differences; VS hydraulic forms, column/separate discharge, supported line shaft
versus cantilever, and outer casing. BB1 support alternatives are rendered by
the same original renderer; the default is explicitly an illustrative foot
arrangement, not a stored mounting designation.

The graphical convention is symbolic: circles/disks and casing boundaries are
not manufacturing sections. VS stage count remains unspecified; BB1/BB2 show
one permissible stage. OH6 is the horizontal orientation example; VS7 shows
volute-only among permitted alternatives. Additional context and user-selectable
BB1 preview variants are integrated in sprint 4.

Construction IDs now resolve to `renderer.py#<type>`, not group SVGs. Earlier
group SVGs remain measurement-only pending sprint 3. A one-line TR-04 executable
assertion was corrected to reflect the new distinct VS assets; full content
revision remains sprint 4. No engine mapping or expected verdict changed.

## Revision — 2026-12-07: drafting redesign

The owner found the symbolic drawings too poor. `renderer.py` is now a small
drafting kit: hatched section walls with cut-out cavities, rotating parts in the
accent colour (closed impellers with eye and shrouds, double-suction for BB1/BB2,
opposed groups for BB3), flanged nozzles with flow arrows, bearing and seal
symbols, dash-dot centrelines, motors with fins and feet, and floor, pit and
liquid-level symbols for the VS types. BB views show the upper half in section
and the lower half in elevation, so split joints, face-on nozzle flanges and
supports stay visible. The features still come only from `classification.json`;
no API figure was consulted for geometry or layout. All 18 codes and both BB1
variants were inspected as a rendered contact sheet (rsvg and QtSvg).

The measurement view is now the same construction drawing with markers placed
by `renderer.anchors()` on the real bearing housing, driver, gearbox or thrust
bearing; the five application-group SVG templates were removed.

## Revision — 2026-12-07: 3D identification illustrations

The owner found the section drawings still too schematic and asked for pictures
that identify each type by its silhouette, in 3D and colour.  `renderer.py` now
builds an original 3D model per construction from convex primitives (boxes,
cylinders, cones, extruded volute profiles) and renders it as a shaded
orthographic view in plain SVG paths: back-face culling, three tones per
material from the new `pump-fig-*` design tokens, painter's order, a convex-hull
outline per part.  The `data-feature` groups, the BB1-A/BB1-B variants and the
`render_construction`/`anchors` API are unchanged; the measurement anchors are
now 3D points projected with each drawing's own fit.

Arrangement facts (which parts a type has, where they sit, rough relative size)
were checked against the owner's licensed copy of the ANSI/HI 14.1-14.2
nomenclature figures; no figure was traced or used as geometry.  That check led
to: a closed bearing bracket with a window over the pump bearing housing and
flexible coupling (OH3); a motor stand showing the rigid coupling (OH4); the
vertical casing, gearbox, stand and motor stack (OH6, replacing the horizontal
example); casing-carried bearing housings, a deep lower half on feet and side
nozzles (BB1, BB3); a short, tall volute with top and bottom nozzles (BB2);
heads larger than the stage rings (BB4); a cone transition to the volute (VS2);
a large discharge elbow (VS3); a motor stand on the plate (VS4).  `tbh` sits on
the motor mounting flange (VS1-VS3, VS6, VS7) or on the pump's thrust bearing
housing (VS4, VS5), the two alternatives `pump.vibration` names.

All 18 constructions, BB1-B and the 18 measurement views were inspected as
rendered contact sheets.  Proportions are illustrative, not manufacturing
dimensions; BB5's inner element is not shown.
