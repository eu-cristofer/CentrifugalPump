"""
nodes.explore_plot — Performance Explorer

An *interactive* exploratory chart (pyqtgraph) — three vertically stacked,
X-linked plots Q×H / Q×P / Q×η with live pan/zoom, a mouse crosshair readout and
a legend.  Unlike the static :mod:`~pumpflow.nodes.performance_plot` (a matplotlib
PNG for the report), this node is for *exploration*: drop points, wire a couple of
branches, and poke at the curves.

It re-implements **no** physics — measured rows are reduced to Q/H/η via the
existing :mod:`pumpflow.binding` helpers, and fitted curves are merely *sampled*
(``np.polyval`` / spline ``sample``) for drawing.  Signal Quantities are
converted to plain floats at the drawing edge only.  Plotted data stays in
canonical units (m³/h, m, kW, %); the axes merely *display* the active preset's
units through a linear tick scale.

Inputs (all optional, all fan-in):
  - ``Points``         — :class:`PointSample` overlays (Point nodes)
  - ``TestPointSet``   — measured scatter
  - ``CorrectedCurve`` — speed/affinity-corrected points (triangle scatter)
  - ``FittedModel``    — fitted polynomial (+ spline) curve overlays
  - ``RatedPoint``     — rated-capacity crosshair marker

The plotted data and the readout come from the Qt-free module functions
:func:`explorer_layers`, :func:`explorer_readout` and :func:`readout_default_q`,
which the desktop dialog and the browser (``pumpflow.webapi``) both use.

Setting (optional, omitted on disk when unset):
  - ``readout_q`` (+ ``readout_q_unit`` label): the readout flow, a capacity.
"""

from __future__ import annotations

from typing import Dict, List, Optional

import numpy as np

from pump.design import color as token_color

from ..numfmt import num as _nf
from .. import units
from ..binding import row_efficiency, row_head
from .base import BaseNode, PortSpec

# A small, colour-blind-friendly cycle keyed per dataset/branch.
_PALETTE = [
    token_color(n)
    for n in (
        "chart-head",
        "chart-power",
        "chart-efficiency",
        "chart-series-4",
        "chart-series-5",
        "chart-series-6",
    )
]


def _mag(q, unit):
    """Magnitude of an optional Quantity in ``unit`` (``None`` stays ``None``)."""
    return None if q is None else float(q.to(unit).magnitude)


def _rel_delta(value, ref) -> str:
    """``(value - ref) / ref`` as a signed percent string; ``—`` when undefined."""
    if value is None or ref is None or ref == 0:
        return "—"
    return f"{_nf((value - ref) / ref * 100.0, '+.1f')}"


def _axis_scale(dimension: str):
    """``(scale, display_unit)`` mapping canonical axis values to the preset's
    display unit.  All plotted dimensions are linear, so a factor suffices."""
    unit = units.PREFS.default_unit(dimension)
    canon = units.canonical_unit(dimension)
    return units.convert_display(1.0, dimension, canon, unit), unit


# ---------------------------------------------------------------------------
# Qt-free data: one source for the desktop dialog and the browser
# ---------------------------------------------------------------------------
_RESOLUTION = 160


def _fl(v) -> Optional[float]:
    """A plain float, or ``None`` for a missing / non-finite value (never NaN)."""
    if v is None:
        return None
    v = float(v)
    return v if np.isfinite(v) else None


def _fl_list(values) -> List[Optional[float]]:
    return [_fl(v) for v in values]


def _has(coeffs) -> bool:
    return coeffs is not None and len(coeffs) > 0


def _poly_list(coeffs, xs) -> Optional[List[Optional[float]]]:
    return _fl_list(np.polyval(coeffs, xs)) if _has(coeffs) else None


def _model_span(m) -> Optional[tuple]:
    caps = np.asarray(m.curve.fitter.capacities, dtype=float)
    if caps.size == 0:
        return None
    return float(caps.min()), float(caps.max())


def _spans(models) -> List[tuple]:
    return [s for s in (_model_span(m) for m in models) if s is not None]


