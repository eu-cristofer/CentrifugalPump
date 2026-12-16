import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { NodeResult, PumpflowDoc } from "../engine/types";
import { EngineContext } from "./engineContext";
import { fakeEngine } from "./fakeEngine";
import PointForm from "./PointForm";

afterEach(cleanup);

const settings = {
  label: "Guarantee",
  mode: "direct",
  q: 800,
  q_unit: "m³/h",
  head: 75,
  head_unit: "m",
  p_suc: 0.5,
  p_dis: 8,
  p_unit: "bar",
  p_ref: "g",
  fluid_choice: "",
  power: 0,
  power_unit: "kW",
  eff: 0,
  eff_unit: "%",
};

const res = (over: Partial<NodeResult> = {}): NodeResult => ({
  kind: "point",
  state: "ok",
  status: "Guarantee · Q=800",
  badge: null,
  notes: [],
  view: { fluids: [], choice: "__default__" },
  ...over,
});

function mount(r: NodeResult = res(), patch: Record<string, unknown> = {}, engine = fakeEngine()) {
  const dispatch = vi.fn();
  const doc: PumpflowDoc = {
    nodes: [{ id: "point-1", kind: "point", x: 0, y: 0, settings: { ...settings, ...patch } }],
    edges: [],
  };
  render(
    <EngineContext.Provider value={engine}>
      <PointForm nodeId="point-1" doc={doc} result={r} dispatch={dispatch} />
    </EngineContext.Provider>,
  );
  return dispatch;
}

const saved = async (dispatch: ReturnType<typeof vi.fn>, want: Record<string, unknown>) =>
  waitFor(() => expect(dispatch.mock.calls.at(-1)?.[0]?.settings).toMatchObject(want), {
    timeout: 2000,
  });

describe("PointForm", () => {
  it("shows the direct-head fields", async () => {
    mount();
    expect(((await screen.findByLabelText("Label")) as HTMLInputElement).value).toBe("Guarantee");
    for (const name of ["Capacity Q", "Head H", "Power P", "Efficiency η"]) {
      expect(screen.getByLabelText(name)).toBeTruthy();
    }
    expect(screen.queryByLabelText("Suction P_suc")).toBeNull();
  });

  it("switches to pressures and offers the wired fluids only", async () => {
    const dispatch = mount(res({ view: { fluids: ["Crude", "Water"], choice: "Crude" } }));
    fireEvent.change(await screen.findByLabelText("Head source"), {
      target: { value: "pressures" },
    });
    expect(screen.getByLabelText("Suction P_suc")).toBeTruthy();
    expect(screen.queryByLabelText("Head H")).toBeNull();
    const fluid = screen.getByLabelText("Fluid") as HTMLSelectElement;
    expect(Array.from(fluid.options).map((o) => o.value)).toEqual(["Crude", "Water"]);
    fireEvent.change(fluid, { target: { value: "Water" } });
    await saved(dispatch, { mode: "pressures", fluid_choice: "Water" });
  });

  it("saves a typed value with its unit", async () => {
    const dispatch = mount();
    fireEvent.change(await screen.findByLabelText("Capacity Q"), { target: { value: "900" } });
    await saved(dispatch, { q: 900, q_unit: "m³/h" });
  });

  it("converts both pressures when the unit of one changes", async () => {
    const engine = fakeEngine();
    engine.unitOptions.mockImplementation(async () => [
      ["bar", "bar"],
      ["psi", "psi"],
    ]);
    engine.convert.mockImplementation(async (v: number) => v * 10);
    const dispatch = mount(res(), { mode: "pressures" }, engine);
    await screen.findByRole("option", { name: "psi" }).catch(() => undefined);
    await waitFor(() =>
      expect(screen.getByLabelText("Suction unit").querySelectorAll("option").length).toBe(2),
    );
    fireEvent.change(screen.getByLabelText("Suction unit"), { target: { value: "psi" } });
    await saved(dispatch, { p_suc: 5, p_dis: 80, p_unit: "psi" });
  });

  it("shifts both pressures when the reference changes", async () => {
    const dispatch = mount(res(), { mode: "pressures" });
    fireEvent.change(await screen.findByLabelText("Discharge reference"), {
      target: { value: "a" },
    });
    await saved(dispatch, { p_suc: 0.5 + 1.01325, p_dis: 8 + 1.01325, p_ref: "a" });
  });

  it("shows the node message while invalid", async () => {
    mount(res({ state: "invalid", status: "Capacity Q must be ≥ 0 m³/h." }));
    expect(await screen.findByText("Capacity Q must be ≥ 0 m³/h.")).toBeTruthy();
  });
});
