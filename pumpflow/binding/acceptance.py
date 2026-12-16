"""
pumpflow.binding.acceptance

Acceptance criteria and the Compliance, NPSH and mechanical-run verdicts (thin views of pump.acceptance / pump.npsh / pump.mechanical_run).
"""

from __future__ import annotations

from typing import Optional

from pump import Q_, Pressure, Water
from pump.acceptance import AcceptanceCriteria, evaluate_performance

from ..signals import (
    RatedPoint,
    FittedModel,
    ComplianceResult,
    ParameterCheck,
    MechanicalRunSet,
    MechanicalRunResultSignal,
    NPSHSet,
    NPSHResultSignal,
)
from ._common import BindingError


def criteria_for(rated: RatedPoint) -> AcceptanceCriteria:
    """The ``AcceptanceCriteria`` selected by the rated point.

    Falls back to the library default when the stored key / client is unknown
    (e.g. a project saved by a newer version).
    """
    key = getattr(rated, "standard_key", None) or "api610:12"
    client = getattr(rated, "client", None) or None
    try:
        return AcceptanceCriteria.load(key, client)
    except KeyError:
        return AcceptanceCriteria.default()


def criteria_label(criteria: AcceptanceCriteria) -> str:
    """Display label: edition label, plus `` + <client label>`` for an overlay."""
    label = criteria.label
    if criteria.client_label:
        label += " + " + criteria.client_label
    return label


def standard_label(key: str, client: Optional[str] = None) -> str:
    """Display label for an edition key (+ optional client overlay)."""
    try:
        return criteria_label(AcceptanceCriteria.load(key, client or None))
    except KeyError:
        return key


def available_standards() -> list:
    """``[(key, label)]`` of the editions the library offers."""
    return list(AcceptanceCriteria.available())


def available_clients() -> list:
    """``[(client, label)]`` of the client overlays the library offers."""
    return list(AcceptanceCriteria.clients())


def default_tolerances(rated: RatedPoint) -> dict:
    """Criteria-default tolerances exposed as editable fields (UI_SPEC §5.6).

    Both the head and the shut-off band are keyed by the **rated** differential
    head (the same rule as the library checker).
    """
    criteria = criteria_for(rated)
    _, head_plus = criteria.head_tolerance(rated.head)
    _, shutoff_plus = criteria.shutoff_tolerance(rated.head)
    return {
        "head": head_plus,
        "shutoff": shutoff_plus,
        "power": criteria.power_tol_plus,
        "efficiency": criteria.efficiency_tol_minus,
    }


