.. meta::
   :description: PumpFlow documentation: witness API 610 pump acceptance tests in the browser or the desktop app, or script them with the pump Python library.

PumpFlow
========

PumpFlow helps engineers witness an **API 610** pump's Performance and
Mechanical Running Test (Factory Acceptance Test). Its two apps share one engine:
``pumpflow`` re-implements no physics; every verdict comes from the ``pump``
library of the CentrifugalPump project (package ``centrifugal-pump``).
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
   :hidden:

   overview
   web
   RUN_AND_TEST

.. toctree::
   :maxdepth: 1
   :caption: Engineering & training
   :titlesonly:
   :hidden:

   concepts/affinity
   concepts/head-components
   concepts/npsh
   concepts/viscosity
   concepts/acceptance-tolerances
   concepts/system-curve
   concepts/mechanical-run
   concepts/vibration
   concepts/pump-types
   training/README
   training/TR-01-witness-performance-test
   training/TR-02-witness-with-the-browser
   training/TR-03-canonical-case-vendor-record-to-report
   product/use-cases
   training/TR-04-pump-types-and-measurement-locations
   uat/roteiro-uat-web

.. toctree::
   :maxdepth: 1
   :caption: Developer reference
   :titlesonly:
   :hidden:

   ARCHITECTURE
   api/pump
   api/pumpflow
   design-system
   UI_SPEC
   multi-unit-philosophy
   BUILD

Project history (decision records, sprint records, reviews) is kept in the
`repository <https://github.com/eu-cristofer/CentrifugalPump/tree/main/docs>`__,
not on this site; open items are in
`NEXT_STEPS <https://github.com/eu-cristofer/CentrifugalPump/blob/main/docs/changes/NEXT_STEPS.md>`__.

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
