---
myst:
  html_meta:
    "description lang=en": "Overview and quickstart for PumpFlow: the browser and desktop apps and the pump Python library for API 610 acceptance tests."
---

# Overview & quickstart

PumpFlow helps engineers witness an API 610 pump's Performance and
Mechanical Running Test (Factory Acceptance Test). There are three ways in:

- **PumpFlow in the browser**: the web app at
  <https://eu-cristofer.github.io/CentrifugalPump/app/>. It works offline after the
  first visit, and your projects stay on your machine.
- **PumpFlow desktop**: the PySide6 node workbench, "API 610 Pump Performance
  Workbench".
- **The `pump` Python library**: Pint units from end to end, curve fitting and
  corrections (speed, density, HI 9.6.7 viscosity, impeller trim), edition-aware
  API 610 acceptance with client overlays, and reports in Word, LaTeX/PDF and HTML
  (English and Portuguese). It also writes the API 610 test data summary (Annex M)
  in Word, LaTeX, PDF and Excel.

Both apps share one engine. `pumpflow` does not re-implement any physics: every
verdict comes from `pump`. "PumpFlow" is the product, the desktop and web apps and
this site; "CentrifugalPump" is the project and repository that hold it, and
`centrifugal-pump` is the Python package of the library.

This page is a short tour. For more, see the
[Architecture blueprint](ARCHITECTURE.md), the
[Run & test tutorial](RUN_AND_TEST.md) and
[PumpFlow in the browser](web.md).

## Install

```bash
pip install -e .            # library + runtime deps
pip install -e ".[dev]"     # + tests and tools
pip install -e ".[gui]"     # + PumpFlow desktop (PySide6, pyqtgraph)
pip install -e ".[docs]"    # + this documentation site
```

## A 30-second FAT computation

```python
from pump import Q_, Fluid, DesignPoint, TestPoint, PerformanceCurve, PerformanceChecker

water = Fluid("Water", density=Q_(997, "kg/m**3"))

points = [
    TestPoint(fluid=water, capacity=Q_(q, "m**3/h"),
              speed_of_rotation=Q_(1750, "rpm"), _head=Q_(h, "m"),
              breaking_power=Q_(p, "kW"))
    for q, h, p in [(0, 117, 180), (600, 95, 240), (833, 73, 252), (1000, 55, 260)]
]
curve = PerformanceCurve(water, points, polynomial_degree=3)

rated = DesignPoint(fluid=water, capacity=Q_(833, "m**3/h"),
                    differential_head=Q_(73, "m"), breaking_power=Q_(252, "kW"),
                    head_shutoff=Q_(117, "m"))

checker = PerformanceChecker(rated, curve)
print(checker.report_summary)
```

## Run the tests

```bash
pytest                      # tests/ + pump/ doctests
pytest --doctest-modules pump
```

## The visual workbench

```bash
pip install -e ".[gui]"
python -m pumpflow
```

Then **File ▸ Open** the bundled
[`examples/sample_project.pumpflow`](https://github.com/eu-cristofer/CentrifugalPump/blob/main/examples/sample_project.pumpflow)
to load a complete single-pump FAT pipeline.

## How the pieces fit

```{mermaid}
flowchart LR
    DESK["PumpFlow desktop (PySide6 canvas)"] --> NODES
    WEB["PumpFlow web app (Pyodide, webapi)"] --> NODES
    subgraph App["pumpflow/ — one engine"]
        NODES["nodes (Qt-free compute)"] --> BIND["binding/ (only bridge)"]
    end
    subgraph Lib["pump/ — engineering library"]
        BIND --> CURVE["PerformanceCurve + Checker"]
        CURVE --> UNITS["Pint units · Fluid"]
        CURVE --> REPORT["Reports (Word, LaTeX/PDF, HTML)"]
    end
```
