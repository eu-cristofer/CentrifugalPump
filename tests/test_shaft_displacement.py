"""API 610 shaft peak-to-peak displacement limits by edition and pump family."""

import pytest

from pump import Q_
from pump.acceptance import AcceptanceCriteria
from pump.vibration import ShaftDisplacementRule


def _rule(key):
    return AcceptanceCriteria.load(key).vibration.shaft


def _limit(key, pump_type, rpm):
    result = _rule(key).limit(pump_type, Q_(rpm, "rpm"))
    return result["limit"].to("micrometer").magnitude


@pytest.mark.parametrize(
    "key, pump_type, rpm, expected",
    [
        ("api610:12", "OH2", 2980, 42.0),
        ("api610:12", "OH2", 1480, 50.0),  # 59 before the 50 µm cap
        ("api610:12", "OH6", 10301, 22.0),
        ("api610:12", "VS6", 1780, 59.0),
        ("api610:11", "BB2", 2980, 42.0),
        ("api610:8", "VS6", 1780, 60.0),  # 8th Table 2-6: 6.5e6
        ("api610:8", "BB1", 2980, 42.0),
    ],
)
def test_worked_values(key, pump_type, rpm, expected):
    assert _limit(key, pump_type, rpm) == expected


def test_vs_cap():
    assert _limit("api610:12", "VS1", 300) == 100.0


def test_basis_names_table_and_cap():
    rule = _rule("api610:12")
    assert rule.limit("VS6", Q_(1780, "rpm"))["basis"] == (
        "Table 9 / 2-6 shaft (VS), 1780 r/min"
    )
    assert rule.limit("OH2", Q_(2980, "rpm"))["basis"] == (
        "Table 8 / 2-5 shaft (OH, BB), 2980 r/min"
    )
    capped = rule.limit("OH2", Q_(1480, "rpm"))
    assert capped["basis"].endswith(", capped at 50 µm")


def test_no_pump_type_uses_oh_bb():
    assert _limit("api610:12", None, 2980) == 42.0


def test_missing_or_bad_speed_gives_none():
    rule = _rule("api610:12")
    assert rule.limit("OH2", None) is None
    assert rule.limit("OH2") is None
    assert rule.limit("OH2", Q_(0, "rpm")) is None
    assert rule.limit("OH2", Q_(-100, "rpm")) is None


@pytest.mark.parametrize("key", ["api610:8", "api610:10", "api610:11", "api610:12"])
def test_every_edition_has_a_shaft_rule(key):
    rule = _rule(key)
    assert isinstance(rule, ShaftDisplacementRule)
    assert rule.oh_bb_k == 5.2e6
    assert rule.oh_bb_cap.to("micrometer").magnitude == 50.0
    assert rule.vs_cap.to("micrometer").magnitude == 100.0
    assert rule.source


def test_vs_coefficient_by_edition():
    assert _rule("api610:8").vs_k == 6.5e6
    for key in ("api610:10", "api610:11", "api610:12"):
        assert _rule(key).vs_k == 6.2e6


def test_tenth_edition_shaft_limits_are_unverified():
    tenth = AcceptanceCriteria.load("api610:10")
    assert "shaft vibration limits" in tenth.unverified
    assert not tenth.vibration.shaft.verified
    for key in ("api610:8", "api610:11", "api610:12"):
        crit = AcceptanceCriteria.load(key)
        assert "shaft vibration limits" not in crit.unverified
        assert crit.vibration.shaft.verified
    # the shaft part never makes the performance verdict provisional
    assert "shaft vibration limits" not in tenth.performance_unverified


def test_client_overlay_keeps_the_shaft_rule():
    crit = AcceptanceCriteria.load("api610:12", client="n553")
    assert crit.vibration.shaft is not None
    assert crit.vibration.shaft.verified


def test_from_table_absent_is_none():
    assert ShaftDisplacementRule.from_table(None) is None
    assert ShaftDisplacementRule.from_table({}) is None


def test_housing_limits_unchanged():
    vib = AcceptanceCriteria.load("api610:12").vibration
    assert vib.limits("OH2")["overall"].to("mm/s").magnitude == 3.0
    assert vib.limits("OH2")["filtered"].to("mm/s").magnitude == 2.0
    assert vib.limits("VS1")["overall"].to("mm/s").magnitude == 5.0
    assert vib.high_speed is not None
