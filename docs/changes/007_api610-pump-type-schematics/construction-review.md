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
