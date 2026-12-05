"""Actual shape-backed subtype features, not similarity to standard artwork."""

from xml.etree import ElementTree as ET

import pytest

from pump import design
from pump.design.pump_types.renderer import render_construction
from pump.vibration import PUMP_TYPES
from test_pump_type_semantics import classification


@pytest.mark.parametrize("code", list(PUMP_TYPES))
def test_drawn_features(code):
    root = ET.fromstring(render_construction(code))
    groups = {g.attrib["data-feature"]: g for g in root.findall(".//*[@data-feature]")}
    record = classification()["types"][code]
    assert set(record["required_features"]) <= groups.keys()
    assert not set(record["forbidden_features"]) & groups.keys()
    for name in record["required_features"]:
        assert any(
            n.tag.split("}")[-1] in {"path", "rect", "circle"}
            for n in groups[name].iter()
        )
    assert "@" not in design.render(render_construction(code))


def test_distinct_geometry_and_mounting_variants():
    drawings = []
    for code in PUMP_TYPES:
        root = ET.fromstring(render_construction(code))
        root.remove(root.find("{http://www.w3.org/2000/svg}title"))
        drawings.append(ET.tostring(root))
    assert len(set(drawings)) == 18
    record = classification()["types"]["BB1"]
    for variant in record["variants"]:
        root = ET.fromstring(render_construction("BB1", variant=variant))
        names = {g.attrib["data-feature"] for g in root.findall(".//*[@data-feature]")}
        assert set(record["variants"][variant]["required_features"]) <= names
        assert not set(record["variants"][variant]["forbidden_features"]) & names


def test_no_guessing_or_incompatible_variant():
    with pytest.raises(ValueError):
        render_construction("UNKNOWN")
    with pytest.raises(ValueError):
        render_construction("OH2", variant="BB1-B")
