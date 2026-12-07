"""Reviewed guidance stays distinct from application channels and artwork."""

import json
from importlib.resources import files

from pump.pump_types import get_type
from pump.vibration import PUMP_TYPES, locations_for


def data():
    return json.loads(
        files("pump.design")
        .joinpath("pump_types", "measurement.json")
        .read_text(encoding="utf-8")
    )


def test_review_scope_and_all_codes():
    d = data()
    assert d["metadata"]["edition"] == 12
    assert d["metadata"]["artwork_status"] == "application-existing-unverified"
    assert list(d["types"]) == list(PUMP_TYPES)
    for code in PUMP_TYPES:
        e = get_type(code)
        assert (
            e["measurement_guidance"]["axes"] == d["groups"][d["types"][code]]["axes"]
        )
        assert [loc["key"] for loc in e["locations"]] == [
            loc.key for loc in locations_for(code)
        ]


def test_conditions_alternatives_and_extrapolation():
    d = data()
    for code in ("OH4", "OH5"):
        assert d["groups"][code]["axes"]["status"] == "unverified-extrapolation"
        assert not d["groups"][code]["axes"]["radial"]
    assert not d["groups"]["VS"]["locations"]["simultaneously_required"]
    assert d["groups"]["OH"]["axes"]["radial"] == ["H", "V"]
    assert d["groups"]["OH3"]["axes"]["radial"] == ["X", "Y"]
    assert d["shared"]["plane_rule"]["strength"] == "recommendation"
    assert not d["shared"]["plane_rule"]["all_axes_every_point"]
    assert d["shared"]["shaft_guidance"]["condition_operator"] == "all"
    assert len(d["shared"]["shaft_guidance"]["conditions"]) == 2
    assert not d["shared"]["shaft_guidance"]["new_engine_channels"]


def test_json_safe_bilingual_and_fresh():
    for code in PUMP_TYPES:
        en, pt = get_type(code), get_type(code, "pt")
        assert en["measurement_guidance"]["note"] != pt["measurement_guidance"]["note"]
        assert json.loads(json.dumps(en)) == en
    e = get_type("OH3")
    e["measurement_guidance"]["axes"]["radial"].clear()
    assert get_type("OH3")["measurement_guidance"]["axes"]["radial"]