def _model_label(m) -> str:
    """``<tag> @ <rpm> rpm`` (just the tag when the speed is unknown)."""
    try:
        rpm = float(m.curve.points[0].speed_of_rotation.to("rpm").magnitude)
        return f"{m.pump_tag} @ {_nf(rpm, 'g')} rpm"
    except Exception:
        return m.pump_tag


def _spline_layer(m) -> Optional[dict]:
    """Sampled splines (``q`` of the first available one) or ``None``."""
    out: Dict[str, Optional[List[Optional[float]]]] = {
        "q": None,
        "head": None,
        "power": None,
        "eff": None,
    }
    for key, sp in (
        ("head", m.head_spline),
        ("power", m.power_spline),
        ("eff", m.efficiency_spline),
    ):
        if sp is None:
            continue
        sx, sy = sp.sample(_RESOLUTION)
        if out["q"] is None:
            out["q"] = _fl_list(sx)
        out[key] = _fl_list(sy)
    return None if out["q"] is None else out


def explorer_layers(models, testsets, corrected, points, rated) -> dict:
    """Everything the Explorer plots, as plain float lists in canonical units.

    Units are m³/h, m, kW and %.  A missing value is ``None`` (never NaN), so
    the result is strict-JSON ready.  ``models[i]["index"]`` is the position in
    the wired model list (it picks the colour; a model with no capacities is
    left out).
    """
    out_models = []
    for i, m in enumerate(models):
        span = _model_span(m)
        if span is None:
            continue
        xs = np.linspace(span[0], span[1], _RESOLUTION)
        out_models.append(
            {
                "index": i,
                "label": f"{m.pump_tag} fit",
                "pump_tag": m.pump_tag,
                "poly": {
                    "q": _fl_list(xs),
                    "head": _poly_list(m.head_coeffs, xs),
                    "power": _poly_list(m.power_coeffs, xs),
                    "eff": _poly_list(m.efficiency_coeffs, xs),
                },
                "spline": _spline_layer(m),
            }
        )

    out_tests = []
    for tps in testsets:
        test_rho = getattr(tps, "test_density", None)
        geometry = getattr(tps, "geometry", None)
        q, h, p, e = [], [], [], []
        for r in tps.rows:
            head = row_head(r, test_rho, geometry)
            q.append(_mag(r.q, "m**3/h"))
            h.append(_mag(head, "m"))
            p.append(_mag(r.power, "kW"))
            e.append(_mag(row_efficiency(r, head, test_rho), "percent"))
        out_tests.append(
            {
                "label": f"{tps.pump_tag} data",
                "q": _fl_list(q),
                "head": _fl_list(h),
                "power": _fl_list(p),
                "eff": _fl_list(e),
            }
        )

    out_corr = []
    for cc in corrected:
        rows = [d["corrected"] for d in cc.before_after]
        rpm = _nf(cc.target_speed.to("rpm").magnitude, "g")
        out_corr.append(
            {
                "label": f"{cc.pump_tag} @ {rpm} rpm",
                "q": _fl_list(r["q"] for r in rows),
                "head": _fl_list(r["head"] for r in rows),
                "power": _fl_list(r["power"] for r in rows),
                "eff": _fl_list(r["eff"] for r in rows),
            }
        )

    out_points = [
        {
            "label": pt.label,
            "q": _fl(_mag(pt.q, "m**3/h")),
            "head": _fl(_mag(pt.head, "m")),
            "power": _fl(_mag(pt.power, "kW")),
            "eff": _fl(_mag(pt.efficiency, "percent")),
        }
        for pt in points
    ]

    spans = _spans(models)
    span = [min(s[0] for s in spans), max(s[1] for s in spans)] if spans else None
    return {
        "models": out_models,
        "testsets": out_tests,
        "corrected": out_corr,
        "points": out_points,
        "rated_q": None if rated is None else _fl(_mag(rated.q, "m**3/h")),
        "span": span,
    }


def readout_q_setting(settings) -> Optional[float]:
    """The ``readout_q`` setting in m³/h, or ``None`` when unset."""
    value = (settings or {}).get("readout_q")
    if value is None:
        return None
    label = settings.get("readout_q_unit") or units.canonical_unit("capacity")
    return _fl(units.to_standard(float(value), "capacity", label))


