"""Compliance "Rated | Test" labels, the client NPSH limit line and the MRT Check
optional output units (display only: verdicts never move)."""

import json
from pathlib import Path

import pytest

from pump import Q_
from pump.npsh import NPSHCriteria, max_allowed_npshr
from pumpflow import settings_codec, webapi
from pumpflow.persistence import read_json

ROOT = Path(__file__).resolve().parent.parent
P9001A = ROOT / "examples" / "user" / "P-9001A_MRT_reference.pumpflow"


@pytest.fixture(scope="module")
def doc_a():
    return read_json(str(P9001A))


@pytest.fixture(scope="module")
def result_a(doc_a):
    return webapi.evaluate(doc_a)


def _web_edit(doc, node_id, patch):
    doc = json.loads(json.dumps(doc))
    node = next(n for n in doc["nodes"] if n["id"] == node_id)
    rt = webapi.decode_settings(node["kind"], node["settings"])
    patch(rt)
    node["settings"] = webapi.encode_settings(node["kind"], rt)
    return doc, webapi.evaluate(doc)["nodes"]


# ----------------------------------------------------------- Compliance labels
def test_compliance_headers_read_rated_and_test():
    from pumpflow.nodes.compliance import _HEADERS

    assert _HEADERS[1:3] == ["Rated", "Test"]
    assert "Actual" not in _HEADERS and "Predicted" not in _HEADERS


# ------------------------------------------------------- client NPSH limit line
@pytest.mark.parametrize(
    "crit, npsha, value, rule",
    [
        (NPSHCriteria(min_margin=Q_(0.8, "m")), 2.4, 1.6, "margin"),
        (NPSHCriteria(min_ratio=1.15), 2.4, 2.4 / 1.15, "ratio"),
        # both set: the lower ceiling governs
        (NPSHCriteria(min_ratio=1.15, min_margin=Q_(0.8, "m")), 2.4, 1.6, "margin"),
        (
            NPSHCriteria(min_ratio=1.15, min_margin=Q_(0.8, "m")),
            9.0,
            9.0 / 1.15,
            "ratio",
        ),
    ],
)
def test_max_allowed_npshr(crit, npsha, value, rule):
    lim = max_allowed_npshr(Q_(npsha, "m"), crit)
    assert lim["value"].to("m").magnitude == pytest.approx(value)
    assert lim["rule"] == rule


def test_no_limit_without_a_margin_rule():
    # API 610 alone: only the quoted-NPSHr tolerance, no margin rule.
    assert max_allowed_npshr(Q_(2.4, "m"), NPSHCriteria(npshr_tol_plus=0.0)) is None
    assert max_allowed_npshr(Q_(2.4, "m"), None) is None


def test_client_limit_label_on_the_desktop_plot():
    from pump.npsh import check_npsh
    from pumpflow.nodes.plotting import client_limit_label

    res = check_npsh(Q_(2.4, "m"), Q_(1.1, "m"), NPSHCriteria(min_margin=Q_(0.8, "m")))
    value, label = client_limit_label(res)
    assert value == pytest.approx(1.6)
    assert label.startswith("Client limit 1") and "NPSHa − 0.8 m" in label
    assert client_limit_label(check_npsh(Q_(2.4, "m"), Q_(1.1, "m"))) is None


def test_views_carry_the_client_limit(result_a):
    for v in (
        result_a["nodes"]["npsh_a"]["view"],
        result_a["nodes"]["plot_a"]["view"]["npsh"],
    ):
        assert v["client_limit"] == pytest.approx(v["npsha"] - 0.8)
        assert v["client_limit_rule"] == "margin"
        assert v["client_limit_param"] == pytest.approx(0.8)


# ------------------------------------------------------ MRT Check output units
def test_to_display_converts_absolute_and_delta_temperatures():
    from pumpflow.nodes.mechanical_run_check import to_display

    du = {"temperature": "°F"}
    assert to_display(Q_(50, "degC"), "temperature", du).magnitude == pytest.approx(122)
    # a 2 °C rise is a 3.6 °F rise, not 35.6 °F
    assert to_display(
        Q_(2, "delta_degC"), "temperature", du
    ).magnitude == pytest.approx(3.6)
    assert to_display(Q_(50, "degC"), "temperature", {}).magnitude == 50
    assert to_display(None, "temperature", du) is None


def test_display_units_round_trip_and_omitted_when_unset():
    rt = {
        "overrides": {"min_duration": None, "role_max": {}, "stabilisation": {}},
        "display_units": {"temperature": "°F", "vibration_velocity": "in/s"},
    }
    back = settings_codec.decode(
        "mechanical_run_check", settings_codec.encode("mechanical_run_check", rt)
    )
    assert back["display_units"] == rt["display_units"]
    for empty in ({}, None):
        rt2 = {**rt, "display_units": empty}
        assert "display_units" not in settings_codec.encode("mechanical_run_check", rt2)


def test_mrt_check_display_units_convert_tables_not_the_verdict(doc_a, result_a):
    before = result_a["nodes"]["mrt_a_check"]

    def pick(rt):
        rt["display_units"] = {"vibration_velocity": "in/s", "temperature": "°F"}

    doc2, nodes = _web_edit(doc_a, "mrt_a_check", pick)
    after = nodes["mrt_a_check"]
    stored = next(n for n in doc2["nodes"] if n["id"] == "mrt_a_check")["settings"]
    assert "display_units" in stored

    v0, v1 = before["view"], after["view"]
    assert json.loads(json.dumps(v1, allow_nan=False)) == v1
    assert v1["verdict"] == v0["verdict"] and after["status"] == before["status"]
    assert [r["status"] for r in v1["rows"]] == [r["status"] for r in v0["rows"]]
    assert v1["display_units"] == {"vibration_velocity": "in/s", "temperature": "°F"}
    assert "vibration_velocity" in v1["display_dimensions"]

    vib = next(
        (a, b)
        for a, b in zip(v0["rows"], v1["rows"])
        if a["role"].startswith("vibration") and a["max"] is not None
    )
    assert vib[1]["unit"] == "in/s"
    mm_s = Q_(vib[0]["max"]["value"], vib[0]["max"]["unit"]).to("mm/s").magnitude
    assert vib[1]["max"]["value"] * 25.4 == pytest.approx(mm_s, rel=1e-6)
    # other dimensions keep the log's own unit
    other = [b for b in v1["rows"] if b["role"] == "differential_pressure"]
    assert all(b["unit"] == "psi" for b in other)
