"""The docs theme takes its colours and fonts from pump/design/tokens.json."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

from pump import design

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "docs" / "_ext" / "pumpflow_theme.py"
HAND_CSS = ROOT / "docs" / "_static" / "pumpflow.css"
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


def test_write_token_css_is_idempotent(tmp_path):
    path = theme.write_token_css(tmp_path)
    assert path.read_text(encoding="utf-8") == theme.token_css()
    first = path.stat().st_mtime_ns
    assert theme.write_token_css(tmp_path) == path
    assert path.stat().st_mtime_ns == first


def test_hand_css_uses_only_known_variables():
    css = HAND_CSS.read_text(encoding="utf-8")
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b", css)
    allowed = set(theme.MAPPED_TOKENS) | {"font-sans", "font-mono"} | HELPERS
    used = set(re.findall(r"var\(--pf-([a-z0-9-]+)", css))
    assert used and used <= allowed, used - allowed


def test_helpers_defined_in_conf():
    conf = CONF.read_text(encoding="utf-8")
    for name in HELPERS:
        assert f'"pf-{name}"' in conf
