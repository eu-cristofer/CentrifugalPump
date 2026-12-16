import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { plots, resetPlots } from "../charts/uplotMock";
import type { NodeResult, PumpflowDoc } from "../engine/types";
import { EngineContext } from "./engineContext";
import ExplorePlotForm from "./ExplorePlotForm";
import { fakeEngine } from "./fakeEngine";

vi.mock("uplot", async () => ({ default: (await import("../charts/uplotMock")).FakePlot }));

beforeEach(resetPlots);
afterEach(cleanup);

const curve = { q: [1, 2, 3], head: [30, 20, 10], power: [1, 2, 3], eff: [10, 20, 15] };

const res = (view: NodeResult["view"], status = "2 pts · 1 curves"): NodeResult => ({
  kind: "explore_plot",
  state: "ok",
  status,
  badge: null,
  notes: [],
  view,
});

const full = res({
  models: [{ index: 0, label: "P-9002A fit", pump_tag: "P-9002A", poly: curve, spline: curve }],
  testsets: [{ label: "P-9002A data", ...curve }],
  corrected: [],
  points: [{ label: "Guarantee", q: 833, head: 73, power: 252, eff: 61 }],
  rated_q: 833,
  span: [1, 3],
  readout: {
    q: 833,
    rows: [
      {
        label: "P-9002A @ 1750 rpm",
        q: 833,
        head: 73.54110095296038,
        power: null,
        eff: 60.346345734456975,
        d_head: "+0.7",
        d_power: "—",
        d_eff: "—",
      },
    ],
  },
});

function mount(r: NodeResult, settings: Record<string, unknown> = {}, dispatch = vi.fn()) {
  const doc: PumpflowDoc = {
    nodes: [{ id: "explore_plot-1", kind: "explore_plot", x: 0, y: 0, settings }],
    edges: [],
  };
  render(
    <EngineContext.Provider value={fakeEngine()}>
      <ExplorePlotForm nodeId="explore_plot-1" doc={doc} result={r} dispatch={dispatch} />
    </EngineContext.Provider>,
  );
  return dispatch;
}

describe("ExplorePlotForm", () => {
  it("draws three charts and the readout table", async () => {
    mount(full);
    const table = await screen.findByRole("table", { name: "Readout" });
    await waitFor(() => expect(plots.length).toBeGreaterThanOrEqual(3));
    expect(plots.slice(-3).map((p) => p.opts.axes?.[0]?.show)).toEqual([false, false, true]);
    const row = within(table).getByText("P-9002A @ 1750 rpm").closest("tr")!;
    const text = Array.from(row.querySelectorAll("td")).map((c) => c.textContent);
    expect(text).toEqual(["P-9002A @ 1750 rpm", "833.0", "73.54", "—", "60.3", "+0.7", "—", "—"]);
  });

  it("starts the flow field from the view's readout flow", async () => {
    mount(full);
    expect(((await screen.findByLabelText("Readout flow Q")) as HTMLInputElement).value).toBe("833");
  });

  it("saves the readout flow and its unit after the debounce", async () => {
    const dispatch = mount(full);
    fireEvent.change(await screen.findByLabelText("Readout flow Q"), { target: { value: "900" } });
    await waitFor(() => expect(dispatch).toHaveBeenCalled(), { timeout: 2000 });
    const call = dispatch.mock.calls.at(-1)![0];
    expect(call.type).toBe("setSettings");
    expect(call.settings).toMatchObject({ readout_q: 900, readout_q_unit: "m³/h" });
  });

  it("shows the node status in a banner and no chart while idle", async () => {
    mount(res({}, "Waiting for models"));
    expect(await screen.findByText(/Nothing to plot yet\. Waiting for models/)).toBeTruthy();
    expect(plots).toHaveLength(0);
  });

  it("shows a view error as an error banner", async () => {
    mount(res({ error: "boom" }));
    expect(await screen.findByText(/boom/)).toBeTruthy();
    expect(plots).toHaveLength(0);
  });
});
