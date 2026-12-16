# TR-04 · Pump types and measurement locations

**Goal:** identify a documented type, distinguish construction/measurement groups,
and use generic figures without guessing. **Time:** 30–45 minutes. Hands-on guide;
no notebook required. All descriptions below are **fictional training data**.

## Before you start

Read [Pump types](../concepts/pump-types.md) and [Vibration](../concepts/vibration.md).
Use a disposable copy of the public [sample](../../examples/sample_project.pumpflow),
or a new training project, not confidential data. Browser users first populate
the offline cache per [TR-02](TR-02-witness-with-the-browser.md). Python snippets
use the `pump` environment. No licensed text or figure is needed.

## Guided practice

The revised original schematics distinguish subtype features. Read edition-12
scope notes separately from equipment conformity. BB1-A/BB1-B are temporary
preview alternatives; confirming saves BB1 only. OH1/OH4/OH5/BB4 have special
considerations under §6.2/Table 3, not automatic rejection. Measurement direction
notes identify verified surfaces, conditional shaft guidance and unverified
OH4/OH5 application extrapolation; markers are not sensor coordinates.

1. A fictional datasheet says horizontal, flexibly coupled, centreline-mounted
   overhung pump. Compare OH1/OH2 text; select OH2 using the existing list.
2. Read **General configuration; not an exact cutaway**. The picture does not
   prove the mounting detail; the datasheet does.
3. Open Compare pump types, browse OH1, toggle measurement view, then Cancel or
   Escape. OH2 stays effective; reopening must not retain the cancelled draft.
4. Confirm OH1 explicitly; it now changes the existing field. Clear it using the
   original list and verify no type is guessed or implicitly restored.
5. Wire Rated Point to Test Points. Browse comparison there: no local Confirm.
   Make Rated Point's type empty; a previously stored local type remains ignored.
6. Switch the guide to PT: **Comparar tipos de bomba**, **Confirmar**, **Cancelar**.
   Candidate/layer/code stay unchanged; report/project language does not change.
7. Use Tab/Shift+Tab and Escape; focus returns to the comparison trigger.
8. After browser caching, repeat both views/languages offline. External
   documentation need not be available. Record checks actually performed.

The desktop comparison uses a candidate list and larger preview; web uses cards.
Neither the guide nor this training selects hydraulic duty or changes verdicts.

For pumps with proximity probes, the MRT Log offers the Shaft DE / NDE X / Y group.  The
MRT Check judges it against the API 610 shaft limit of the edition, from the Rated
Point speed and pump type (OH/BB when no type is set): an OH2 at 2980 r/min gets 42 µm
peak-to-peak.  The witness still checks by hand the discrete-frequency displacement
limits and the runout records; the tool does not subtract runout or apply the +30 %
outside the preferred operating region.

## Optional executable checks

```python
from pump.pump_types import get_type, catalog
from pump.vibration import locations_for, pump_family

assert "foot-mounted" in get_type("OH1")["description"]
assert "centreline-mounted" in get_type("OH2")["description"]
assert get_type("OH3")["family"] == "OH"
assert get_type("OH3")["measurement_group"] == pump_family("OH3") == "OH_VIL"
assert [loc.key for loc in locations_for("OH3")] == ["drv", "pbh"]
assert "single casing" in get_type("BB4")["description"]
assert "double casing" in get_type("BB5")["description"]
assert get_type("VS1")["construction_asset"] != get_type("VS6")["construction_asset"]
assert get_type("") is None and get_type("UNKNOWN") is None
assert get_type("OH2", "pt")["code"] == "OH2"
assert all(e["generic"] and not e["source"]["verified"] for e in catalog())
```

```python
from types import SimpleNamespace
from pumpflow.nodes.test_points import effective_pump_type

local = {"pump_type": "OH2"}
assert effective_pump_type(local, None) == ("OH2", "node")
assert effective_pump_type(local, SimpleNamespace(pump_type="VS6")) == ("VS6", "rated")
assert effective_pump_type(local, SimpleNamespace(pump_type=None)) == (None, "rated")
assert local == {"pump_type": "OH2"}
```

## Exercises

1. A datasheet says horizontal, flexibly coupled, centreline-mounted overhung:
   OH1 or OH2? What resolves the choice?
2. What construction family, measurement group and location keys apply to OH3?
3. Multistage, radially split, double-casing between-bearings: BB4 or BB5?
4. A generic suspended diffuser sketch has no casing information: VS1 or VS6?
5. Local Test Points OH2 plus wired Rated Point with empty type: which wins?
6. Inherited VS6 and a browsed OH1: can the guide confirm a local override?
7. Start with OH2, browse OH1 and Cancel; then reopen and Confirm OH1. Which
   actions change the field? What if the initial selection was empty?
8. Does PT or offline use change the code, report language or verification status?

## Answers

1. **OH2**; documented centreline mounting, not the generic drawing. OH1 is foot-mounted.
2. Construction **OH**, measurement **OH_VIL**, keys **drv**, **pbh**. Family browsing alone selects nothing.
3. **BB5** is double casing; BB4 single casing. Shared imagery cannot prove it.
4. **Unresolved**: obtain single/double-casing evidence; never guess from the image.
5. **Empty inherited value**, source rated. Set the code upstream; DE/NDE fallback
   columns are not proof of classification.
6. **No**; read-only browsing keeps VS6 effective and offers no Confirm override.
7. Cancel/Escape keeps OH2 and discards the draft; explicit Confirm changes to
   OH1. Opening/cancelling an empty selection does not select or create a setting.
8. **No**; only presentation changes. Code/draft/layer and report language stay;
   source-recorded references remain unverified. Documentation may be unavailable offline.

## Sources and completion

References are encoded application facts, not independent standards verification
for this module. No API/HI equivalence is asserted. Review the concept guide's
original-artwork provenance, consult your own applicable standard, and record
whether keyboard, inheritance and offline exercises were actually performed.

Return to [training](README.md) or [TR-01](TR-01-witness-performance-test.md).
