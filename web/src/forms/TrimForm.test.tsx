import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { plots, resetPlots } from "../charts/uplotMock";
import type { NodeResult, PumpflowDoc } from "../engine/types";
import { EngineContext } from "./engineContext";
import { fakeEngine } from "./fakeEngine";
import TrimForm from "./TrimForm";

vi.mock("uplot", async () => ({ default: (await import("../charts/uplotMock")).FakePlot }));

beforeEach(resetPlots);
afterEach(cleanup);

const block = { q: [1, 2, 3], head: [30, 20, 10], power: [1, 2, 3], eff: [10, 20, 15] };
const curve = { points: block, poly: block };

const res = (over: Partial<NodeResult> = {}): NodeResult => ({
  kind: "trim",
  state: "ok",
  status: "T · D = 125.0 mm",
  badge: null,
  notes: [],
  view: {
    pump_tag: "T",
    result_text: "D = 125.00 mm (reference 128.00 mm) · trim -2.34 %",
    notes: ["beyond max trim (1 %)"],
    rated: { q: 2, head: 19 },
    reference: curve,
    trimmed: curve,
    before_after: [
      {
        measured: { q: 100, head: 50, power: 20, eff: 60 },
        corrected: { q: 98, head: 48, power: 19, eff: 60 },
      },
    ],
  },
  ...over,
});

function mount(r: NodeResult = res()) {
  const dispatch = vi.fn();
  const doc: PumpflowDoc = {
    nodes: [
      {
        id: "trim-1",
        kind: "trim",
        x: 0,
        y: 0,
        settings: { mode: "target", d_target: 125, d_target_unit: "mm", max_trim_pct: 5 },
      },
    ],
    edges: [],
  };
  render(
    <EngineContext.Provider value={fakeEngine()}>
      <TrimForm nodeId="trim-1" doc={doc} result={r} dispatch={dispatch} />
    </EngineContext.Provider>,
  );
  return dispatch;
}

const saved = async (dispatch: ReturnType<typeof vi.fn>, want: Record<string, unknown>) =>
  waitFor(() => expect(dispatch.mock.calls.at(-1)?.[0]?.settings).toMatchObject(want), {
    timeout: 2000,
  });

describe("TrimForm", () => {
  it("shows the fields, the result, the notes, three charts and the table", async () => {
    mount();
    expect(((await screen.findByLabelText("Target diameter")) as HTMLInputElement).value).toBe(
      "125",
    );
    expect(screen.getByText("D = 125.00 mm (reference 128.00 mm) · trim -2.34 %")).toBeTruthy();
    expect(screen.getByText("⚠ beyond max trim (1 %)")).toBeTruthy();
    await waitFor(() => expect(plots.length).toBeGreaterThanOrEqual(3));
    const table = screen.getByRole("table", { name: "Reference and trimmed points" });
    expect(within(table).getByText("reference")).toBeTruthy();
    expect(within(table).getByText("trimmed")).toBeTruthy();
  });

  it("disables the target diameter in duty mode and saves the mode", async () => {
    const dispatch = mount();
    fireEvent.change(await screen.findByLabelText("Mode"), { target: { value: "duty" } });
    expect((screen.getByLabelText("Target diameter") as HTMLInputElement).disabled).toBe(true);
    await saved(dispatch, { mode: "duty" });
  });

  it("saves the target diameter and the max trim", async () => {
    const dispatch = mount();
    fireEvent.change(await screen.findByLabelText("Target diameter"), { target: { value: "120" } });
    fireEvent.change(screen.getByLabelText("Max trim"), { target: { value: "8" } });
    await saved(dispatch, { d_target: 120, d_target_unit: "mm", max_trim_pct: 8 });
  });

  it("shows the node message and no chart while invalid", async () => {
    mount(res({ state: "invalid", status: "Target diameter must be > 0", view: {} }));
    expect(await screen.findByText("Target diameter must be > 0")).toBeTruthy();
    expect(plots).toHaveLength(0);
  });

  it("shows no error banner while idle", async () => {
    mount(res({ state: "idle", status: "Waiting for rated point", view: {} }));
    await screen.findByLabelText("Mode");
    expect(screen.queryByRole("alert")).toBeNull();
  });
});
