.. meta::
   :description: CentrifugalPump documentation: witness API 610 pump acceptance tests with the PumpFlow apps and the pump Python library.

CentrifugalPump
===============

CentrifugalPump helps engineers witness an **API 610** pump's Performance and
Mechanical Running Test (Factory Acceptance Test). Both apps share one engine:
``pumpflow`` re-implements no physics; every verdict comes from ``pump``.
Three ways in:

- **PumpFlow in the browser**: open the `PumpFlow web app <app/>`__; offline after the first visit, projects never leave your machine.
- **PumpFlow desktop**: the PySide6 node workbench; ``pip install -e ".[gui]"`` then ``python -m pumpflow``.
- **The pump library**: Pint units, curve corrections, edition-aware API 610 acceptance and reports in Word, LaTeX/PDF and HTML.

Choose your path
----------------

- **Witness a test in the browser**: open the `PumpFlow web app <app/>`__ and follow :doc:`training/TR-02-witness-with-the-browser`.
- **Use the desktop workbench**: install it from :doc:`overview`, then work through :doc:`training/TR-01-witness-performance-test`.
- **Script it in Python**: set up and run the library with :doc:`RUN_AND_TEST`, then browse :doc:`api/pump`.

.. toctree::
   :maxdepth: 2
   :caption: Get started
   :titlesonly:

   overview
   web
   RUN_AND_TEST

.. toctree::
   :maxdepth: 1
   :caption: Engineering & training
   :titlesonly:

   concepts/affinity
   concepts/head-components
   concepts/npsh
   concepts/viscosity
   concepts/acceptance-tolerances
   concepts/system-curve
   concepts/mechanical-run
   concepts/vibration
   training/README
   training/TR-01-witness-performance-test
   training/TR-02-witness-with-the-browser
   training/TR-03-canonical-case-vendor-record-to-report
   product/use-cases

.. toctree::
   :maxdepth: 1
   :caption: Developer reference
   :titlesonly:

   ARCHITECTURE
   api/pump
   api/pumpflow
   design-system
   UI_SPEC
   multi-unit-philosophy
   BUILD

.. toctree::
   :maxdepth: 1
   :caption: Project history
   :titlesonly:

   changes/NEXT_STEPS
   product/audience
   DEV_JOURNEY
   REMOVAL_MAP
   adr/README
   adr/0001-establish-automated-test-harness
   adr/0002-fix-pint-nameerror-in-units-core
   adr/0003-correct-python-version-floor
   adr/0004-refactor-performancecurve-god-class
   adr/0005-consolidate-point-hierarchy
   adr/0006-replace-hasattr-duck-typing
   adr/0007-remove-acl-private-state-leak
   adr/0008-separate-node-logic-from-qt-dialogs
   adr/0009-promote-mathx-into-pump-library
   adr/0010-align-versioning-and-declare-deps
   adr/0011-schema-v2-value-unit-persistence
   adr/0012-single-performance-verdict-engine
   adr/0013-web-version-pyodide
   changes/001_masterpiece/README
   changes/001_masterpiece/MOTIVATION
   changes/001_masterpiece/sprint-1
   changes/001_masterpiece/sprint-2
   changes/001_masterpiece/sprint-3
   changes/001_masterpiece/sprint-4
   changes/001_masterpiece/sprint-5
   changes/001_masterpiece/sprint-6
   changes/001_masterpiece/sprint-7
   changes/001_masterpiece/sprint-8
   changes/001_masterpiece/sprint-9
   changes/001_masterpiece/sprint-10
   changes/001_masterpiece/sprint-11
   changes/001_masterpiece/sprint-12
   changes/001_masterpiece/sprint-13
   changes/001_masterpiece/sprint-14
   sprints/README
   sprints/sprint-00-product-context
   sprints/sprint-01-test-foundation
   sprints/sprint-02-pin-mvp-physics
   sprints/sprint-03-gui-openable-case
   sprints/sprint-04-docstrings-doctests
   sprints/sprint-05-read-the-docs
   sprints/sprint-06-readme-wrap
   reviews/2026-07-13-next-gen-code-review

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
