"""
Performance Explorer data (``pumpflow.nodes.explore_plot``): the Qt-free layers
and readout used by the desktop dialog and the browser, the optional
``readout_q`` setting and a desktop smoke test.
"""

import os
from pathlib import Path

import numpy as np
import pytest

from pumpflow import settings_codec
from pumpflow.engine import Graph
from pumpflow.nodes.explore_plot import (
    explorer_layers,
    explorer_readout,
    readout_default_q,
    readout_q_setting,
)
from pumpflow.persistence import read_json

FIXTURE = Path(__file__).parent / "fixtures" / "v1" / "explore_performance.pumpflow"


@pytest.fixture(scope="module")
def graph():
    g = Graph.from_dict(read_json(str(FIXTURE)))
    g.evaluate()
    return g


@pytest.fixture(scope="module")
def signals(graph):
    node = graph.node_by_id("explore")
    inputs = graph.gather_inputs(node)
    return {
        "models": node.all_of(inputs, "FittedModel"),
        "testsets": node.all_of(inputs, "TestPointSet"),
        "corrected": node.all_of(inputs, "CorrectedCurve"),
        "points": node.all_of(inputs, "Points"),
        "rated": node.first(inputs, "RatedPoint"),
    }


def _layers(s):
    return explorer_layers(
        s["models"], s["testsets"], s["corrected"], s["points"], s["rated"]
    )


def _no_nan(x):
    if isinstance(x, float):
        assert np.isfinite(x)
    elif isinstance(x, dict):
        for v in x.values():
            _no_nan(v)
    elif isinstance(x, (list, tuple)):
        for v in x:
            _no_nan(v)


def test_layers_lists_are_equal_length_and_nan_free(signals):
    layers = _layers(signals)
    assert layers["models"] and layers["testsets"] and layers["points"]
    _no_nan(layers)
    for m in layers["models"]:
        n = len(m["poly"]["q"])
        assert n == 160
        for key in ("head", "power", "eff"):
            if m["poly"][key] is not None:
                assert len(m["poly"][key]) == n
        sp = m["spline"]
        if sp is not None:
            for key in ("head", "power", "eff"):
                if sp[key] is not None:
                    assert len(sp[key]) == len(sp["q"])
    for key in ("testsets", "corrected"):
        for t in layers[key]:
            n = len(t["q"])
            assert len(t["head"]) == len(t["power"]) == len(t["eff"]) == n
    lo, hi = layers["span"]
    assert lo < hi
    rated = signals["rated"]
    assert layers["rated_q"] == pytest.approx(rated.q.to("m**3/h").magnitude)


def test_readout_equals_polyval_at_rated_flow(signals):
    models = signals["models"]
    q = readout_default_q(models, signals["rated"], None)
    assert q == pytest.approx(signals["rated"].q.to("m**3/h").magnitude)
    row = explorer_readout(models, q)["rows"][0]
    m = models[0]
    assert row["head"] == pytest.approx(float(np.polyval(m.head_coeffs, q)))
    assert row["power"] == pytest.approx(float(np.polyval(m.power_coeffs, q)))
    assert row["eff"] == pytest.approx(float(np.polyval(m.efficiency_coeffs, q)))
    assert (row["d_head"], row["d_power"], row["d_eff"]) == ("—", "—", "—")


def test_second_model_delta_is_signed_percent(signals):
    models = [signals["models"][0], signals["models"][0]]
    rows = explorer_readout(models, 800.0)["rows"]
    assert rows[0]["d_head"] == "—"
    assert rows[1]["d_head"] == "+0.0"


def test_default_q_order_setting_rated_middle(signals):
    models, rated = signals["models"], signals["rated"]
    assert readout_default_q(models, rated, 650.0) == 650.0
    lo, hi = _layers(signals)["span"]
    assert readout_default_q(models, None, None) == pytest.approx((lo + hi) / 2)
    assert readout_default_q([], None, None) == 50.0


def test_readout_follows_readout_q_setting(signals):
    models = signals["models"]
    s = {"readout_q": 1000.0, "readout_q_unit": "m³/h"}
    q = readout_default_q(models, signals["rated"], readout_q_setting(s))
    assert q == pytest.approx(1000.0)
    assert explorer_readout(models, q)["q"] == pytest.approx(1000.0)
    assert readout_q_setting({}) is None


def test_readout_q_setting_converts_to_m3h():
    s = {"readout_q": 1.0, "readout_q_unit": "l/s"}
    assert readout_q_setting(s) == pytest.approx(3.6)


def test_readout_q_unset_is_omitted_and_roundtrips():
    assert settings_codec.encode("explore_plot", {}) == {}
    assert settings_codec.decode("explore_plot", {}) == {}
    rt = {"readout_q": 900.0, "readout_q_unit": "m³/h"}
    v2 = settings_codec.encode("explore_plot", dict(rt))
    assert v2["readout_q"]["value"] == 900.0
    assert "readout_q_unit" not in v2
    assert settings_codec.decode("explore_plot", v2) == rt


@pytest.fixture(scope="module")
def qapp():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    pytest.importorskip("PySide6", reason="PySide6 not installed; GUI tests skipped")
    from PySide6.QtWidgets import QApplication

    yield QApplication.instance() or QApplication([])


def test_dialog_builds_without_writing_the_readout_setting(qapp, graph):
    pytest.importorskip("pyqtgraph", reason="pyqtgraph not installed")
    node = graph.node_by_id("explore")
    dlg = node.create_dialog(None, lambda: None)
    assert dlg is not None
    assert "readout_q" not in node.settings  # building never writes the setting
    dlg.close()
