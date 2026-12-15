"""Required Qt-offscreen tests; missing Qt is a failure, not a skipped gate."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from pump.pump_types import catalog, get_type, guide_labels
from pumpflow.pump_type_guide import PumpTypeGuide


@pytest.fixture(scope="module")
def app():
    yield QApplication.instance() or QApplication([])


@pytest.fixture
def make(app):
    widgets = []

    def create(*args, **kwargs):
        widget = PumpTypeGuide(*args, **kwargs)
        widgets.append(widget)
        return widget

    yield create
    for w in widgets:
        w.close()
        w.deleteLater()


def choose(dialog, code):
    for i in range(dialog.type_list.count()):
        if dialog.type_list.item(i).data(Qt.ItemDataRole.UserRole) == code:
            dialog.type_list.setCurrentRow(i)
            return
    pytest.fail(code)


@pytest.mark.parametrize("code", [e["code"] for e in catalog()])
def test_preview(make, code):
    w = make(code)
    assert w.figure.renderer().isValid()
    assert w.description_label.text() == get_type(code)["description"]
    assert w.generic_label.text() == guide_labels()["generic"]
    assert not w.locations_label.text()
    w.view_combo.setCurrentIndex(1)
    assert all(
        loc["label"] in w.locations_label.text() for loc in get_type(code)["locations"]
    )


@pytest.mark.parametrize("code", ["", "<unknown>"])
def test_no_inference(make, code):
    writes = []
    w = make(code, on_confirm=writes.append)
    assert w.figure.isHidden()
    assert not w.locations_label.text()
    w.open_comparison()
    assert w.dialog.type_list.currentRow() == -1
    assert not w.dialog.confirm_button.isEnabled()
    w.dialog.accept()
    assert not writes
    w.dialog.reject()


def test_draft_cancel_reopen_confirm(make):
    writes = []
    w = make("OH1", on_confirm=writes.append)
    w.open_comparison()
    choose(w.dialog, "BB1")
    assert w.value == "OH1" and not writes
    w.dialog.reject()
    w.open_comparison()
    assert w.dialog.draft == "OH1"
    choose(w.dialog, "BB2")
    w.dialog.accept()
    w.dialog.accept()
    assert writes == ["BB2"]


def test_language_layer_family_and_escape(make):
    writes = []
    w = make("OH1", on_confirm=writes.append)
    w.open_comparison()
    d = w.dialog
    d.family_combo.setCurrentIndex(d.family_combo.findData("VS"))
    choose(d, "VS1")
    d.view_combo.setCurrentIndex(1)
    d.language_combo.setCurrentIndex(1)
    assert d.draft == "VS1" and d.family_combo.currentData() == "VS"
    assert d.preview.description_label.text() == get_type("VS1", "pt")["description"]
    assert d.preview.locations_label.text()
    QTest.keyClick(d, Qt.Key.Key_Escape)
    assert not d.isVisible() and not writes


@pytest.mark.parametrize("code", ["", "OH1", "UNKNOWN"])
def test_readonly(make, code):
    writes = []
    w = make(code, readonly=True, origin="Rated Point", on_confirm=writes.append)
    w.open_comparison()
    choose(w.dialog, "BB1")
    assert w.dialog.confirm_button is None
    w.dialog.accept()
    assert not writes and w.value == code
    w.dialog.reject()


def test_external_change_discards_stale_dialog(make):
    writes = []
    w = make("OH1", on_confirm=writes.append)
    w.open_comparison()
    choose(w.dialog, "BB1")
    w.set_value("", readonly=True, origin="Rated Point")
    assert not w.dialog.isVisible() and not writes
    assert w.figure.isHidden()


def test_keyboard_focus_restored(make, app):
    w = make("OH1")
    w.show()
    w.activateWindow()
    w.compare_button.setFocus()
    app.processEvents()
    w.open_comparison()
    QTest.keyClick(w.dialog, Qt.Key.Key_Escape)
    app.processEvents()
    assert w.compare_button.hasFocus()


def test_node_integration_and_clearing(app):
    from PySide6.QtWidgets import QComboBox
    from pumpflow.nodes.registry import make_node

    for kind in ("rated_point", "test_points"):
        node = make_node(kind)
        dialog = node.create_dialog(None, lambda: None)
        combo = dialog.findChild(QComboBox, "PumpType")
        guide = dialog.findChild(PumpTypeGuide)
        assert guide is not None
        combo.setCurrentIndex(combo.findData("BB2"))
        assert guide.value == "BB2" and node.settings["pump_type"] == "BB2"
        combo.setCurrentIndex(combo.findData(""))
        assert guide.value == "" and "pump_type" not in node.settings
        dialog.close()


def test_review_notes_and_ephemeral_variant(make):
    writes = []
    guide = make("BB1", on_confirm=writes.append)
    assert "edition 12" in guide.review_label.text()
    guide.variant_combo.setCurrentIndex(guide.variant_combo.findData("BB1-B"))
    assert guide.figure.renderer().isValid()
    assert guide.value == "BB1" and not writes
    guide.set_value("OH4")
    assert "unverified-extrapolation" in guide.review_label.text()
