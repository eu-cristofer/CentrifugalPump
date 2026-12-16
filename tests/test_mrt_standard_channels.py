"""
MRT Log standard channels (Qt-free): the lubrication system and the optional
groups choose known columns, as the Test Points table does; custom channels
and entered readings are never lost.
"""

from pumpflow.nodes.mechanical_run import (
    apply_standard_channels,
    build_log,
    standard_channels,
)


def _names(cols):
    return [c["name"] for c in cols]


def test_each_lubrication_brings_the_channels_its_rules_need():
    assert _names(standard_channels("pressurized")) == [
        "Flow", "Oil inlet", "Oil outlet DE", "Oil outlet NDE",
    ]
    assert _names(standard_channels("ring_oil")) == ["Flow", "Oil sump", "Ambient"]
    assert _names(standard_channels("oil_mist")) == [
        "Flow", "Housing DE", "Housing NDE", "Ambient",
    ]
    assert _names(standard_channels(None)) == ["Flow"]


def test_vibration_follows_the_pump_type_locations():
    oh6 = standard_channels(None, ("vibration",), "OH6")
    assert [(c["name"], c["role"]) for c in oh6[1:]] == [
        ("Gearbox overall", "vibration_unfiltered"),
        ("Gearbox filt.", "vibration_filtered"),
    ]
    bb = standard_channels(None, ("vibration",), "BB1")
    assert [c["location"] for c in bb[1:]] == ["DE", "DE", "NDE", "NDE"]


def test_apply_adopts_a_custom_channel_with_the_same_name_and_keeps_its_unit():
    settings = {
        "lubrication": "ring_oil",
        "columns": [
            {"name": "Flow", "dimension": "capacity", "unit": "gal/min", "role": "flow"},
            {"name": "Seal", "dimension": "pressure", "unit": "psi", "role": "seal_pressure"},
        ],
        "rows": [{"time": "06:00", "values": {"Flow": 43.5, "Seal": 69.0}}],
    }
    cols = apply_standard_channels(settings)
    assert _names(cols) == ["Flow", "Oil sump", "Ambient", "Seal"]
    flow = cols[0]
    assert flow["key"] == "flow" and flow["unit"] == "gal/min"
    assert "key" not in cols[-1]  # custom channel untouched, after the standard ones


def test_unwanted_standard_channel_is_dropped_unless_it_holds_readings():
    settings = {"lubrication": "pressurized", "columns": [], "rows": []}
    settings["columns"] = apply_standard_channels(settings)
    settings["rows"] = [{"time": "06:00", "values": {"Oil outlet DE": 60.0}}]
    settings["lubrication"] = "ring_oil"
    names = _names(apply_standard_channels(settings))
    assert "Oil outlet DE" in names  # has a reading: kept
    assert "Oil inlet" not in names and "Oil outlet NDE" not in names
    assert "Oil sump" in names


def test_build_log_carries_lubrication_and_locations():
    settings = {"lubrication": "pressurized", "rows": [
        {"time": "06:00", "values": {}}, {"time": "06:15", "values": {}},
    ]}
    settings["columns"] = apply_standard_channels(settings)
    log = build_log(settings)
    assert log.lubrication == "pressurized"
    assert {c.name: c.location for c in log.channels}["Oil outlet NDE"] == "NDE"
    assert build_log({"lubrication": "bogus", "columns": [], "rows": []}).lubrication is None


# --------------------------------------------------------------------------- #
# Web boundary and report rows
# --------------------------------------------------------------------------- #
def test_webapi_offers_lubrication_groups_and_the_desktop_channel_rule():
    import json

    from pumpflow import webapi

    opts = webapi.mrt_options()
    assert ["pressurized", "Pressurized (forced-feed)"] in opts["lubrication"]
    assert [g for g, _ in opts["channel_groups"]][0] == "vibration"
    assert opts["role_dimensions"]["oil_outlet_temperature"] == "temperature"
    cols = webapi.mrt_standard_channels(
        {"lubrication": "pressurized", "channel_groups": ["vibration"], "columns": [],
         "rows": []},
        "OH6",
    )
    assert [c["name"] for c in cols][:3] == ["Flow", "Gearbox overall", "Gearbox filt."]
    json.dumps(cols, allow_nan=False)