def check_compliance(
    fitted: FittedModel,
    rated: RatedPoint,
    tolerances: Optional[dict] = None,
    reason: str = "",
    shutoff_waiver: str = "",
) -> ComplianceResult:
    """
    Evaluate API 610 deviations & verdict.

    A thin adapter: the verdict is :func:`pump.acceptance.evaluate_performance`
    (the same engine as ``PerformanceChecker``), and this function only turns
    its rows into display floats (m, kW, %, rpm).  Every deviation is
    ``(predicted - rated) / rated``.  ``shutoff_waiver`` is the agreed reason
    shut-off was not tested; it applies only when the shut-off head is
    extrapolated (no test point near zero flow).
    """
    criteria = criteria_for(rated)
    lib_defaults = default_tolerances(rated)
    tol = dict(lib_defaults)
    if tolerances:
        tol.update(tolerances)

    def _differs(a, b) -> bool:
        if a is None or b is None:
            return (a is None) != (b is None)
        return abs(a - b) > 1e-9

    overridden = any(
        _differs(tol[k], lib_defaults[k]) for k in lib_defaults if k in tol
    )
    verdict = evaluate_performance(
        fitted.curve,
        rated.q,
        rated.head,
        criteria,
        rated_power=rated.power,
        rated_efficiency=rated.efficiency,
        rated_shutoff=rated.head_shutoff,
        parallel_operation=bool(rated.parallel_operation),
        rated_speed=rated.speed,
        test_speeds=tuple(getattr(fitted, "test_speeds", ()) or ()),
        tolerances=tol,
        shutoff_waiver=shutoff_waiver,
    )
    verified = bool(criteria.verified)
    so_row = verdict.row("Shutoff Head")
    waived = (
        (shutoff_waiver or "").strip()
        if (so_row is not None and so_row.extrapolated and so_row.status == "info")
        else ""
    )
    display_unit = {
        "Head": "m",
        "Power": "kW",
        "Efficiency": "percent",
        "Shutoff Head": "m",
        "Test speed": "rpm",
    }

    def mag(q, unit):
        return None if q is None else float(q.to(unit).magnitude)

    params = []
    for row in verdict.rows:
        unit = display_unit.get(row.name)
        if unit is None:  # parallel operation: reported through parallel_ok
            continue
        params.append(
            ParameterCheck(
                name=row.name,
                actual=mag(row.rated, unit),
                predicted=mag(row.predicted, unit),
                minimum=mag(row.minimum, unit),
                maximum=mag(row.maximum, unit),
                deviation=row.deviation,
                tolerance=row.tolerance,
                passed=row.status in ("pass", "info"),
                extrapolated=row.extrapolated,
                verified=verified or row.status == "info",
                informational=row.status == "info",
                note=row.note,
                evaluated=row.status != "not evaluated",
            )
        )
    return ComplianceResult(
        pump_tag=fitted.pump_tag,
        parameters=tuple(params),
        overall_pass=verdict.approved,
        tolerances=tol,
        overridden=overridden,
        default_tolerances=dict(lib_defaults),
        override_reason=(reason or "").strip() if overridden else "",
        criteria_label=criteria_label(criteria),
        unverified=criteria.performance_unverified,
        parallel_ok=verdict.parallel_ok,
        not_evaluated=verdict.not_evaluated,
        shutoff_waiver=waived,
    )


def vibration_limits_for(rated: Optional[RatedPoint], fitted=None, stages: int = 1):
    """Bearing-housing vibration limits for the rated pump (``limits`` dict).

    The pump type selects the limit table (OH/BB or VS).  For OH/BB pumps above
    3600 r/min or 300 kW per stage the edition's high-speed rule applies, with
    ``P`` = power at the BEP of the fitted curve, converted to relative density
    1.0, per stage (the figure's definition).  Without a fitted curve the rated
    power, converted to relative density 1.0, is used and the basis says so.
    """
    full = criteria_for(rated) if rated is not None else AcceptanceCriteria.default()
    vib = full.vibration
    if not vib.configured:
        return None
    pump_type = getattr(rated, "pump_type", None) if rated is not None else None
    speed = getattr(rated, "speed", None) if rated is not None else None
    power = None
    note = ""
    stages = max(int(stages or 1), 1)
    if fitted is not None:
        try:
            curve = fitted.curve
            q_bep = curve.bep()[0]
            rho = curve.fluid.density.to("kg/m**3").magnitude
            power = curve.predict_breaking_power(q_bep) * (1000.0 / rho) / stages
            note = "P at BEP, SG 1.0"
        except Exception:
            power = None
    if (
        power is None
        and rated is not None
        and getattr(rated, "power", None) is not None
    ):
        power = rated.power / max(rated.density_rel, 1e-9) / stages
        note = "P = rated power at SG 1.0 (no fitted curve)"
    lim = vib.limits(pump_type, speed, power)
    if note and "high-speed" in lim["basis"]:
        lim["basis"] += f" ({note})"
    return lim


