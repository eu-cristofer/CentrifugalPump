# Bundled example .pumpflow projects shipped with the pumpflow package.
"""The bundled examples, listed once for the desktop and the web welcome screens."""

from pathlib import Path
from typing import List, Tuple

#: Folder of the bundled ``.pumpflow`` files (source tree or installed wheel).
EXAMPLES_DIR: Path = Path(__file__).parent

#: (display title, one-line description, file name inside :data:`EXAMPLES_DIR`).
BUNDLED: List[Tuple[str, str, str]] = [
    (
        "Single Pump FAT — HC fluid",
        "Light hydrocarbon · SG 0.736 · 833 m³/h · 73 m",
        "single_pump_fat_hc.pumpflow",
    ),
    (
        "Curve & Report — Clean water",
        "Water · SG 1.0 · 400 m³/h · 100 m",
        "water_pump_curve_report.pumpflow",
    ),
    (
        "Performance Explorer — interactive",
        "Live Q×H/Q×P/Q×η · measured + fit + ad-hoc points",
        "explore_performance.pumpflow",
    ),
    (
        "BB2 — between-bearings pump",
        "FAT with shut-off point and NPSH · 429 m³/h · 223 m",
        "bb2_between_bearings_fat.pumpflow",
    ),
    (
        "BB5 — multistage barrel pump",
        "FAT with 4 h mechanical run · 7 stages · 144 m³/h · 289 m",
        "bb5_multistage_fat.pumpflow",
    ),
    (
        "OH6 — high-speed integral gear pump",
        "FAT with 4 h mechanical run · one stage · 9.8 m³/h · 334 m",
        "oh6_high_speed_mrt.pumpflow",
    ),
]


def available() -> List[Tuple[str, str, Path]]:
    """The bundled examples whose file exists (a partial install shows no broken entry)."""
    return [
        (title, desc, EXAMPLES_DIR / name)
        for title, desc, name in BUNDLED
        if (EXAMPLES_DIR / name).exists()
    ]
