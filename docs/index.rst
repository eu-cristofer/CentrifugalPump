CentrifugalPump
===============

CentrifugalPump helps engineers witness an **API 610** pump's Performance and
Mechanical Running Test (Factory Acceptance Test). Both apps share one engine:
``pumpflow`` re-implements no physics; every verdict comes from ``pump``.
Three ways in:

- **PumpFlow in the browser**: open the `PumpFlow web app <app/>`__; offline after the first visit, projects never leave your machine.
- **PumpFlow desktop**: the PySide6 node workbench; ``pip install -e ".[gui]"`` then ``python -m pumpflow``.
- **The pump library**: Pint units, curve corrections, edition-aware API 610 acceptance and reports in Word, LaTeX/PDF and HTML.

.. toctree::
   :maxdepth: 2
   :caption: Guide

   overview

.. toctree::
   :maxdepth: 1
   :caption: Concepts

   concepts/affinity
   concepts/head-components
   concepts/npsh
   concepts/viscosity
   concepts/acceptance-tolerances
   concepts/system-curve
   concepts/mechanical-run
   concepts/vibration

.. toctree::
   :maxdepth: 1
   :caption: Training

   training/README
   training/TR-01-witness-performance-test
   training/TR-02-witness-with-the-browser
   training/TR-03-canonical-case-vendor-record-to-report

.. toctree::
   :maxdepth: 2
   :caption: API reference

   api/pump
   api/pumpflow

.. toctree::
   :maxdepth: 2
   :caption: Architecture & tutorials

   ARCHITECTURE
   RUN_AND_TEST
   design-system
   web

.. toctree::
   :maxdepth: 1
   :caption: Product

   product/audience
   product/use-cases

.. toctree::
   :maxdepth: 1
   :caption: Sprints
   :glob:

   sprints/README
   sprints/sprint-*

.. toctree::
   :maxdepth: 1
   :caption: Decision records
   :glob:

   adr/README
   adr/0*

.. toctree::
   :maxdepth: 1
   :caption: Project records
   :glob:

   changes/NEXT_STEPS
   changes/001_masterpiece/README
   changes/001_masterpiece/MOTIVATION
   changes/001_masterpiece/sprint-*
   UI_SPEC
   multi-unit-philosophy
   BUILD
   DEV_JOURNEY
   REMOVAL_MAP
   reviews/*

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
