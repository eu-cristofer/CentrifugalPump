import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { plots, resetPlots } from "../charts/uplotMock";
import type { NodeResult, PumpflowDoc } from "../engine/types";
import { EngineContext } from "./engineContext";
import { fakeEngine } from "./fakeEngine";
import SystemCurveForm from "./SystemCurveForm";

vi.mock("uplot", async () => ({ default: (await import("../charts/uplotMock")).FakePlot }));

beforeEach(resetPlots);
afterEach(cleanup);

const res = (over: Partial<NodeResult> = {}): NodeResult => ({
  kind: "system_curve",
  state: "ok",
  status: "System · static 20.0 m",
  badge: null,
  notes: [],
  view: {
    fluids: ["Crude"],
    choice: "Crude",
    curve: { q: [0, 100, 200], head: [20, 21, 24] },
    points: null,
  },
  ...over,
});

function mount(r: NodeResult = res()) {
  const dispatch = vi.fn();
  const doc: PumpflowDoc = {
    nodes: [
      {
        id: "system_curve-1",
        kind: "system_curve",
        x: 0,
        y: 0,
        settings: { mode: "static_k", name: "System", static: 20, static_unit: "m", k: 0.0001 },
      },
    ],
    edges: [],
  };
  render(
    <EngineContext.Provider value={fakeEngine()}>
      <SystemCurveForm nodeId="system_curve-1" doc={doc} result={r} dispatch={dispatch} />
    </EngineContext.Provider>,
  );
  return dispatch;
}

const saved = async (dispatch: ReturnType<typeof vi.fn>, want: Record<string, unknown>) =>
  waitFor(() => expect(dispatch.mock.calls.at(-1)?.[0]?.settings).toMatchObject(want), {
    timeout: 2000,
  });

describe("SystemCurveForm", () => {
  it("shows the static + k fields, the result and the chart", async () => {
    mount();
    for (const name of ["Name", "Static head", "k", "Exponent n"]) {
      expect(await screen.findByLabelText(name)).toBeTruthy();
    }
    expect(screen.queryByLabelText("Q₁")).toBeNull();
    expect(screen.queryByLabelText("Pipe length")).toBeNull();
    expect(screen.getByText("System · static 20.0 m")).toBeTruthy();
    await waitFor(() => expect(plots.length).toBeGreaterThanOrEqual(1));
  });

  it("shows the two points", async () => {
    const dispatch = mount();
    fireEvent.change(await screen.findByLabelText("Mode"), { target: { value: "two_points" } });
    expect(screen.queryByLabelText("Static head")).toBeNull();
    fireEvent.change(screen.getByLabelText("Q₁"), { target: { value: "120" } });
    await saved(dispatch, { mode: "two_points", q1: 120, q1_unit: "m³/h" });
  });

  it("shows the pipe data with water first in the fluid list", async () => {
    const dispatch = mount();
    fireEvent.change(await screen.findByLabelText("Mode"), { target: { value: "pipe" } });
    for (const name of ["Pipe length", "Inner diameter", "Roughness ε", "Σ K (minor losses)"]) {
      expect(screen.getByLabelText(name)).toBeTruthy();
    }
    const fluid = screen.getByLabelText("Fluid") as HTMLSelectElement;
    expect(Array.from(fluid.options).map((o) => o.textContent)).toEqual([
      "Water at 20 °C",
      "Crude",
    ]);
    fireEvent.change(fluid, { target: { value: "__default__" } });
    await saved(dispatch, { mode: "pipe", fluid_choice: "__default__" });
  });

  it("saves k and ignores an exponent outside the range", async () => {
    const dispatch = mount();
    fireEvent.change(await screen.findByLabelText("Exponent n"), { target: { value: "9" } });
    fireEvent.change(screen.getByLabelText("k"), { target: { value: "0.0002" } });
    await saved(dispatch, { k: 0.0002 });
    expect(dispatch.mock.calls.at(-1)![0].settings.exponent).toBeUndefined();
  });

  it("shows the node message and no chart while invalid", async () => {
    mount(
      res({ state: "invalid", status: "bad points", view: { fluids: [], choice: "__default__" } }),
    );
    expect(await screen.findByText("bad points")).toBeTruthy();
    expect(plots).toHaveLength(0);
  });
});
