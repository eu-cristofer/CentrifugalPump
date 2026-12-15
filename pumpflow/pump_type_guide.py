"""UI-only guide; import only inside node create_dialog methods."""

from PySide6.QtCore import QByteArray, Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from pump.design import length
from pump.pump_types import catalog, get_type, guide_labels

from .style import ui_font

DOCUMENTATION_URL = (
    "https://eu-cristofer.github.io/CentrifugalPump/concepts/pump-types.html"
)


def _label(name):
    label = QLabel()
    label.setObjectName(name)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    return label


class PumpTypeGuide(QWidget):
    """Transient preview; comparison confirmation delegates to the existing field."""

    def __init__(
        self, value="", readonly=False, origin="", on_confirm=None, parent=None
    ):
        super().__init__(parent)
        self.setFont(ui_font())
        self.value = value or ""
        self.readonly = readonly
        self.origin = origin or ""
        self.on_confirm = on_confirm
        self.dialog = None
        layout = QVBoxLayout(self)
        layout.setSpacing(int(length("space-row")))
        controls = QHBoxLayout()
        self.language_combo = QComboBox(objectName="PumpTypeLanguage")
        for lang in ("en", "pt"):
            self.language_combo.addItem(lang.upper(), lang)
        self.view_combo = QComboBox(objectName="PumpTypeView")
        self.view_combo.addItem("", "construction")
        self.view_combo.addItem("", "measurements")
        controls.addWidget(self.language_combo)
        controls.addWidget(self.view_combo)
        layout.addLayout(controls)
        self.title_label = _label("PumpTypeTitle")
        self.description_label = _label("PumpTypeDescription")
        self.review_label = _label("PumpTypeReview")
        self.variant_combo = QComboBox(objectName="PumpTypeVariant")
        self.variant_combo.currentIndexChanged.connect(self._refresh)
        self.origin_label = _label("PumpTypeOrigin")
        self.generic_label = _label("PumpTypeGeneric")
        self.figure = QSvgWidget(objectName="PumpTypeFigure")
        self.figure.setMaximumWidth(440)
        self.figure.setMinimumHeight(150)
        self.locations_label = _label("PumpTypeLocations")
        self.note_label = _label("PumpTypeNote")
        self.datasheet_label = _label("PumpTypeDatasheet")
        for widget in (
            self.title_label,
            self.description_label,
            self.origin_label,
            self.figure,
            self.generic_label,
            self.locations_label,
            self.note_label,
            self.datasheet_label,
        ):
            layout.addWidget(widget)
        self.compare_button = QPushButton(objectName="PumpTypeCompare")
        self.compare_button.setAutoDefault(False)
        self.compare_button.clicked.connect(self.open_comparison)
        layout.addWidget(self.compare_button)
        self.documentation_button = QPushButton(objectName="PumpTypeDocumentation")
        self.documentation_button.setAutoDefault(False)
        self.documentation_button.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl(DOCUMENTATION_URL))
        )
        layout.addWidget(self.documentation_button)
        self.documentation_note = _label("PumpTypeDocumentationNote")
        layout.addWidget(self.documentation_note)
        self.language_combo.currentIndexChanged.connect(self._refresh)
        self.view_combo.currentIndexChanged.connect(self._refresh)
        self._refresh()
        layout.addWidget(self.variant_combo)
        layout.addWidget(self.review_label)

    @property
    def language(self):
        return self.language_combo.currentData() or "en"

    @property
    def view(self):
        return self.view_combo.currentData() or "construction"

    def set_value(self, value, readonly=None, origin=None):
        value = value or ""
        ro = self.readonly if readonly is None else readonly
        note = self.origin if origin is None else origin
        if (value, ro, note) != (
            self.value,
            self.readonly,
            self.origin,
        ) and self.dialog is not None:
            self.dialog.reject()
        self.value, self.readonly, self.origin = value, ro, note
        self._refresh()

    def _refresh(self, *_):
        labels = guide_labels(self.language)
        entry = get_type(self.value, self.language)
        self.setAccessibleName(labels["title"])
        self.language_combo.setAccessibleName(labels["language"])
        blocked = self.view_combo.blockSignals(True)
        for i, key in enumerate(("construction", "measurements")):
            self.view_combo.setItemText(i, labels[key])
        self.view_combo.blockSignals(blocked)
        self.title_label.setText(entry["code"] if entry else labels["title"])
        self.review_label.setText(
            "\n\n".join(entry.get("presentation_notes", [])) if entry else ""
        )
        variants = entry.get("construction_variants", []) if entry else []
        selected = self.variant_combo.currentData() or ""
        blocked_variant = self.variant_combo.blockSignals(True)
        self.variant_combo.clear()
        self.variant_combo.addItem(labels["construction"], "")
        for variant in variants:
            self.variant_combo.addItem(variant["label"], variant["code"])
        self.variant_combo.setCurrentIndex(
            max(0, self.variant_combo.findData(selected))
        )
        self.variant_combo.blockSignals(blocked_variant)
        self.variant_combo.setVisible(bool(variants))
        self.description_label.setText(
            entry["description"]
            if entry
            else (
                f"{labels['unknown']}: {self.value}" if self.value else labels["none"]
            )
        )
        self.origin_label.setText(
            "\n".join(
                p
                for p in (labels["readonly"] if self.readonly else "", self.origin)
                if p
            )
        )
        svg = (
            entry[
                "measurement_svg" if self.view == "measurements" else "construction_svg"
            ]
            if entry
            else None
        )
        if svg:
            if self.view == "construction":
                svg = next(
                    (
                        v["svg"]
                        for v in variants
                        if v["code"] == self.variant_combo.currentData()
                    ),
                    svg,
                )
            self.figure.load(QByteArray(svg.encode("utf-8")))
        self.figure.setVisible(bool(svg) and self.figure.renderer().isValid())
        self.figure.setAccessibleName(entry["alt"] if entry else "")
        self.generic_label.setText(
            entry["generic_note"] if svg else (labels["unavailable"] if entry else "")
        )
        measurement = entry is not None and self.view == "measurements"
        self.locations_label.setText(
            "\n".join(
                f"{loc['key'].upper()}: {loc['label']}" for loc in entry["locations"]
            )
            if measurement
            else ""
        )
        self.note_label.setText(labels["location_note"] if measurement else "")
        self.datasheet_label.setText(labels["check_datasheet"])
        self.compare_button.setText(labels["compare"])
        self.documentation_button.setText(labels["documentation"])
        self.documentation_note.setText(labels["documentation_offline"])

    def open_comparison(self):
        if self.dialog is not None and self.dialog.isVisible():
            self.dialog.raise_()
            return
        if self.dialog is not None:
            self.dialog.deleteLater()
        self.dialog = PumpTypeComparison(self)
        self.dialog.finished.connect(self._restore_focus)
        self.dialog.open()
        self.dialog.type_list.setFocus()

    def _restore_focus(self, _result):
        self.window().activateWindow()
        self.compare_button.setFocus(Qt.FocusReason.OtherFocusReason)

    def closeEvent(self, event):
        if self.dialog is not None:
            self.dialog.reject()
        super().closeEvent(event)


