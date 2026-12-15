# Pump types: construction and measurement locations

The visual guide helps identify a **documented construction type**, not select
a pump hydraulically for a service. Every drawing is an original generic
configuration, **not an exact cutaway** or an official standard figure. Confirm
the subtype against the manufacturer datasheet; never identify it from a sketch alone.

## Construction families are not measurement groups

The browser groups OH (overhung), BB (between bearings) and VS (vertically
suspended). `pump.vibration.pump_family()` separately supplies measurement groups:
for example OH3 belongs to construction family OH but measurement group OH_VIL.
`locations_for()` supplies existing location keys and legends. No new
measurement rules or acceptance limits are introduced by the drawings.

## Source-shared gallery

Descriptions, distinctions, both SVG views, scoped review notes and measurement
legends below are generated from `pump.pump_types.catalog()`. No separately
authored documentation taxonomy or SVG copies exist. The directive also accepts
`:language: pt` for Portuguese presentation.

```{pump-type-gallery}
:language: en
```

## Differences a generic drawing cannot prove

- OH1/OH2: the original schematics now distinguish foot versus centreline support; confirm the actual mounting from vendor documents.
- OH3/OH4/OH5: separate bracket/flexible coupling, rigid coupling and direct driver shaft have distinct schematics.
- BB4/BB5: ring-section versus outer-barrel construction is shown symbolically, not as a manufacturing section.
- VS1/VS6: single versus double casing is distinguished; the installed equipment still needs documentary confirmation.
- OH6: gears, ratios, speeds and exact bearings are not depicted.

Measurement markers are explanatory anchors, **not sensor coordinates**. The
existing application applies OH3 locations to OH4/OH5 as well; that is an
implementation fact, not new independent standards verification. Continue with
[Vibration](vibration.md) for measurement quantities and acceptance behavior.

## Using the desktop and browser guides

Open Rated Point or Test Points properties/form. The existing list remains an
editing control; choosing a code immediately updates its preview. Switch between
Construction and Measurement locations, or open Compare pump types. In the web,
choose a candidate card; on desktop, choose a candidate in the list beside the
larger preview. Browsing changes only a draft: **Confirm** applies it; **Cancel**
or Escape discards it and reopening starts from the current value.

Test Points with a wired Rated Point is read-only, including when the upstream
type is empty. A stored local type never overrides that empty inherited value.
Read-only comparison allows browsing but no Confirm. Empty/unknown values do not
receive guessed figures; DE/NDE fallback columns are not type identification.
Clearing through the original list still omits the `pump_type` setting.

The guide-local EN/PT choice is ephemeral and independent of project/report
language. Browser figures are inside the cached Python wheel; after initial
online caching they work offline. Open documentation is an explicit action;
external documentation may be unavailable offline. See [TR-02](../training/TR-02-witness-with-the-browser.md).

## Evidence and provenance

The catalog retains `source.status = "code-recorded-unverified"` and
`source.verified = false`. Source comments refer to API 610 8th Table 1-1 and
11th/12th Table 1 for codes; 8th Figures 2-8A/B, 11th 31–33 and 12th 32–34 for
locations. Earlier references were not independently checked in the first delivery;
project 007 now records edition-12 classification text and privately reviewed
measurement direction/surface evidence. The old entry-wide status remains for
compatibility; the scoped classification and measurement records identify what
was actually checked. OH4/OH5 measurement extrapolation remains unverified.
Consult your own applicable licensed edition. No verified HI crosswalk or
API/HI equivalence is asserted; no licensed figures/passages are reproduced.

Original artwork is governed by the existing Apache-2.0 repository license;
[provenance](https://github.com/eu-cristofer/CentrifugalPump/blob/main/pump/design/pump_types/provenance.json)
records inputs, limitations and review. Unknown-origin owner SVGs were preserved,
not consumed. Sphinx embeds safe catalog SVGs as image data, not inline SVG DOM.

Practise with [TR-04](../training/TR-04-pump-types-and-measurement-locations.md),
then return to the broader [TR-01](../training/TR-01-witness-performance-test.md) witness workflow.
