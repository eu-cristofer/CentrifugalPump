"""Safety, provenance and resources from an extracted installed wheel."""

import json
import os
import subprocess
import sys
from importlib.resources import files
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from pump import design
from pump.pump_types import catalog

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = (
    "renderer.py",
    "classification.json",
    "measurement.json",
    "provenance.json",
)


def test_safe_svg_and_tokens():
    allowed = {"svg", "title", "g", "rect", "path", "circle", "text"}
    colors = {design.color(t["name"]) for t in design.tokens()["color"]["tokens"]}
    for lang in ("en", "pt"):
        for entry in catalog(lang):
            for key in ("construction_svg", "measurement_svg"):
                text = entry[key]
                assert "@" not in text and "<!DOCTYPE" not in text
                tree = ET.fromstring(text)
                assert tree.attrib["viewBox"] == "0 0 440 240"
                assert (
                    entry["generic_note"]
                    in tree.find("{http://www.w3.org/2000/svg}title").text
                )
                for el in tree.iter():
                    assert el.tag.split("}")[-1] in allowed
                    for name, value in el.attrib.items():
                        assert not name.lower().startswith("on")
                        assert name not in {"href", "style", "src"}
                        assert not any(
                            bad in value.lower()
                            for bad in (
                                "http:",
                                "https:",
                                "javascript:",
                                "data:",
                                "url(",
                            )
                        )
                        if name in ("fill", "stroke"):
                            assert value == "none" or value in colors


def test_provenance():
    manifest = json.loads(
        files("pump.design")
        .joinpath("pump_types", "provenance.json")
        .read_text(encoding="utf-8")
    )
    assert manifest["origin"] == "original-project-artwork"
    assert manifest["license"] == "Apache-2.0"
    assert manifest["review_status"] == "reviewed-original-project-artwork"
    assert not manifest["owner_geometry_consumed"]
    assert not manifest["external_figure_geometry_consumed"]
    assert not manifest["private_materials_consumed"]
    groups = {"oh.svg", "oh_vil.svg", "oh6.svg", "bb.svg", "vs.svg"}
    assert set(manifest["assets"]) == groups
    assert all(a["path"].endswith("renderer.py") for a in manifest["assets"].values())
    for e in catalog():
        asset = manifest["assets"][e["measurement_group"].lower() + ".svg"]
        assert e["code"] in asset["codes"] and asset["generic"] and asset["omitted"]


def test_wheel_resources_independent_of_checkout(tmp_path):
    wheels = tmp_path / "wheels"
    env = {**os.environ, "PYTHONPATH": ""}
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "build",
            "--wheel",
            "--no-isolation",
            "--outdir",
            str(wheels),
            str(ROOT),
        ],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    wheel = next(wheels.glob("*.whl"))
    installed = tmp_path / "installed"
    with ZipFile(wheel) as archive:
        assert "pump/pump_types.py" in archive.namelist()
        assert "pump/design/pump_types/renderer.py" in archive.namelist()
        assert "pump/design/pump_types/classification.json" in archive.namelist()
        for name in RESOURCES:
            path = "pump/design/pump_types/" + name
            assert archive.read(path).decode("utf-8") == files("pump.design").joinpath(
                "pump_types", name
            ).read_text(encoding="utf-8")
        archive.extractall(installed)
    script = """
import sys
from pathlib import Path
root=Path(sys.argv[2]).resolve()
sys.path[:]=[p for p in sys.path if p and not Path(p).resolve().is_relative_to(root)]
sys.path.insert(0,sys.argv[1])
import pump.pump_types as guide
assert Path(guide.__file__).resolve().is_relative_to(Path(sys.argv[1]).resolve()),guide.__file__
for lang in ('en','pt'):
    entries=guide.catalog(lang)
    assert len(entries)==18
    assert all(e['construction_svg'] and e['measurement_svg'] for e in entries)
"""
    result = subprocess.run(
        [sys.executable, "-I", "-c", script, str(installed), str(ROOT)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr
