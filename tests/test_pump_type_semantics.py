"""Source-reviewed classification contracts; not whole-equipment certification."""

import json
import re
from importlib.resources import files

from pump.vibration import PUMP_TYPES


def classification():
    return json.loads(
        files("pump.design")
        .joinpath("pump_types", "classification.json")
        .read_text(encoding="utf-8")
    )


def test_source_contract():
    data = classification()
    assert data["edition"] == 12
    assert list(data["types"]) == list(PUMP_TYPES)
    assert "verified" not in data
    for record in data["types"].values():
        assert record["source"].startswith("API610:12 §4.2.2.")
        assert record["fields"]
        for field in record["fields"].values():
            assert field["status"] == "verified-text"
            assert field["source"].startswith("API610:12 §")
            assert field["value"]
        assert set(record["required_features"]).isdisjoint(record["forbidden_features"])
        for feature in record["required_features"] + record["forbidden_features"]:
            assert re.fullmatch(r"[a-z][a-z0-9-]+", feature)
        assert not {"coordinates", "geometry", "dimensions", "svg"} & set(record)


def test_critical_features_and_variants():
    types = classification()["types"]
    assert "single-bearing-housing" in types["OH2"]["required_features"]
    assert "rear-bearing-housing-stand" in types["OH2"]["forbidden_features"]
    assert "direct-driver-shaft-impeller" in types["OH5"]["required_features"]
    assert "gear-pump-shaft-coupling" in types["OH6"]["forbidden_features"]
    assert "submerged-guide-bushing" in types["VS5"]["forbidden_features"]
    assert types["VS7"]["fields"]["hydraulic"]["value"] == [
        "volute",
        "volute-with-diffuser",
    ]
    variants = types["BB1"]["variants"]
    assert set(variants) == {"BB1-A", "BB1-B"}
    assert all(v["stored_code"] == "BB1" for v in variants.values())
    assert not set(variants) & set(PUMP_TYPES)
    assert (
        types["BB5"]["optional_facts"]["inner-construction"]["status"]
        == "informative-text"
    )
    assert set(classification()["special_consideration"]["codes"]) == {
        "OH1",
        "OH4",
        "OH5",
        "BB4",
    }
