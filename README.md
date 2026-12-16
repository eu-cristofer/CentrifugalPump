# Centrifugal Pump

CentrifugalPump helps engineers witness an **API 610** pump's Performance and
Mechanical Running Test (Factory Acceptance Test). There are three ways in:

- **PumpFlow in the browser**: the web app at
  <https://eu-cristofer.github.io/CentrifugalPump/app/>. It works offline after the
  first visit, and your projects stay on your machine.
- **PumpFlow desktop**: the PySide6 node workbench, "API 610 Pump Performance
  Workbench" ([`pumpflow/`](pumpflow/)). Install it with `pip install -e ".[gui]"`,
  then run `python -m pumpflow`.
- **The `pump` Python library** ([`pump/`](pump/)): Pint units from end to end, curve
  fitting and corrections (speed, density, HI 9.6.7 viscosity, impeller trim),
  edition-aware API 610 acceptance with client overlays, and reports in Word,
  LaTeX/PDF and HTML (English and Portuguese). It also writes the API 610 test data
  summary (Annex M) in Word, LaTeX, PDF and Excel.

Both apps share one engine. `pumpflow` does not re-implement any physics: every
verdict comes from `pump`. "PumpFlow" is the product, the desktop and web apps and the
documentation site; "CentrifugalPump" is the project and repository that hold it, and
`centrifugal-pump` is the Python package of the library.

