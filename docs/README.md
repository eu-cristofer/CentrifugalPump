# CentrifugalPump — Documentation

CentrifugalPump helps engineers witness an API 610 pump's Performance and
Mechanical Running Test (Factory Acceptance Test). There are three ways in:

- **PumpFlow in the browser**: the web app at
  <https://eu-cristofer.github.io/CentrifugalPump/app/>. It works offline after the
  first visit, and your projects stay on your machine.
- **PumpFlow desktop**: the PySide6 node workbench. Install it with
  `pip install -e ".[gui]"`, then run `python -m pumpflow`.
- **The `pump` Python library**: Pint units, curve fitting and corrections,
  edition-aware API 610 acceptance and reports in Word, LaTeX/PDF and HTML.

Both apps share one engine: `pumpflow` re-implements no physics; every verdict
comes from `pump`.

The documentation is published at <https://eu-cristofer.github.io/CentrifugalPump/>.

## Start here

| Document | What's inside |
|---|---|
| [Overview & quickstart](overview.md) | Install, a 30-second FAT computation, how the pieces fit |
| [Run & test tutorial](RUN_AND_TEST.md) | Install, run the library and the desktop app, run the tests |
| [PumpFlow in the browser](web.md) | Build, serve and install the web app |
| [Training](training/README.md) | Witness exercises, step by step |
| [Concepts](concepts/affinity.md) | The fundamentals, starting with the affinity laws |
| [Architecture blueprint](ARCHITECTURE.md) | Whole-system design |
| [UI specification](UI_SPEC.md) | The as-built functional register for the UI |
| [pumpflow package docs](../pumpflow/docs/index.md) | Modules and data formats of the app package |
