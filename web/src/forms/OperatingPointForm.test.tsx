import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { plots, resetPlots } from "../charts/uplotMock";
import type { NodeResult, PumpflowDoc } from "../engine/types";
import { EngineContext } from "./engineContext";
import { fakeEngine } from "./fakeEngine";
import OperatingPointForm from "./OperatingPointForm";

vi.mock("uplot", async () => ({ default: (await import("../charts/uplotMock")).FakePlot }));

beforeEach(resetPlots);
afterEach(cleanup);

const line = { q: [1, 2, 3], head: [30, 20, 10] };
const view = (extrapolated: boolean) => ({
  pump_tag: "T",
  system_name: "System",
  extrapolated,
  point: { q: 2, head: 20, power: 5, eff: 60 },
  data: line,
  pump: line,
  extended: line,
  system: { q: [1, 2, 3], head: [10, 20, 30] },
});

const res = (over: Partial<NodeResult> = {}): NodeResult => ({
  kind: "operating_point",
  state: "ok",
  status: "Q 2.0 m³/h · H 20.0 m",
  badge: null,
  notes: [],
  view: view(false),
  ...over,
});

function mount(r: NodeResult = res()) {
  const dispatch = vi.fn();
  const doc: PumpflowDoc = {
    nodes: [
      {
        id: "operating_point-1",
        kind: "operating_point",
        x: 0,
        y: 0,
        settings: { method: "poly", q_max_factor: 1.5 },
      },
    ],
    edges: [],
  };
  render(
    <EngineContext.Provider value={fakeEngine()}>
      <OperatingPointForm nodeId="operating_point-1" doc={doc} result={r} dispatch={dispatch} />
    </EngineContext.Provider>,
  );
  return dispatch;
}

describe("OperatingPointForm", () => {
  it("shows the solver fields, the result and the chart", async () => {
    mount();
    expect(((await screen.findByLabelText("Search up to")) as HTMLInputElement).value).toBe("1.5");
    expect(screen.getByText("Q 2.0 m³/h · H 20.0 m")).toBeTruthy();
    expect(screen.queryByText(/outside the tested capacity range\.$/)).toBeNull();
    await waitFor(() => expect(plots.length).toBeGreaterThanOrEqual(1));
  });

  it("saves the method and the search factor", async () => {
    const dispatch = mount();
    fireEvent.change(await screen.findByLabelText("Pump head curve"), {
      target: { value: "spline" },
    });
    fireEvent.change(screen.getByLabelText("Search up to"), { target: { value: "2" } });
    await waitFor(
      () =>
        expect(dispatch.mock.calls.at(-1)?.[0]?.settings).toMatchObject({
          method: "spline",
          q_max_factor: 2,
        }),
      { timeout: 2000 },
    );
  });

  it("warns when the point is extrapolated", async () => {
    mount(res({ view: view(true) }));
    expect(
      await screen.findByText("⚠ Operating point is outside the tested capacity range."),
    ).toBeTruthy();
  });

  it("shows the node message and no chart while invalid", async () => {
    mount(res({ state: "invalid", status: "do not intersect", view: {} }));
    expect(await screen.findByText("do not intersect")).toBeTruthy();
    expect(plots).toHaveLength(0);
  });
});