> 📚 **Documentation:** the published site is at
> <https://eu-cristofer.github.io/CentrifugalPump/>. Its sources live under
> [`docs/`](docs/) (see [Documentation](#documentation)). Larger work is planned as
> sprint projects under [`docs/changes/`](docs/changes/); the earlier 8-hour sprints are
> kept in [`docs/sprints/`](docs/sprints/README.md) as history.

## Repositories (maintainer information)

Public contributors only need this repository. The private repositories are for
maintainers.

| Repo | Visibility | Holds |
|---|---|---|
| `CentrifugalPump` (this one) | public | all code (library, desktop workbench, web app), docs, anonymised examples (`P-9xxx`, "Vendor A") |
| `CentrifugalPump-data` | private, maintainers | real projects, reports and datasheets; the anonymisation map; the leak-guard word list; expected verdicts of the real cases (`check.sh`) |
| `CentrifugalPump-archive` | private, frozen | the history before the split |

Every code change, desktop or web, is made here.

**Maintainers:** clone the data repo **next to** this one (`../CentrifugalPump-data/`).
Real cases are opened from and saved to the data repo. Before merging a change that
can move a verdict, run `../CentrifugalPump-data/check.sh`.

## Quickstart

```bash
git clone https://github.com/eu-cristofer/CentrifugalPump.git
cd CentrifugalPump
pip install -e ".[dev]"     # library + tests and tools
pytest                       # tests/ + pump/ doctests, all green
```

For the desktop app, see [PumpFlow desktop](#pumpflow-desktop). For no install at
all, open the [web app](https://eu-cristofer.github.io/CentrifugalPump/app/).

A 30-second FAT computation:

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
print(PerformanceChecker(rated, curve).report_summary)
```

## PumpFlow desktop

```bash
pip install -e ".[gui]"
python -m pumpflow
```

Then **File ▸ Open** the bundled
[`examples/sample_project.pumpflow`](examples/sample_project.pumpflow) to load a
complete single-pump FAT pipeline (Rated Point + Test Points → Speed Correction →
Curve Fit → Plot / Compliance → Report Export).

## PumpFlow in the browser

The published web app runs at <https://eu-cristofer.github.io/CentrifugalPump/app/>.
To build it yourself (Node 22):

```bash
npm --prefix web ci && npm --prefix web run vendor   # once; vendor needs the network
npm --prefix web run build                           # offline app in web/dist
python -m http.server -d web/dist 8080               # open the localhost address, port 8080
```

How to build, serve and install it: [docs/web.md](docs/web.md).

## Testing

```bash
pytest                          # full suite (tests/ + pump/ doctests)
pytest tests/test_utilities.py  # one file
pytest -k affinity              # by keyword
pytest --doctest-modules pump   # docstring examples only
```

The suite pins the units/`Fluid` spec, the API 610 compliance bands and affinity
speed-correction (UC-02 / UC-06), and a `.pumpflow` persistence round-trip. The Qt
round-trip skips cleanly when PySide6 is not installed. See the
[Run & Test tutorial](docs/RUN_AND_TEST.md).

## Documentation

```bash
pip install -e ".[docs]"
sphinx-build -b html docs docs/_build/html
# open docs/_build/html/index.html
```

The site combines the hand-written guides (architecture, tutorials, ADRs, product
docs) with an API reference auto-generated from the NumPy-style docstrings.  Every
merge to `main` publishes it, together with the web app, to GitHub Pages
(`.github/workflows/pages.yml`): <https://eu-cristofer.github.io/CentrifugalPump/>.

## Installation & packaging

### Regular users

```bash
pip install .
```

### Developers (conda/mamba)

A conda environment file is provided (Python 3.12, Jupyter, plotting libraries); it
installs this repository editable with the `dev` extra:

```bash
mamba env create -f environment.yml
mamba activate pump
pip install -e ".[gui]"               # optional: PumpFlow desktop
mamba env update -f environment.yml   # after editing environment.yml
```

### Building distributions

```bash
pip install build
python -m build      # -> dist/*.tar.gz and dist/*.whl
```

## Capabilities

Every use case has a worked, executable notebook (public `pump` API, Pint units,
final assertions — all run in CI) and a workbench node:

| UC | What it does | Notebook | Workbench node(s) |
|----|--------------|----------|-------------------|
| UC-00 | Engineer's own units (Pint end to end, gauge/absolute, value+unit files) | [UC-00](use_cases/UC-00_utilities_demo.ipynb) | every input field |
| UC-01 | Select a pump from a curve catalogue (speed / trim adaptation, POR) | [UC-01](use_cases/UC-01_selection.ipynb) | Selection |
| UC-02 | Verify FAT performance vs API 610 (edition-aware tolerances) | [UC-02](use_cases/UC-02_performance_verification.ipynb) | Test Points → Correction → Curve Fit → Compliance |
| UC-03/04 | System curve and operating point | [UC-03/04](use_cases/UC-03-04_system_operating_point.ipynb) | System Curve, Operating Point |
| UC-05 | NPSH available / required and margin | [UC-05](use_cases/UC-05_npsh.ipynb) | NPSH |
| UC-06 | Speed change (affinity) | [UC-06](use_cases/UC-06_affinity_speed_change.ipynb) | Correction |
| UC-07 | Impeller trim | [UC-07](use_cases/UC-07_trim.ipynb) | Trim |
| UC-08 | Compare pumps (twin A vs B) | [UC-08](use_cases/UC-08_compare.ipynb) | Explorer Δ, report "Comparison" |
| UC-09 | Reports: Word, LaTeX, PDF, HTML (en/pt); API 610 test data summary (Annex M / 8th App. T) in Word, LaTeX, PDF, Excel | [UC-09](use_cases/UC-09_reports.ipynb) | Report Export, `python -m pumpflow.export_cli [--summary]` |
| UC-10 | Learn the fundamentals | [concepts](docs/concepts/), [training](docs/training/) ([TR-01 exercises](use_cases/TR-01_witness_training.ipynb)) | formula tooltips, ⓘ help buttons |
| UC-11 | Mechanical running test acceptance | [UC-11](use_cases/UC-11_mechanical_run.ipynb) | Mechanical Run |
| — | Viscosity correction (HI 9.6.7) | [viscosity](use_cases/viscosity_HI967.ipynb) | Correction ("apply viscosity") |

Acceptance values (API 610 tolerances, vibration, POR) are data in
`pump/standards/api610.toml` (plus client overlays such as Petrobras N-553 in
`pump/standards/clients/`), each with a clause-level `source` and a `verified`
flag.  The performance tolerances of the 8th, 11th and 12th editions and the N-553
overlay (it encodes rev E; rev D was also checked and differs) were checked against the
standard texts.  Still open, and labelled provisional in every verdict that uses them:
the 10th edition, the API 610 mechanical-run limits, and the vibration limits of the
11th and 12th editions (including the high-speed rule).  Efficiency is not a rated
value in API 610, so it is reported for information unless the purchaser specified a
tolerance.

**Status:** the projects [001_masterpiece](docs/archive/2026-12-16_001_masterpiece/README.md)
(library and workbench), [002_web](docs/archive/2026-12-16_002_web/README.md) (the offline browser
version) and [003_public-split](docs/archive/2026-12-16_003_public-split/README.md) (public code
repo, private data repo, GitHub Pages) are delivered.
Delivered: [005_documentation-refresh](docs/archive/2026-12-16_005_documentation-refresh/README.md), accurate docs in the PumpFlow identity.
Delivered: [006_pump-type-visual-guide](docs/archive/2026-12-16_006_pump-type-visual-guide/README.md),
shared pump-type illustrations for web/desktop selection, a
[visual gallery](docs/concepts/pump-types.md) and
[TR-04 training](docs/training/TR-04-pump-types-and-measurement-locations.md).
Delivered follow-up: [007_api610-pump-type-schematics](docs/archive/2026-12-16_007_api610-pump-type-schematics/README.md),
original subtype schematics and technical review against API 610, 12th edition.
Delivered: [008_shaft-displacement-limits](docs/archive/2026-12-16_008_shaft-displacement-limits/README.md),
shaft-displacement (proximity probe) channels and API 610 limits in the MRT.
Delivered: [009_web-performance-explorer](docs/archive/2026-12-16_009_web-performance-explorer/README.md),
the Performance Explorer in the web and a resizable side panel.
Delivered: [010_web-gaps](docs/archive/2026-12-16_010_web-gaps/README.md), the gaps left in the web app.
Delivered: [011_uat-web](docs/archive/2026-12-16_011_uat-web/README.md), a user acceptance testing guideline.
Open items: [docs/changes/NEXT_STEPS.md](docs/changes/NEXT_STEPS.md).

### Leak guard (contributors)

This repository must never contain confidential names or tags.  A scanner
(`tools/leak_scan.py`) checks every push against a word list.

- Run `sh tools/install_hooks.sh` once after cloning.  It enables the `pre-push` hook
  (`core.hooksPath = tools/hooks`).
- The hook reads the word list from `../CentrifugalPump-data/wordlist.txt` (next to the
  repository) or from the file named by `$PUMP_WORDLIST`.  If the file is missing the
  push is blocked.  Contributors without the private list can point `$PUMP_WORDLIST`
  at any word-list file; CI runs the full scan on pushes and on pull requests from
  branches of this repository.
- `PUMP_LEAK_SKIP=1` exists only for pushing the private archive's old history; never
  use it for this repository.
- CI runs the same scan on the tracked tree and on the pushed or proposed commits, using
  the `LEAK_WORDLIST` repository secret; it is skipped with a notice when the secret is
  unavailable (fork pull requests).