def _pressurized_doc(lubrication="pressurized"):
    """A minimal graph: an MRT Log (pressurized oil) into an MRT Check."""
    from pumpflow import webapi

    log = webapi.default_settings("mechanical_run")
    runtime = webapi.decode_settings("mechanical_run", log)
    runtime["lubrication"] = lubrication
    runtime["columns"] = apply_standard_channels(
        {**runtime, "columns": [], "channel_groups": ["vibration"]}, "OH6"
    )
    names = [c["name"] for c in runtime["columns"]]
    times = [f"{6 + i // 4:02d}:{15 * (i % 4):02d}" for i in range(17)]
    values = {"Flow": 10.0, "Gearbox overall": 1.5, "Gearbox filt.": 1.0,
              "Oil inlet": 40.0, "Oil outlet DE": 62.0, "Oil outlet NDE": 66.0}
    runtime["rows"] = [
        {"time": t, "values": {n: values.get(n) for n in names}} for t in times
    ]
    return {
        "nodes": [
            {"id": "log", "kind": "mechanical_run", "x": 0, "y": 0,
             "settings": webapi.encode_settings("mechanical_run", runtime)},
            {"id": "chk", "kind": "mechanical_run_check", "x": 300, "y": 0,
             "settings": webapi.default_settings("mechanical_run_check")},
        ],
        "edges": [{"src_node": "log", "src_port": "MechanicalRunSet",
                   "dst_node": "chk", "dst_port": "MechanicalRunSet"}],
    }


def test_mrt_check_view_lists_the_rules():
    from pumpflow import webapi

    out = webapi.evaluate(_pressurized_doc())
    view = out["nodes"]["chk"]["view"]
    assert view["lubrication"] == "pressurized"
    rise = next(r for r in view["rules"] if r["key"] == "oil_rise_max")
    assert rise["status"] == "pass" and rise["value"]["value"] == 26.0
    assert out["nodes"]["log"]["status"].endswith("pressurized (forced-feed)")


def test_report_table_carries_the_rule_rows_and_notes():
    from pump import Q_
    from pump.mechanical_run import RuleResult
    from pump.utilities.report import mechanical_run_notes, mechanical_run_table

    class R:
        channels = ()
        lubrication = "ring_oil"
        source = ""
        verified = True
        rules = (
            RuleResult("sump_rise_max", "Oil sump rise above ambient", None,
                       Q_(40, "delta_degC"), "not evaluated",
                       "needs oil sump and ambient temperature channels"),
        )

    _header, rows = mechanical_run_table(str, R())
    assert rows == [["Oil sump rise above ambient", "Δ°C", "-", "-", "≤ 40", "NOT EVALUATED"]]
    notes = mechanical_run_notes(str, R())
    assert notes[0] == "Bearing lubrication: Ring-oil / splash."
    assert notes[1].startswith("Oil sump rise above ambient: needs oil sump")


def test_shaft_displacement_group_adds_x_y_probes_per_bearing_in_micrometres():
    cols = standard_channels(None, ("shaft_displacement",))
    assert [(c["name"], c["location"]) for c in cols[1:]] == [
        ("Shaft DE X", "DE"),
        ("Shaft DE Y", "DE"),
        ("Shaft NDE X", "NDE"),
        ("Shaft NDE Y", "NDE"),
    ]
    assert {(c["role"], c["dimension"], c["unit"]) for c in cols[1:]} == {
        ("shaft_displacement", "vibration_displacement", "µm")
    }
    # after vibration velocity, before the temperatures
    names = _names(
        standard_channels("ring_oil", ("vibration", "shaft_displacement"), "OH2")
    )
    assert names.index("Shaft NDE Y") < names.index("Oil sump")
    assert names.index("Shaft DE X") > max(
        i for i, n in enumerate(names) if n.endswith(("overall", "filt."))
    )


def test_shaft_displacement_without_a_limit_is_information_only():
    import pytest

    from pump import Q_
    from pump.mechanical_run import (
        Channel,
        MechanicalRunChecker,
        MechanicalRunCriteria,
        MechanicalRunLog,
        RunReading,
    )
    from pumpflow import units

    # 1 mil = 0.001 in = 25.4 µm
    assert units.to_standard(1.0, "vibration_displacement", "mil") == pytest.approx(25.4)
    log = MechanicalRunLog(
        channels=(Channel("Shaft DE X", "shaft_displacement"),),
        readings=tuple(
            RunReading(t, {"Shaft DE X": Q_(v, "micrometer")})
            for t, v in (("10:00", 30.0), ("10:30", 34.0))
        ),
    )
    free = MechanicalRunChecker(log, MechanicalRunCriteria()).check().channels[0]
    assert free.status == "info" and free.limit is None
    limited = (
        MechanicalRunChecker(
            log,
            MechanicalRunCriteria(role_max={"shaft_displacement": Q_(1.2, "thou")}),
        )
        .check()
        .channels[0]
    )
    assert limited.status == "fail"  # 34 µm > 1.2 mil = 30.48 µm