def readout_default_q(models, rated, setting) -> float:
    """Readout flow in m³/h: the setting (m³/h), else the rated flow, else the
    middle of the fitted span."""
    if setting is not None:
        return float(setting)
    if rated is not None:
        return float(rated.q.to("m**3/h").magnitude)
    spans = _spans(models)
    cmin = min((s[0] for s in spans), default=0.0)
    cmax = max((s[1] for s in spans), default=100.0)
    return (cmin + cmax) / 2.0


def explorer_readout(models, q) -> dict:
    """Regression values of every model at ``q`` (m³/h) with Δ against the first.

    ``{"q": float, "rows": [{label, q, head, power, eff, d_head, d_power,
    d_eff}]}``; a Δ is a signed percent string (``—`` for the first model and
    wherever it is undefined).
    """
    q = float(q)

    def at(coeffs):
        return float(np.polyval(coeffs, q)) if _has(coeffs) else None

    rows = []
    ref: tuple = (None, None, None)
    for i, m in enumerate(models):
        head, power, eff = at(m.head_coeffs), at(m.power_coeffs), at(m.efficiency_coeffs)
        if i == 0:
            ref = (head, power, eff)
            deltas = ["—", "—", "—"]
        else:
            deltas = [
                _rel_delta(head, ref[0]),
                _rel_delta(power, ref[1]),
                _rel_delta(eff, ref[2]),
            ]
        rows.append(
            {
                "label": _model_label(m),
                "q": q,
                "head": _fl(head),
                "power": _fl(power),
                "eff": _fl(eff),
                "d_head": deltas[0],
                "d_power": deltas[1],
                "d_eff": deltas[2],
            }
        )
    return {"q": q, "rows": rows}


