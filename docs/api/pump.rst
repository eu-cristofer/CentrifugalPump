.. meta::
   :description: API reference for the pump library: units, fluids, performance curves, corrections, acceptance, system curves and reporting.

``pump`` — engineering library
==============================

.. automodule:: pump
   :no-index:

Units & fluids
--------------

Start with :func:`~pump.utilities.unit_conversion.quantity_factory` for Pint
quantities in the standard units, :class:`~pump.utilities.fluid.Fluid` for the
pumped liquid and :class:`~pump.utilities.pressure.Pressure` for gauge/absolute
pressures. See :doc:`../concepts/head-components` for how pressures become head.

.. automodule:: pump.utilities.unit_conversion

.. automodule:: pump.utilities.pressure

.. automodule:: pump.utilities.fluid

.. automodule:: pump.constants

.. automodule:: pump.quantity_io

Points
------

A rated duty is a :class:`~pump.point.DesignPoint`; each measured test row is a
:class:`~pump.point.TestPoint`. The head they derive is explained in
:doc:`../concepts/head-components`.

.. automodule:: pump.point

Performance curves & corrections
--------------------------------

:class:`~pump.performance_curve.PerformanceCurve` fits head, power and efficiency
through the test points; its transforms return corrected curves. See
:doc:`../concepts/affinity` for speed and trim corrections and
:doc:`../concepts/viscosity` for the viscous correction.

.. automodule:: pump.performance_curve

.. automodule:: pump.fitting

.. automodule:: pump.viscosity

.. automodule:: pump.trim

Acceptance
----------

Load the tolerance tables with :class:`~pump.acceptance.AcceptanceCriteria` and
judge a curve with :class:`~pump.performance_curve.PerformanceChecker`; NPSH,
the mechanical run and vibration have their own checkers
(:func:`~pump.npsh.check_npsh`, :class:`~pump.mechanical_run.MechanicalRunChecker`).
Background: :doc:`../concepts/acceptance-tolerances`, :doc:`../concepts/npsh`,
:doc:`../concepts/mechanical-run` and :doc:`../concepts/vibration`.

.. automodule:: pump.acceptance

.. automodule:: pump.npsh

.. automodule:: pump.mechanical_run

.. automodule:: pump.vibration

System, selection & comparison
------------------------------

Model the pipe network with :class:`~pump.system_curve.SystemCurve`, intersect it
with a pump curve using :func:`~pump.operating_point.operating_point`, select from
a :class:`~pump.catalogue.Catalogue`, and compare pumps with
:class:`~pump.compare.ComparisonTable`. See :doc:`../concepts/system-curve`.

.. automodule:: pump.system_curve

.. automodule:: pump.operating_point

.. automodule:: pump.catalogue

.. automodule:: pump.compare

Reporting
---------

:class:`~pump.utilities.report.ReportGenerator` writes the Word report;
:class:`~pump.utilities.report_latex.LatexReportGenerator` and
:class:`~pump.utilities.report_html.HtmlReportGenerator` reuse its prose for
LaTeX/PDF and HTML. The API 610 test data summary is
:class:`~pump.utilities.test_summary.TestDataSummary`.

.. automodule:: pump.utilities.report

.. automodule:: pump.utilities.report_latex

.. automodule:: pump.utilities.report_html

.. automodule:: pump.utilities.test_summary

.. automodule:: pump.utilities.annex_m_charts

Design tokens
-------------

Colours, type and spacing shared by the charts, reports and the workbench come
from :mod:`pump.design` (see :func:`~pump.design.tokens` and
:func:`~pump.design.color`). The visual rules are described in
:doc:`../design-system`.

.. automodule:: pump.design
