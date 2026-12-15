"""The docs theme takes its colours, type and texts from pump/design/tokens.json."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

from pump import design

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "docs" / "_ext" / "pumpflow_theme.py"
HAND_CSS = ROOT / "docs" / "_static" / "pumpflow.css"
BRAND = ROOT / "docs" / "_templates" / "sidebar" / "brand.html"
CONF = ROOT / "docs" / "conf.py"

#: Helpers defined per light/dark scheme in docs/conf.py.
HELPERS = {"heading", "table-head"}


def _load():
    spec = importlib.util.spec_from_file_location("pumpflow_theme", EXT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


theme = _load()


def test_mapped_tokens_exist():
    names = {t["name"] for t in design.tokens()["color"]["tokens"]}
    missing = [n for n in theme.MAPPED_TOKENS if n not in names]
    assert not missing


def test_token_css_resolves_aliases():
    css = theme.token_css()
    body = css.split(":root {", 1)[1]
    assert not re.search(r"\{[a-z]", body)
    assert f"--pf-accent: {design.color('accent')};" in css
    assert "--pf-font-sans:" in css and "--pf-font-mono:" in css


def test_welcome_header_values_come_from_tokens():
    variables = theme.css_variables()
    title = design.text_style("welcome-title")
    assert variables["fs-welcome-title"] == title["fontSize"]
    assert variables["fw-welcome-title"] == str(title["fontWeight"])
    assert variables["ls-welcome-title"] == title["letterSpacing"]
    assert variables["radius-welcome"] == f"{design.length('radius-welcome'):g}px"


def test_brand_texts_are_the_token_samples():
    texts = theme.brand_texts()
    assert texts["pf_wordmark"] == design.text_style("welcome-title")["sample"]
    assert texts["pf_subtitle"] == design.text_style("subtitle")["sample"]
    template = BRAND.read_text(encoding="utf-8")
    assert "{{ pf_wordmark }}" in template and "{{ pf_subtitle }}" in template


def test_write_token_css_is_idempotent(tmp_path):
    path = theme.write_token_css(tmp_path)
    assert path.read_text(encoding="utf-8") == theme.token_css()
    first = path.stat().st_mtime_ns
    assert theme.write_token_css(tmp_path) == path
    assert path.stat().st_mtime_ns == first


def _cells(pieces):
    return [cell for _, cells in pieces for cell in cells]


def test_logo_letters_are_exact_tetromino_tilings():
    for pieces in (theme.LOGO_P, theme.LOGO_F):
        assert all(len(cells) == 4 for _, cells in pieces)
        cells = _cells(pieces)
        assert len(cells) == len(set(cells))
        assert all(
            0 <= r < theme.LOGO_ROWS and 0 <= c < theme.LOGO_LETTER_COLS
            for r, c in cells
        )
    assert len(_cells(theme.LOGO_P)) == 28
    assert len(_cells(theme.LOGO_F)) == 24


def test_logo_colours_come_from_blue_tokens_and_stay_legible():
    colours = theme.logo_row_colours()
    assert len(colours) == theme.LOGO_ROWS
    assert colours[0] == design.color(theme.LOGO_TOP)
    assert colours[-1] == design.color(theme.LOGO_BOTTOM)
    # the logo sits on the title-bg band: every row keeps the 3:1 graphics floor
    assert all(design.contrast(c, "title-bg") >= 3.0 for c in colours)


def test_logo_svg_is_deterministic_and_has_no_other_colours():
    svg = theme.logo_svg()
    assert svg == theme.logo_svg()
    assert svg.count("<rect") == 52
    assert set(re.findall(r'fill="(#[0-9a-f]{6})"', svg)) == set(
        theme.logo_row_colours()
    )


def test_write_logo_svg_is_idempotent(tmp_path):
    path = theme.write_logo_svg(tmp_path)
    assert path.read_text(encoding="utf-8") == theme.logo_svg()
    first = path.stat().st_mtime_ns
    assert theme.write_logo_svg(tmp_path) == path
    assert path.stat().st_mtime_ns == first


def test_hand_css_uses_only_known_variables():
    css = HAND_CSS.read_text(encoding="utf-8")
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b", css)
    allowed = set(theme.css_variables()) | HELPERS
    used = set(re.findall(r"var\(--pf-([a-z0-9-]+)", css))
    assert used and used <= allowed, used - allowed


def test_helpers_defined_in_conf():
    conf = CONF.read_text(encoding="utf-8")
    for name in HELPERS:
        assert f'"pf-{name}"' in conf