def check_mechanical_run(
    run_set: MechanicalRunSet,
    rated: Optional[RatedPoint] = None,
    overrides: Optional[dict] = None,
    fitted=None,
    display_units: Optional[dict] = None,
) -> MechanicalRunResultSignal:
    """Check a mechanical-run log against the acceptance criteria.

    The criteria come from ``criteria_for(rated).mechanical_run`` when a rated
    point is wired, else from the library default.  ``overrides`` (user-entered
    limits, all Quantities) are merged on top::

        {"min_duration": Q_, "role_max": {role: Q_},
         "stabilisation": {role: (delta Q_, window Q_)}}

    (a ``{"delta": Q_, "window": Q_}`` dict is accepted instead of the tuple).
    Any override marks the criteria as unverified.  ``fitted`` (the pump's
    fitted curve) gives the BEP power used by the 11th/12th-edition high-speed
    vibration rule; without it the rated power is used.  The Rated Point speed
    and pump type select the API 610 shaft-displacement limit for
    ``shaft_displacement`` channels (an unverified edition limit makes the
    criteria unverified); an override still wins.  ``display_units``
    (``{role: Pint unit}``) only changes the units of the trend plot, never
    the verdict.
    """
    from pump.mechanical_run import (
        MechanicalRunChecker,
        MechanicalRunCriteria,
        plot_mechanical_run,
    )

    full = criteria_for(rated) if rated is not None else AcceptanceCriteria.default()
    base = full.mechanical_run
    label = criteria_label(full)
    ov = overrides or {}

    min_duration = ov.get("min_duration")
    if min_duration is None:
        min_duration = base.min_duration
    role_max = dict(base.role_max or {})
    # The pump type selects the vibration limits of its family (API 610
    # Table 8 / 2-5 for OH and BB, Table 9 / 2-6 for VS).
    pump_type = getattr(rated, "pump_type", None) if rated is not None else None
    lim = vibration_limits_for(rated, fitted) if pump_type else None
    if lim is not None:
        if lim["overall"] is not None:
            role_max["vibration_unfiltered"] = lim["overall"]
        if lim["filtered"] is not None:
            role_max["vibration_filtered"] = lim["filtered"]
    # Shaft displacement (proximity probes): the Rated Point speed and pump type
    # (none = OH/BB) select the edition limit; without a speed the channel stays
    # information only.  A witness override below still wins.
    shaft = getattr(full.vibration, "shaft", None)
    speed = getattr(rated, "speed", None) if rated is not None else None
    shaft_lim = None
    if shaft is not None and speed is not None:
        shaft_lim = shaft.limit(pump_type, speed)
    if shaft_lim:
        role_max["shaft_displacement"] = shaft_lim["limit"]
    role_max.update(ov.get("role_max") or {})
    stabilisation = dict(base.stabilisation or {})
    for role, spec in (ov.get("stabilisation") or {}).items():
        if isinstance(spec, dict):
            spec = (spec["delta"], spec["window"])
        # A witness override is a requirement on the temperature itself.
        stabilisation[role] = (spec[0], spec[1])

    overridden = bool(
        ov.get("min_duration") is not None
        or ov.get("role_max")
        or ov.get("stabilisation")
    )
    source = getattr(base, "source", "") or ""
    if shaft_lim:
        shaft_src = f"shaft displacement: {shaft_lim['basis']}"
        source = (source + " | " if source else "") + shaft_src
    if overridden:
        source = (source + " | " if source else "") + "user overrides in the node"
    verified = not overridden and bool(getattr(base, "verified", False))
    if shaft_lim and not getattr(shaft, "verified", False):
        verified = False
    criteria = MechanicalRunCriteria(
        min_duration=min_duration,
        role_max=role_max,
        stabilisation=stabilisation,
        source=source,
        verified=verified,
        temperature=dict(getattr(base, "temperature", None) or {}),
    )
    result = MechanicalRunChecker(run_set.log, criteria).check()
    return MechanicalRunResultSignal(
        pump_tag=run_set.pump_tag,
        result=result,
        criteria_label=label,
        plot_png=plot_mechanical_run(run_set.log, criteria, display_units),
    )