class PumpTypeComparison(QDialog):
    """Explicit draft selection; Qt window modality provides focus confinement."""

    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.setWindowModality(Qt.WindowModality.WindowModal)
        known = get_type(owner.value)
        self.draft = known["code"] if known else ""
        self.confirmed = False
        layout = QVBoxLayout(self)
        self.effective_label = _label("PumpTypeEffective")
        layout.addWidget(self.effective_label)
        self.family_combo = QComboBox(objectName="PumpTypeFamily")
        layout.addWidget(self.family_combo)
        self.type_list = QListWidget(objectName="PumpTypeCandidates")
        self.type_list.setWordWrap(True)
        self.type_list.setMaximumHeight(180)
        layout.addWidget(self.type_list)
        self.preview = PumpTypeGuide(self.draft, parent=self)
        self.preview.compare_button.hide()
        self.preview.figure.setMaximumWidth(720)
        self.preview.figure.setMinimumHeight(240)
        self.language_combo = self.preview.language_combo
        self.view_combo = self.preview.view_combo
        self.language_combo.setCurrentIndex(
            self.language_combo.findData(owner.language)
        )
        self.view_combo.setCurrentIndex(self.view_combo.findData(owner.view))
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.preview)
        layout.addWidget(scroll, 1)
        buttons = QHBoxLayout()
        self.confirm_button = None
        if not owner.readonly:
            self.confirm_button = QPushButton(objectName="PumpTypeConfirm")
            self.confirm_button.setAutoDefault(False)
            self.confirm_button.clicked.connect(self.accept)
            buttons.addWidget(self.confirm_button)
        self.close_button = QPushButton(objectName="PumpTypeCancel")
        self.close_button.setAutoDefault(False)
        self.close_button.clicked.connect(self.reject)
        buttons.addWidget(self.close_button)
        layout.addLayout(buttons)
        self.language_combo.currentIndexChanged.connect(self._translate)
        self.family_combo.currentIndexChanged.connect(self._populate)
        self.type_list.currentItemChanged.connect(self._choose)
        self._translate()
        size = self.screen().availableGeometry().size()
        self.resize(min(720, size.width()), min(760, size.height()))

    def _translate(self, *_):
        labels = guide_labels(self.preview.language)
        self.setWindowTitle(labels["compare"])
        self.setAccessibleName(labels["title"])
        self.effective_label.setText(
            "\n".join(
                p
                for p in (
                    self.owner.value or labels["none"],
                    labels["readonly"] if self.owner.readonly else "",
                    self.owner.origin,
                )
                if p
            )
        )
        family = self.family_combo.currentData() or ""
        blocked = self.family_combo.blockSignals(True)
        self.family_combo.clear()
        self.family_combo.addItem(labels["family_all"], "")
        for code in ("OH", "BB", "VS"):
            entry = next(
                e for e in catalog(self.preview.language) if e["family"] == code
            )
            self.family_combo.addItem(f"{code} — {entry['family_label']}", code)
        self.family_combo.setCurrentIndex(self.family_combo.findData(family))
        self.family_combo.blockSignals(blocked)
        if self.confirm_button is not None:
            self.confirm_button.setText(labels["confirm"])
        self.close_button.setText(labels["close" if self.owner.readonly else "cancel"])
        self.type_list.setAccessibleName(labels["select"])
        self._populate()

    def _populate(self, *_):
        blocked = self.type_list.blockSignals(True)
        self.type_list.clear()
        selected = None
        for entry in catalog(self.preview.language):
            if (
                self.family_combo.currentData()
                and entry["family"] != self.family_combo.currentData()
            ):
                continue
            item = QListWidgetItem(f"{entry['code']} — {entry['description']}")
            item.setData(Qt.ItemDataRole.UserRole, entry["code"])
            item.setToolTip(entry["generic_note"])
            self.type_list.addItem(item)
            if entry["code"] == self.draft:
                selected = item
        self.type_list.setCurrentRow(-1)
        if selected is not None:
            self.type_list.setCurrentItem(selected)
        self.type_list.blockSignals(blocked)
        if self.confirm_button is not None:
            self.confirm_button.setEnabled(
                not self.confirmed
                and get_type(self.draft) is not None
                and self.owner.on_confirm is not None
            )

    def _choose(self, current, _previous):
        if current is not None:
            self.draft = current.data(Qt.ItemDataRole.UserRole)
            self.preview.set_value(self.draft)
        if self.confirm_button is not None:
            self.confirm_button.setEnabled(
                get_type(self.draft) is not None and self.owner.on_confirm is not None
            )

    def accept(self):
        if (
            self.owner.readonly
            or self.confirmed
            or get_type(self.draft) is None
            or self.owner.on_confirm is None
        ):
            return
        self.confirmed = True
        value = self.draft
        super().accept()
        self.owner.on_confirm(value)