# ------------------------------------------- edition limit from the Rated Point
def _shaft_run(peak, name="Shaft DE X"):
    from pump import Q_
    from pump.mechanical_run import Channel, MechanicalRunLog, RunReading
    from pumpflow.signals import MechanicalRunSet

    log = MechanicalRunLog(
        channels=(Channel(name, "shaft_displacement", "DE"),),
        readings=tuple(
            RunReading(t, {name: Q_(v, "micrometer")})
            for t, v in (("10:00", peak - 5.0), ("10:30", peak))
        ),
    )
    return MechanicalRunSet(pump_tag="P-1", log=log)


def _rated(key="api610:12", speed=2980.0, pump_type="OH2"):
    from pump import Q_
    from pumpflow.signals import RatedPoint

    return RatedPoint(
        tag="P-1",
        standard="API 610",
        q=Q_(100.0, "m**3/h"),
        head=Q_(50.0, "m"),
        speed=Q_(speed, "rpm"),
        power=Q_(20.0, "kW"),
        standard_key=key,
        pump_type=pump_type,
    )


def _shaft(sig):
    return next(c for c in sig.result.channels if c.role == "shaft_displacement")


def _um(q):
    return q.to("micrometer").magnitude


def test_shaft_limit_comes_from_the_rated_point_speed_and_edition():
    from pumpflow.binding import check_mechanical_run

    bad = check_mechanical_run(_shaft_run(45.0), _rated())
    assert _um(_shaft(bad).limit) == 42.0  # API 610 12th Table 8 at 2980 r/min
    assert _shaft(bad).status == "fail" and bad.result.passed is False
    assert "shaft displacement: Table 8" in bad.result.source
    assert _shaft(check_mechanical_run(_shaft_run(40.0), _rated())).status == "pass"


def test_shaft_limit_follows_the_pump_family_and_none_means_oh_bb():
    from pumpflow.binding import check_mechanical_run

    run = _shaft_run(40.0)
    assert _um(_shaft(check_mechanical_run(run, _rated(pump_type=None))).limit) == 42
    vs = check_mechanical_run(run, _rated(speed=1780.0, pump_type="VS6"))
    assert _um(_shaft(vs).limit) == 59.0
    eighth = check_mechanical_run(run, _rated("api610:8", 1780.0, "VS6"))
    assert _um(_shaft(eighth).limit) == 60.0


def test_shaft_override_replaces_the_edition_limit_and_is_provisional():
    from pump import Q_
    from pumpflow.binding import check_mechanical_run

    sig = check_mechanical_run(
        _shaft_run(45.0),
        _rated(),
        overrides={"role_max": {"shaft_displacement": Q_(60, "micrometer")}},
    )
    assert _um(_shaft(sig).limit) == 60.0 and _shaft(sig).status == "pass"
    assert sig.result.verified is False


def test_shaft_channel_is_information_only_without_a_rated_speed():
    from pumpflow.binding import check_mechanical_run

    no_rated = _shaft(check_mechanical_run(_shaft_run(45.0), None))
    assert no_rated.status == "info" and no_rated.limit is None
    rated = _rated(speed=0.0, pump_type=None)
    zero = _shaft(check_mechanical_run(_shaft_run(45.0), rated))
    assert zero.status == "info" and zero.limit is None


def _verified_mrt_tables(monkeypatch):
    """Mark the edition's mechanical-run table verified, so only the shaft
    limit can make the criteria provisional."""
    import dataclasses

    from pumpflow.binding import acceptance as binding

    real = binding.criteria_for

    def criteria_for(rated, *args, **kwargs):
        full = real(rated, *args, **kwargs)
        mrt = dataclasses.replace(full.mechanical_run, verified=True)
        return dataclasses.replace(full, mechanical_run=mrt)

    monkeypatch.setattr(binding, "criteria_for", criteria_for)


def test_a_verified_shaft_limit_keeps_the_criteria_verified(monkeypatch):
    from pumpflow.binding import check_mechanical_run

    _verified_mrt_tables(monkeypatch)
    sig = check_mechanical_run(_shaft_run(40.0), _rated())
    assert _shaft(sig).limit is not None and sig.result.verified is True


def test_unverified_shaft_limit_of_the_10th_edition_is_provisional(monkeypatch):
    from pumpflow.binding import check_mechanical_run

    _verified_mrt_tables(monkeypatch)
    sig = check_mechanical_run(_shaft_run(40.0), _rated(key="api610:10"))
    assert _shaft(sig).limit is not None
    assert sig.result.verified is False
    # without a speed no shaft limit applies, so it does not count
    free = check_mechanical_run(
        _shaft_run(40.0), _rated(key="api610:10", speed=0.0, pump_type=None)
    )
    assert _shaft(free).limit is None and free.result.verified is True
