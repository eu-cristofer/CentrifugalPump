.. meta::
   :description: API reference for PumpFlow: Qt-free engine, library binding, browser API, persistence, headless export and node logic.

``pumpflow`` — visual workbench
===============================

``pumpflow`` is the PumpFlow workbench: the desktop PySide6 node canvas and,
through :mod:`pumpflow.webapi` running under Pyodide, the browser app. It
re-implements no physics: ``pumpflow.binding`` is the only adapter into the
``pump`` library.

Qt (``PySide6``) is mocked during the docs build. Nodes import Qt only inside
``create_dialog`` (``tests/test_qt_free_engine.py`` guards this), so the logic
on these pages is documented without Qt.

Engine
------

The Qt-free graph shared by the desktop canvas, the headless export, the tests
and the web app: ordering and evaluating the node graph.

.. automodule:: pumpflow.engine

Typed signals & sample data
---------------------------

The immutable payloads that flow along canvas links, carrying ``pump`` objects
and Pint quantities, plus a seeded single-pump dataset used as a fixture.

.. automodule:: pumpflow.signals

.. automodule:: pumpflow.sample_data

Adapter to the library
----------------------

The binding adapts signal payloads to the ``pump`` constructors and reads the
results back. Every public name is re-exported, so ``from pumpflow.binding
import X`` works for anything below. Pressures are handled as
:class:`~pump.utilities.pressure.Pressure` values.

.. automodule:: pumpflow.binding.curves

.. automodule:: pumpflow.binding.acceptance

.. automodule:: pumpflow.binding.reports

.. automodule:: pumpflow.binding.engineering

.. automodule:: pumpflow.binding.summary

Browser API
-----------

The plain-JSON boundary between Python and the browser front end: the browser
never computes, it only calls these functions.

.. automodule:: pumpflow.webapi

Persistence
-----------

The data-exchange JSON and the ``.pumpflow`` project file, with schema
migration.

.. automodule:: pumpflow.persistence

Headless export
---------------

Exports a ``.pumpflow`` project to Word, LaTeX, PDF or HTML from the command
line, without the GUI.

.. automodule:: pumpflow.export_cli

Node logic
----------

The Qt-agnostic base of every widget node, and the registry that maps a node
``kind`` to its class.

.. automodule:: pumpflow.nodes.base

.. automodule:: pumpflow.nodes.registry