class ExploreChartNode(BaseNode):
    kind = "explore_plot"
    title = "Performance Explorer"
    glyph = "◉"
    inputs = [
        PortSpec("Points", "PointSample", multi=True),
        PortSpec("TestPointSet", "TestPointSet", multi=True),
        PortSpec("CorrectedCurve", "CorrectedCurve", multi=True),
        PortSpec("FittedModel", "FittedModel", multi=True),
        PortSpec("RatedPoint", "RatedPoint"),
    ]
    outputs = []

    def compute(self, inputs) -> Dict[str, object]:
        self._points = self.all_of(inputs, "Points")
        self._testsets = self.all_of(inputs, "TestPointSet")
        self._corrected = self.all_of(inputs, "CorrectedCurve")
        self._models = self.all_of(inputs, "FittedModel")
        self._rated = self.first(inputs, "RatedPoint")
        n_pts = len(self._points)
        n_scatter = sum(len(t.rows) for t in self._testsets)
        n_corr = sum(len(c.before_after) for c in self._corrected)
        n_curves = len(self._models)
        if not (n_pts or n_scatter or n_corr or n_curves):
            return self.emit_nothing(
                "Wire points, a test set, a corrected curve, or a fitted model", "idle"
            )
        self.status = f"{n_pts} pts · {n_scatter} measured · {n_corr} corrected · {n_curves} curves"
        self.state = "ok"
        return {}

    def port_label(self, name: str) -> str:
        return {
            "Points": "Points",
            "TestPointSet": "Tests",
            "CorrectedCurve": "Corrected",
            "FittedModel": "Models",
            "RatedPoint": "Rated",
        }.get(name, name)

    # -- dialog ------------------------------------------------------------
    def create_dialog(self, parent, on_change):
        from . import ui

        dlg = ui.PropertyDialog(
            parent,
            "Performance Explorer",
            "Interactive Q×H / Q×P / Q×η — pan, zoom and hover. "
            "Measured points, fitted curves and ad-hoc Point markers.",
            width=720,
            maximizable=True,
        )
        banner = ui.Banner()

        try:
            import pyqtgraph as pg
        except ImportError:
            banner.show_message(
                "pyqtgraph is not installed — run  pip install pyqtgraph  to use "
                "the Performance Explorer.",
                "error",
            )
            dlg.add(banner)
            dlg.resize(560, 200)
            return dlg

        on_change()  # ensure caches reflect the latest upstream state

        pg.setConfigOptions(antialias=True, background="w", foreground=token_color("chart-ink"))
        glw = pg.GraphicsLayoutWidget()
        glw.setMinimumHeight(560)

        h_scale, h_unit = _axis_scale("head")
        p_scale, p_unit = _axis_scale("power")
        e_scale, e_unit = _axis_scale("efficiency")
        q_scale, q_unit = _axis_scale("capacity")
        self._q_scale = q_scale

        p_h = glw.addPlot(row=0, col=0)
        p_p = glw.addPlot(row=1, col=0)
        p_e = glw.addPlot(row=2, col=0)
        for ax, ylabel, sc in (
            (p_h, f"Head ({h_unit})", h_scale),
            (p_p, f"Power ({p_unit})", p_scale),
            (p_e, f"Efficiency ({e_unit})", e_scale),
        ):
            ax.showGrid(x=True, y=True, alpha=0.25)
            ax.setLabel("left", ylabel)
            ax.getAxis("left").setScale(sc)
            ax.getAxis("bottom").setScale(q_scale)
            ax.addLegend(offset=(-10, 10), labelTextSize="7pt")
        p_e.setLabel("bottom", f"Capacity  Q ({q_unit})")
        p_p.setXLink(p_h)
        p_e.setXLink(p_h)

        self._plot_all(pg, p_h, p_p, p_e)
        self._add_crosshair(pg, glw, (p_h, p_p, p_e))
        self._align_y_axes(p_h, p_p, p_e)

        # -- export -------------------------------------------------------
        from PySide6.QtWidgets import QHBoxLayout, QPushButton, QWidget, QFileDialog

        toolbar = QWidget()
        tl = QHBoxLayout(toolbar)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.addStretch(1)
        export = QPushButton("Export PNG…")
        export.setObjectName("ToolButton")

        def do_export():
            from pyqtgraph.exporters import ImageExporter

            path, _ = QFileDialog.getSaveFileName(
                dlg, "Export chart PNG", "performance_explorer.png", "PNG (*.png)"
            )
            if path:
                exporter = ImageExporter(glw.scene())
                exporter.export(path)

        export.clicked.connect(do_export)
        tl.addWidget(export)

        dlg.add(toolbar)
        dlg.add(glw)
        dlg.add(self._build_readout(pg, dlg, (p_h, p_p, p_e), on_change))
        dlg.add(banner)
        dlg.resize(760, 820)
        return dlg

    # -- y-axis alignment --------------------------------------------------
    def _align_y_axes(self, *plots) -> None:
        """Pin every left axis to the widest one so the plot frames (and the
        shared capacity axis) line up in a single vertical column."""
        axes = [p.getAxis("left") for p in plots]
        w = max((a.width() for a in axes), default=0)
        for a in axes:
            a.setWidth(w)

    # -- flow readout (regression values at a chosen Q) --------------------
    def _build_readout(self, pg, dlg, panes, on_change=None):
        """A capacity field (any capacity unit) + a table of the values each
        fitted polynomial regression predicts at that Q (one row per wired Curve
        Fit), with a dashed Q-marker on all three panes.  The Δ columns give each
        model's relative deviation from the first model (``—`` for the first
        model itself, so a single model shows ``—`` throughout).  The field
        starts from :func:`readout_default_q`; a change is stored in the
        ``readout_q`` setting, so it is saved with the project."""
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import (
            QHeaderView,
            QLabel,
            QTableWidget,
            QTableWidgetItem,
            QVBoxLayout,
            QWidget,
            QHBoxLayout,
        )
        from PySide6.QtGui import QColor
        from ..numfmt import fmt
        from . import ui

        models = list(getattr(self, "_models", []))
        rated = getattr(self, "_rated", None)
        setting = readout_q_setting(self.settings)
        default_q = readout_default_q(models, rated, setting)

        # dashed Q-marker on every pane (moves with the field; canonical m³/h)
        qlines = []
        for p in panes:
            ln = pg.InfiniteLine(
                pos=default_q,
                angle=90,
                pen=pg.mkPen(token_color("chart-power"), style=Qt.DashLine, width=1),
            )
            p.addItem(ln, ignoreBounds=True)
            qlines.append(ln)

        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(0, 6, 0, 0)

        ctrl = QWidget()
        cl = QHBoxLayout(ctrl)
        cl.setContentsMargins(0, 0, 0, 0)

        # start in the stored display value + unit when the setting is present
        stored_unit = self.settings.get("readout_q_unit")
        known = [lbl for lbl, _ in units.options_for("capacity")]
        if setting is not None and stored_unit in known:
            q_unit0 = stored_unit
            q_value0 = float(self.settings["readout_q"])
        else:
            q_unit0 = units.PREFS.default_unit("capacity")
            q_value0 = units.convert_display(float(default_q), "capacity", "m³/h", q_unit0)

        def on_field_change():
            recompute(
                units.to_standard(qfield.magnitude(), "capacity", qfield.unit_label())
            )
            self.settings["readout_q"] = qfield.magnitude()
            self.settings["readout_q_unit"] = qfield.unit_label()
            if on_change is not None:
                on_change()

        qfield = ui.UnitField(
            "capacity",
            q_value0,
            q_unit0,
            on_change=on_field_change,
            hi=1.0e6,
            step=1.0,
            decimals=1,
        )
        cl.addWidget(qfield.row("Readout flow Q"))
        lay.addWidget(ctrl)

        table = QTableWidget(0, 8)
        table.setHorizontalHeaderLabels(
            [
                "Curve",
                "Q [m³/h]",
                "Head [m]",
                "Power [kW]",
                "η [%]",
                "ΔH [%]",
                "ΔP [%]",
                "Δη [%]",
            ]
        )
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setObjectName("ReadGrid")
        table.setMaximumHeight(180)
        lay.addWidget(table)

        def recompute(q: float) -> None:
            for ln in qlines:
                ln.setPos(q)
            table.setRowCount(0)
            if not models:
                table.insertRow(0)
                item = QTableWidgetItem("Wire a Curve Fit to read regression values")
                item.setForeground(QColor(token_color("unit-label")))
                table.setItem(0, 0, item)
                table.setSpan(0, 0, 1, table.columnCount())
                return
            for i, row in enumerate(explorer_readout(models, q)["rows"]):
                color = _PALETTE[i % len(_PALETTE)]
                r = table.rowCount()
                table.insertRow(r)
                cells = [
                    row["label"],
                    fmt(row["q"]),
                    fmt(row["head"]) if row["head"] is not None else "—",
                    fmt(row["power"]) if row["power"] is not None else "—",
                    fmt(row["eff"], 1) if row["eff"] is not None else "—",
                    row["d_head"],
                    row["d_power"],
                    row["d_eff"],
                ]
                for c, v in enumerate(cells):
                    cell = QTableWidgetItem(str(v))
                    if c == 0:
                        cell.setForeground(QColor(color))
                    table.setItem(r, c, cell)

        recompute(float(default_q))
        return container

    # -- drawing helpers ---------------------------------------------------
    def _plot_all(self, pg, p_h, p_p, p_e) -> None:
        from PySide6.QtCore import Qt

        layers = explorer_layers(
            getattr(self, "_models", []),
            getattr(self, "_testsets", []),
            getattr(self, "_corrected", []),
            getattr(self, "_points", []),
            getattr(self, "_rated", None),
        )

        # fitted-curve overlays (polynomial + optional spline)
        for m in layers["models"]:
            color = _PALETTE[m["index"] % len(_PALETTE)]
            pen = pg.mkPen(color, width=2)
            poly = m["poly"]
            self._line(p_h, poly["q"], poly["head"], pen, m["label"])
            self._line(p_p, poly["q"], poly["power"], pen, None)
            self._line(p_e, poly["q"], poly["eff"], pen, None)
            sp = m["spline"]
            if sp is not None:
                dash = pg.mkPen(color, width=1, style=Qt.DashLine)
                self._line(p_h, sp["q"], sp["head"], dash, None)
                self._line(p_p, sp["q"], sp["power"], dash, None)
                self._line(p_e, sp["q"], sp["eff"], dash, None)

        # measured scatter (head/η derived via binding — no physics here)
        for i, ts in enumerate(layers["testsets"]):
            color = _PALETTE[i % len(_PALETTE)]
            self._scatter(pg, p_h, ts["q"], ts["head"], color, "o", ts["label"])
            self._scatter(pg, p_p, ts["q"], ts["power"], color, "o", None)
            self._scatter(pg, p_e, ts["q"], ts["eff"], color, "o", None)

        # corrected points (triangles).  Drawn as discrete markers ONLY
        # (``_scatter`` uses ``pen=None``): the corrected input is never joined
        # by a line — any line you see through them is the coincident fitted
        # curve from a wired Curve Fit.
        base = len(layers["testsets"])
        for i, c in enumerate(layers["corrected"]):
            color = _PALETTE[(base + i) % len(_PALETTE)]
            self._scatter(pg, p_h, c["q"], c["head"], color, "t", c["label"])
            self._scatter(pg, p_p, c["q"], c["power"], color, "t", None)
            self._scatter(pg, p_e, c["q"], c["eff"], color, "t", None)

        # ad-hoc Point markers (drawn large + labelled)
        for pt in layers["points"]:
            self._marker(pg, p_h, pt["q"], pt["head"], pt["label"])
            self._marker(pg, p_p, pt["q"], pt["power"], None)
            self._marker(pg, p_e, pt["q"], pt["eff"], None)

        # rated-capacity crosshair on every pane
        if layers["rated_q"] is not None:
            for ax in (p_h, p_p, p_e):
                ax.addItem(
                    pg.InfiniteLine(
                        pos=layers["rated_q"],
                        angle=90,
                        pen=pg.mkPen(token_color("chart-ink"), style=Qt.DashLine, width=1),
                    )
                )

    def _line(self, ax, x, y, pen, name) -> None:
        if y is None:
            return
        xa = np.asarray(x, dtype=float)
        ya = np.asarray([np.nan if v is None else v for v in y], dtype=float)
        ax.plot(xa, ya, pen=pen, name=name)

    def _scatter(self, pg, ax, x, y, color, symbol, name) -> None:
        x = np.asarray([np.nan if v is None else v for v in x], dtype=float)
        y = np.asarray([np.nan if v is None else v for v in y], dtype=float)
        mask = ~np.isnan(y) & ~np.isnan(x)
        ax.plot(
            x[mask],
            y[mask],
            pen=None,
            symbol=symbol,
            symbolSize=8,
            symbolBrush=color,
            symbolPen=color,
            name=name,
        )

    def _marker(self, pg, ax, x, y, label) -> None:
        if y is None or x is None:
            return
        ax.plot(
            [x],
            [y],
            pen=None,
            symbol="star",
            symbolSize=16,
            symbolBrush=token_color("chart-series-5"),
            symbolPen=token_color("chart-marker-edge"),
        )
        if label:
            text = pg.TextItem(label, color=token_color("chart-marker-edge"), anchor=(0, 1))
            text.setPos(x, y)
            ax.addItem(text)

    def _add_crosshair(self, pg, glw, axes) -> None:
        """A vertical guide + value label that follows the cursor across panes."""
        vlines = []
        for ax in axes:
            vl = pg.InfiniteLine(
                angle=90, movable=False, pen=pg.mkPen(token_color("chart-cursor"), width=1)
            )
            ax.addItem(vl, ignoreBounds=True)
            vlines.append(vl)
        label = pg.TextItem("", color=token_color("chart-ink"), anchor=(0, 1))
        axes[0].addItem(label, ignoreBounds=True)

        def on_move(evt):
            pos = evt[0]
            p_h = axes[0]
            if not p_h.sceneBoundingRect().contains(pos):
                for ax in axes:
                    if not ax.sceneBoundingRect().contains(pos):
                        continue
            for ax in axes:
                if ax.sceneBoundingRect().contains(pos):
                    mp = ax.vb.mapSceneToView(pos)
                    for vl in vlines:
                        vl.setPos(mp.x())
                    label.setText(f"Q = {_nf(mp.x() * getattr(self, '_q_scale', 1.0), '.1f')}")
                    yr = axes[0].vb.viewRange()[1]
                    label.setPos(mp.x(), yr[1])
                    break

        # keep a reference so the proxy is not garbage-collected
        self._mouse_proxy = pg.SignalProxy(
            glw.scene().sigMouseMoved, rateLimit=60, slot=on_move
        )
