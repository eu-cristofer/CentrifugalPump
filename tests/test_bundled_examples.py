"""The welcome-screen examples load and evaluate; the pump-type ones say their type."""

import json

import pytest

from pumpflow import webapi
from pumpflow.examples import BUNDLED, available


def test_every_bundled_example_file_exists():
    assert len(available()) == len(BUNDLED)


@pytest.mark.parametrize("pump_type", ["BB2", "BB5", "OH6"])
def test_pump_type_example_states_its_type(pump_type):
    (entry,) = [e for e in webapi.examples() if e["title"].startswith(pump_type)]
    doc = entry["doc"] if isinstance(entry["doc"], dict) else json.loads(entry["doc"])
    nodes = {n["kind"]: n["settings"] for n in doc["nodes"]}
    assert nodes["rated_point"]["pump_type"] == pump_type


@pytest.mark.parametrize("pump_type", ["BB5", "OH6"])
def test_pump_type_example_has_a_mechanical_run(pump_type):
    (entry,) = [e for e in webapi.examples() if e["title"].startswith(pump_type)]
    doc = entry["doc"] if isinstance(entry["doc"], dict) else json.loads(entry["doc"])
    nodes = {n["kind"]: n["settings"] for n in doc["nodes"]}
    assert nodes["rated_point"]["pump_type"] == pump_type
    assert nodes["mechanical_run"]["rows"]
    assert "mechanical_run_check" in nodes
