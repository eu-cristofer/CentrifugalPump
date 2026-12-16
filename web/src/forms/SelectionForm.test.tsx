import { act, cleanup, fireEvent, render, renderHook, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { NodeResult, PumpflowDoc, SelectionView } from "../engine/types";
import { useProject } from "../project/store";
import { EngineContext } from "./engineContext";
import { fakeEngine } from "./fakeEngine";
import SelectionForm from "./SelectionForm";

afterEach(cleanup);

const view = (over: Partial<SelectionView> = {}): SelectionView => ({
  source: "uploaded",
  curves: 2,
  columns: ["#", "Pump"],
  rows: [
    { cells: ["1", "PUMP-A"], in_por: true },
    { cells: ["2", "PUMP-B"], in_por: false },
  ],
  choice: 0,
  rejections: [],
  load_errors: [],
  ...over,
});

const doc: PumpflowDoc = {
  nodes: [
    {
      id: "selection-1",
      kind: "selection",
      x: 0,
      y: 0,
      settings: { folder: "", duty_q: 100, duty_h: 50, choice: 1 },
    },
  ],
  edges: [],
};

function mount(over: Partial<SelectionView> = {}) {
  const dispatch = vi.fn();
  const engine = fakeEngine();
  const result: NodeResult = {
    kind: "selection",
    state: "ok",
    status: "2 candidate(s)",
    badge: null,
    notes: [],
    view: view(over) as unknown as Record<string, unknown>,
  };
  render(
    <EngineContext.Provider value={engine}>
      <SelectionForm nodeId="selection-1" doc={doc} result={result} dispatch={dispatch} />
    </EngineContext.Provider>,
  );
  return { dispatch, engine };
}

const saved = (dispatch: ReturnType<typeof vi.fn>) =>
  dispatch.mock.calls.map((c) => c[0]).filter((a) => a.type === "setSettings").at(-1)?.settings;

describe("SelectionForm", () => {
  it("asks for the files when none are loaded", async () => {
    mount({ source: "none", curves: 0, rows: [] });
    expect(await screen.findByText("No curve files loaded: pick them above.")).toBeTruthy();
    expect(screen.getByText(/after a page reload, pick them again/)).toBeTruthy();
  });

  it("loads the picked files and asks for a new evaluation", async () => {
    const { dispatch, engine } = mount();
    const input = await screen.findByLabelText("Curve files");
    const file = { name: "A.pumpcurve.json", text: async () => "{}" };
    fireEvent.change(input, { target: { files: [file] } });
    await waitFor(() => expect(dispatch).toHaveBeenCalledWith({ type: "reevaluate" }));
    expect(engine.loadCatalogue).toHaveBeenCalledWith([{ name: "A.pumpcurve.json", text: "{}" }]);
  });

  it("saves the clicked row as the choice", async () => {
    const { dispatch } = mount();
    const second = await screen.findByRole("button", { name: "Choose candidate 2" });
    expect(second.getAttribute("aria-pressed")).toBe("true");
    fireEvent.click(screen.getByText("PUMP-A"));
    await waitFor(() => expect(saved(dispatch)).toMatchObject({ choice: 0, folder: "" }), {
      timeout: 2000,
    });
  });

  it("goes back to the first candidate when the duty changes", async () => {
    const { dispatch } = mount();
    fireEvent.change(await screen.findByLabelText("Capacity Q"), { target: { value: "120" } });
    await waitFor(() => expect(saved(dispatch)).toMatchObject({ duty_q: 120, choice: 0 }), {
      timeout: 2000,
    });
  });

  it("lists the unreadable files and the rejections", async () => {
    mount({ load_errors: ["bad.pumpcurve.json: invalid JSON"], rejections: ["C (trim): no"] });
    expect(await screen.findByText("bad.pumpcurve.json: invalid JSON")).toBeTruthy();
    expect(screen.getByText("C (trim): no")).toBeTruthy();
  });
});

describe("reevaluate", () => {
  it("evaluates again without touching the document", async () => {
    const engine = { evaluate: vi.fn(async () => ({ nodes: {}, errors: [] })) };
    const { result } = renderHook(() => useProject(engine));
    act(() => result.current.dispatch({ type: "open", doc, name: "a.pumpflow" }));
    await waitFor(() => expect(engine.evaluate).toHaveBeenCalledTimes(1));
    act(() => result.current.dispatch({ type: "reevaluate" }));
    await waitFor(() => expect(engine.evaluate).toHaveBeenCalledTimes(2));
    expect(result.current.state.doc).toBe(doc);
    expect(result.current.state.dirty).toBe(false);
  });
});