def npsha_from_suction(
    p_suction: Pressure,
    temperature: Q_,
    q: Q_,
    suction_id: Optional[Q_] = None,
    z_suction: Optional[Q_] = None,
) -> Q_:
    """NPSHa (metres) of water at ``temperature`` from the suction conditions.

    Thin adapter over ``pump.npsh.npsh_available`` (water density and vapour
    pressure come from ``pump.Water``).  ``suction_id`` adds the velocity head
    (omit for none); ``z_suction`` is the suction gauge elevation (default 0 m).
    """
    from pump.npsh import npsh_available

    return npsh_available(
        p_suction,
        Water(temperature),
        q,
        suction_id=suction_id,
        z_suction=z_suction if z_suction is not None else Q_(0.0, "m"),
    )


def check_npsh_set(
    npsh_set: NPSHSet,
    rated: Optional[RatedPoint] = None,
    overrides: Optional[dict] = None,
) -> NPSHResultSignal:
    """Judge a pump's NPSH margin: NPSHa against the NPSHr curve at rated Q.

    The criteria come from ``criteria_for(rated).npsh`` when a rated point is
    wired, else from the library default (seeded as *not configured*, so the
    verdict is ``info``).  ``overrides`` (user-entered) are merged on top::

        {"min_ratio": float | None, "min_margin": Q_ | None}

    Any override marks the criteria as unverified.  NPSHa is the set's own
    value, else ``rated.npsha`` (when positive); NPSHr is the fitted curve at
    ``rated.q`` (or the largest data capacity without a rated point).
    """
    from pump.npsh import NPSHCriteria, NPSHrCurve, check_npsh, plot_npsh

    pts = [(q, n) for q, n in npsh_set.points if q is not None and n is not None]
    if len(pts) < 2:
        raise BindingError("At least 2 NPSHr points (Q, NPSHr) are required.")
    pts.sort(key=lambda p: float(p[0].to("m**3/h").magnitude))
    curve = NPSHrCurve(
        q=tuple(p[0] for p in pts),
        npshr=tuple(p[1] for p in pts),
        degree=int(npsh_set.degree),
    )
    q_eval = rated.q if rated is not None else curve.q[-1]
    npshr = curve.at_rated(q_eval)

    npsha = npsh_set.npsha
    if npsha is None or not float(npsha.to("m").magnitude) > 0:
        rated_npsha = getattr(rated, "npsha", None) if rated is not None else None
        if rated_npsha is not None and float(rated_npsha.to("m").magnitude) > 0:
            npsha = rated_npsha
        else:
            raise BindingError(
                "NPSHa is not set (enter it, use the calculator, or set it on "
                "the rated point)."
            )

    full = criteria_for(rated) if rated is not None else AcceptanceCriteria.default()
    base = getattr(full, "npsh", None) or NPSHCriteria()
    label = criteria_label(full)
    ov = overrides or {}

    min_ratio = ov.get("min_ratio")
    if min_ratio is None:
        min_ratio = base.min_ratio
    min_margin = ov.get("min_margin")
    if min_margin is None:
        min_margin = base.min_margin
    overridden = ov.get("min_ratio") is not None or ov.get("min_margin") is not None
    source = getattr(base, "source", "") or ""
    if overridden:
        source = (source + " | " if source else "") + "user overrides in the node"
    criteria = NPSHCriteria(
        min_ratio=min_ratio,
        min_margin=min_margin,
        npshr_tol_plus=getattr(base, "npshr_tol_plus", None),
        source=source,
        verified=False if overridden else bool(getattr(base, "verified", False)),
    )
    result = check_npsh(npsha, npshr, criteria, npshr_quoted=npsh_set.npshr_quoted)
    try:
        plot = plot_npsh(curve, npsha, rated.q if rated is not None else None)
    except Exception:
        plot = None
    return NPSHResultSignal(
        pump_tag=npsh_set.pump_tag,
        result=result,
        curve=curve,
        plot_png=plot,
        criteria_label=label,
    )
