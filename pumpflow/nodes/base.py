"""
Qt-agnostic base class for the logic of a workbench node.

The Qt-agnostic logic of a widget node.  A node declares typed input/output
ports, owns its ``settings`` dict, and implements :meth:`compute` — which reads
the payloads gathered from upstream and returns a ``{output_port: payload}``
dict.  It also sets a one-line :attr:`status` and a :attr:`state`
(``idle`` / ``ok`` / ``invalid`` / ``error`` / ``reject``) that the canvas node
renders (UI_SPEC §3).  Nodes that judge something also set :attr:`badge`, the
verdict pill painted on the canvas (``(text, tone)``, tone ``ok`` / ``fail`` /
``warn``), and :attr:`badge_notes` (``PROVISIONAL``, ``OVERRIDDEN``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class PortSpec:
    name: str
    signal_type: str
    multi: bool = False


class BaseNode:
    """Logic of one canvas node, independent of Qt.

    Subclasses override the class-level metadata: ``kind`` (registry key),
    ``title``, ``glyph``, ``is_source`` (node has no upstream inputs) and the
    ``inputs`` / ``outputs`` lists of :class:`PortSpec`.

    Each instance owns a ``settings`` dict (seeded by
    :meth:`default_settings`, saved by :meth:`serialize_settings`) and
    implements :meth:`compute`, which maps gathered input payloads to
    ``{output_port: payload}``.  After a run the node exposes ``status``
    (one-line text), ``state`` (``idle`` / ``ok`` / ``invalid`` / ``error`` /
    ``reject``) and, for judging nodes, ``badge`` and ``badge_notes``.

    :meth:`create_dialog` is the only place a node touches Qt; it imports Qt
    locally, so the rest of the class runs headless.
    """

    # class-level metadata (overridden by subclasses)
    kind: str = "base"
    title: str = "Node"
    glyph: str = "•"
    is_source: bool = False
    inputs: List[PortSpec] = []
    outputs: List[PortSpec] = []

    def __init__(self):
        self.node_id: str = ""
        self.settings: Dict = self.default_settings()
        self.outputs_cache: Dict[str, object] = {}
        self.status: str = "Not configured"
        self.state: str = "idle"
        self.error: str = ""
        self.badge: Optional[tuple] = None  # (text, tone): canvas verdict pill
        self.badge_notes: tuple = ()  # qualifier chips beside the pill
        self.item = None  # set by NodeItem

    # -- overridable -------------------------------------------------------
    def default_settings(self) -> Dict:
        return {}

    def compute(self, inputs: Dict[str, list]) -> Dict[str, object]:
        """Return ``{output_port_name: payload}``.  Override me."""
        return {}

    def port_label(self, name: str) -> str:
        return name

    def create_dialog(self, parent, on_change):
        """Return a configured ``QDialog`` (or ``None`` if the node has none)."""
        return None

    # -- runtime -----------------------------------------------------------
    def run(self, inputs: Dict[str, list]) -> None:
        self.error = ""
        self.badge = None
        self.badge_notes = ()
        outputs = self.compute(inputs) or {}
        self.outputs_cache = outputs

    def set_error(self, message: str) -> None:
        self.error = message
        self.status = message
        self.state = "error"
        self.badge = None
        self.badge_notes = ()
        self.outputs_cache = {}

    def set_badge(self, text: str, tone: str, provisional=False, overridden=False):
        """Set the canvas verdict pill (tone ``ok`` / ``fail`` / ``warn``)."""
        self.badge = (text, tone)
        notes = []
        if overridden:
            notes.append("OVERRIDDEN")
        if provisional:
            notes.append("PROVISIONAL")
        self.badge_notes = tuple(notes)

    def emit_nothing(self, status: str, state: str = "invalid") -> Dict[str, object]:
        """Helper: clear outputs and show an amber/idle status (UI_SPEC §7)."""
        self.status = status
        self.state = state
        return {}

    # -- helpers for gathering single upstream payloads --------------------
    @staticmethod
    def first(inputs: Dict[str, list], name: str):
        items = inputs.get(name) or []
        return items[0] if items else None

    @staticmethod
    def all_of(inputs: Dict[str, list], name: str) -> list:
        return list(inputs.get(name) or [])

    # -- persistence -------------------------------------------------------
    def serialize_settings(self) -> Dict:
        """Plain-JSON view of ``settings`` for ``.pumpflow`` (override if needed)."""
        return dict(self.settings)

    def load_settings(self, data: Dict) -> None:
        self.settings.update(data or {})
