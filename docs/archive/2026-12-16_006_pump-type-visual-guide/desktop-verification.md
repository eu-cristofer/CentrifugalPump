# Desktop verification — 2026-12-03

79 targeted Python tests passed, including 28 required Qt guide/integration tests.
Both node dialogs show the preview, changing/clearing the existing combo preserves
settings omission, and the engine stays Qt-free. Black, mypy, build, leak scan and
whitespace gates pass. Refreshed web wheel, 235 web tests and 11-project parity pass.

A native Windows Qt window was exercised through QTest: OH2 preview, comparison
to BB2, Portuguese/measurement view, Escape, restored focus, inherited-empty
read-only browsing. The comparison screenshot was inspected by the orchestrator.
This records actual rendered-window checks, not human usability feedback.

Desktop uses a keyboard-operable candidate list with a larger adjacent preview,
instead of web cards. Shared descriptions, diagrams and selection semantics agree.
No sensor coordinates or exact subtype cutaways are implied. Documentation opens
only on explicit action; its dedicated page arrives in sprint 5.
