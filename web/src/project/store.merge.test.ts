import { act, renderHook } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { PumpflowDoc } from "../engine/types";
import { docNodes } from "./model";
import { type Action, INITIAL_STATE, type ProjectState, reduce, useProject } from "./store";

const doc = (): PumpflowDoc => ({
  nodes: [
    { id: "fluid-1", kind: "fluid", x: 0, y: 0, settings: { name: "A", lim: [0, 1] } },
    { id: "fluid-2", kind: "fluid", x: 9, y: 0, settings: { name: "A", lim: [0, 1] } },
  ],
  edges: [],
});

const run = (state: ProjectState, ...actions: Action[]) => actions.reduce(reduce, state);
const opened = () => run(INITIAL_STATE, { type: "open", doc: doc(), name: "p" });

const edit = (name: string, at?: number, id = "fluid-1", lim = [0, 1]): Action => ({
  type: "setSettings",
  id,
  settings: { name, lim: [...lim] },
  ...(at === undefined ? {} : { at }),
});

const nameOf = (s: ProjectState) => docNodes(s.doc!)[0]!.settings.name;

describe("undo merge of setSettings", () => {
  it("makes one step of quick edits of the same keys, the window sliding", () => {
    const s = run(opened(), edit("B", 1000), edit("C", 3000), edit("D", 4500));
    expect(s.past).toHaveLength(1);
    expect(nameOf(s)).toBe("D");
    expect(s.dirty).toBe(true);
    const u = reduce(s, { type: "undo" });
    expect(nameOf(u)).toBe("A");
    expect(u.dirty).toBe(false);
    const r = reduce(u, { type: "redo" });
    expect(nameOf(r)).toBe("D");
    expect(r.dirty).toBe(true);
  });

  it.each<[string, Action]>([
    ["more than 2 s later", edit("C", 3001)],
    ["another key", edit("B", 1100, "fluid-1", [0, 2])],
    ["another node", edit("C", 1100, "fluid-2")],
    ["an edit without a time", edit("C")],
  ])("starts a new step for %s", (_what, second) => {
    expect(run(opened(), edit("B", 1000), second).past).toHaveLength(2);
  });

  it("starts a new step after another action", () => {
    const move: Action = { type: "move", moves: [{ id: "fluid-1", x: 1, y: 1 }] };
    expect(run(opened(), edit("B", 1000), move, edit("C", 1100)).past).toHaveLength(3);
  });

  it("does not merge across undo and redo", () => {
    const s = run(opened(), edit("B", 1000), { type: "undo" }, { type: "redo" }, edit("C", 1100));
    expect(s.past).toHaveLength(2);
    const t = run(opened(), edit("B", 1000), { type: "undo" }, edit("C", 1100));
    expect(t.past).toHaveLength(1);
    expect(t.future).toEqual([]);
  });

  it("keeps the saved document reachable by undo", () => {
    const s = run(opened(), edit("B", 1000), { type: "markSaved" }, edit("C", 1100));
    expect(s.past).toHaveLength(2);
    const u = reduce(s, { type: "undo" });
    expect(nameOf(u)).toBe("B");
    expect(u.dirty).toBe(false);
  });
});

describe("useProject", () => {
  afterEach(() => vi.useRealTimers());

  it("stamps the time on settings edits", () => {
    vi.useFakeTimers();
    const { result } = renderHook(() => useProject(null));
    act(() => result.current.dispatch({ type: "open", doc: doc(), name: "p" }));
    act(() => result.current.dispatch(edit("B")));
    act(() => {
      vi.advanceTimersByTime(500);
    });
    act(() => result.current.dispatch(edit("C")));
    expect(result.current.state.past).toHaveLength(1);
  });
});
