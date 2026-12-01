"""Deleting nodes from the canvas must not crash the next repaint.

With Qt's BSP scene index, a deleted node (it carries a drop-shadow effect)
left a stale pointer in the index; the next paint read freed memory and the
app segfaulted.  The scene now uses no index.  The check runs in a subprocess
because a regression is a segfault, which would take pytest down with it.
"""

import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PROJECT = ROOT / "examples" / "user" / "P-9001A_MRT_reference.pumpflow"

SCRIPT = textwrap.dedent("""
    import gc, os, random, sys
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    from PySide6.QtCore import QEvent, Qt
    from PySide6.QtGui import QKeyEvent
    from PySide6.QtWidgets import QApplication, QGraphicsScene
    app = QApplication([])
    from pumpflow.canvas.scene import GraphScene
    from pumpflow.canvas.view import GraphView
    from pumpflow.nodes.registry import make_node
    from pumpflow.persistence import read_json

    doc = read_json(sys.argv[1])
    random.seed(1)
    scene = GraphScene(make_node)
    assert scene.itemIndexMethod() == QGraphicsScene.ItemIndexMethod.NoIndex
    view = GraphView(scene)
    view.resize(1200, 800)
    view.show()

    def paint():
        view.viewport().repaint()
        app.processEvents()

    for _ in range(3):
        scene.dispose()
        scene.load_dict(doc)
        scene.evaluate()
        paint()
        while scene.nodes:
            scene.clearSelection()
            random.choice(scene.nodes).setSelected(True)
            app.sendEvent(
                scene, QKeyEvent(QEvent.KeyPress, Qt.Key_Delete, Qt.NoModifier)
            )
            gc.collect()
            paint()
    scene.dispose()
    print("OK")
    """)


def test_deleting_nodes_then_repainting_does_not_crash():
    pytest.importorskip("PySide6", reason="PySide6 not installed; GUI tests skipped")
    proc = subprocess.run(
        [sys.executable, "-c", SCRIPT, str(PROJECT)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert proc.returncode == 0, proc.stderr[-2000:]
    assert proc.stdout.strip().endswith("OK")
