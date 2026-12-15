"""Gallery and training consume shared code/artwork, not a second taxonomy."""

import base64
import importlib.util
import re
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from pump.pump_types import catalog

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "gallery", ROOT / "docs/pump_type_gallery.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


@pytest.mark.parametrize("lang", ["en", "pt"])
def test_gallery_matches_catalog(lang):
    text = module.render_gallery(lang)
    assert text == module.render_gallery(lang)
    root = ET.fromstring(text)
    entries = catalog(lang)
    articles = root.findall("./section/article")
    assert [a.attrib["data-code"] for a in articles] == [e["code"] for e in entries]
    for article, entry in zip(articles, entries, strict=True):
        assert article.find("h3").text == f'{entry["code"]} — {entry["description"]}'
        for figure, key in zip(
            article.findall("figure"),
            ("construction_svg", "measurement_svg"),
            strict=True,
        ):
            image = figure.find("img")
            assert (
                base64.b64decode(image.attrib["src"].split(",")[1]).decode()
                == entry[key]
            )
            assert entry["alt"] in image.attrib["alt"]
            assert figure.find("figcaption").text == entry["generic_note"]
        assert [n.find("dd").text for n in article.findall("./dl/div")] == [
            loc["label"] for loc in entry["locations"]
        ]
    assert not root.findall(".//svg") and not root.findall(".//script")


def test_training_exercises_and_executable_answers():
    path = ROOT / "docs/training/TR-04-pump-types-and-measurement-locations.md"
    text = path.read_text(encoding="utf-8")
    for heading in (
        "Before you start",
        "Guided practice",
        "Exercises",
        "Answers",
        "Sources and completion",
    ):
        assert "## " + heading in text
    for word in ("fictional", "generic", "read-only", "offline", "Cancel", "Confirm"):
        assert word in text
    snippets = re.findall(r"```python\n(.*?)```", text, re.S)
    assert len(snippets) == 2
    for snippet in snippets:
        exec(compile(snippet, str(path), "exec"), {})


def test_concept_uses_directive_and_links_exist():
    guide = ROOT / "docs/concepts/pump-types.md"
    text = guide.read_text(encoding="utf-8")
    assert "```{pump-type-gallery}" in text
    assert "code-recorded-unverified" in text
    assert "not independently checked" in text
    for path in (
        guide,
        ROOT / "docs/training/TR-04-pump-types-and-measurement-locations.md",
    ):
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if "://" not in link:
                assert (path.parent / link).exists()
