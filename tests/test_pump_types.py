"""Visual catalog preserves the authoritative engineering mappings."""

import json
import os
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from pump.pump_types import catalog, get_type, guide_labels
from pump.vibration import PUMP_TYPES, locations_for, pump_family


@pytest.mark.parametrize("lang", ["en", "pt"])
def test_catalog(lang):
    entries = catalog(lang)
    assert [e["code"] for e in entries] == list(PUMP_TYPES)
    assert len(entries) == 18
    assert json.loads(json.dumps(entries)) == entries
    assert entries == catalog(lang)
    for e in entries:
        assert e["measurement_group"] == pump_family(e["code"])
        assert e["family"] == e["code"][:2]
        assert e["generic"] and e["generic_note"] == guide_labels(lang)["generic"]
        assert e["description"] and e["distinctions"]
        assert e["source"]["verified"] is False
        if lang == "en":
            assert e["description"] == PUMP_TYPES[e["code"]]
        expected = [loc.key for loc in locations_for(e["code"])]
        assert [loc["key"] for loc in e["locations"]] == expected
        construction = ET.fromstring(e["construction_svg"])
        measurement = ET.fromstring(e["measurement_svg"])
        assert not construction.findall(".//*[@data-location]")
        assert [
            m.attrib["data-location"]
            for m in measurement.findall(".//*[@data-location]")
        ] == expected


@pytest.mark.parametrize("code", [None, "", " ", "OH99", "<script>", "../oh.svg"])
def test_unknown_not_guessed(code):
    assert get_type(code) is None


def test_normalization_and_localization():
    assert get_type(" oh3 ") == get_type("OH3")
    assert get_type("OH3")["family"] == "OH"
    assert get_type("OH3")["measurement_group"] == "OH_VIL"
    assert catalog("pt-BR") == catalog("pt")
    assert catalog("fr") == catalog("en")
    assert set(guide_labels("pt")) == set(guide_labels("en"))
    for en, pt in zip(catalog("en"), catalog("pt"), strict=True):
        assert en["description"] != pt["description"]
        assert en["code"] == pt["code"]
        assert all(
            a["label"] != b["label"]
            for a, b in zip(en["locations"], pt["locations"], strict=True)
        )


def test_fresh_metadata():
    original = catalog()
    changed = catalog()
    changed[0]["locations"].clear()
    changed[0]["source"]["artwork"]["asset"]["codes"].clear()
    assert catalog() == original
    labels = guide_labels()
    labels.clear()
    assert guide_labels()


def test_web_catalog_boundary():
    from pumpflow.webapi import pump_type_catalog, pump_types

    assert pump_types() == [[code, desc] for code, desc in PUMP_TYPES.items()]
    for lang in ("en", "pt"):
        response = pump_type_catalog(lang)
        assert response == {
            "language": lang,
            "entries": catalog(lang),
            "labels": guide_labels(lang),
        }
        assert json.loads(json.dumps(response)) == response


def test_missing_art_retains_metadata(monkeypatch):
    import pump.pump_types as module

    original = module._resource_text

    def missing(name):
        if name.endswith(".svg") or name == "renderer.py":
            raise FileNotFoundError(name)
        return original(name)

    monkeypatch.setattr(module, "_resource_text", missing)
    e = get_type("OH2")
    assert e["description"] and e["locations"]
    assert e["construction_svg"] is None and e["measurement_svg"] is None


def test_qt_free(tmp_path):
    script = """
import builtins,sys
sys.path.insert(0,sys.argv[1])
original=builtins.__import__
def guarded(name,*args,**kwargs):
    assert name.split('.')[0] not in {'PySide6','pyqtgraph','PyQt6','qtpy'}, name
    return original(name,*args,**kwargs)
builtins.__import__=guarded
from pump.pump_types import catalog
assert len(catalog('pt'))==18
"""
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "-I", "-c", script, str(root)],
        cwd=tmp_path,
        env={**os.environ, "PYTHONPATH": ""},
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr
