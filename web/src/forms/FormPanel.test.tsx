import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeAll, beforeEach, describe, expect, it, vi } from "vitest";
import type { EvaluateResult, PumpflowDoc } from "../engine/types";
import { CATALOG } from "../project/catalog.fixture";
import { PANEL_WIDTH_KEY } from "../ui/panelWidth";
import { fakeEngine } from "./fakeEngine";
import FormPanel from "./FormPanel";

// jsdom may lack PointerEvent; without it fireEvent drops clientX.
beforeAll(() => {
  if (typeof window.PointerEvent === "undefined") {
    class PointerEventStub extends MouseEvent {
      pointerId: number;
      constructor(type: string, init: PointerEventInit = {}) {
        super(type, init);
        this.pointerId = init.pointerId ?? 1;
      }
    }
    (window as unknown as { PointerEvent: unknown }).PointerEvent = PointerEventStub;
  }
});

beforeEach(() => {
  localStorage.clear();
  window.innerWidth = 1600;
});

afterEach(cleanup);

const doc = (kind: string): PumpflowDoc => ({
  nodes: [{ id: `${kind}-1`, kind, x: 0, y: 0, settings: { tag: "T" } }],
  edges: [],
});

const result = (kind: string): EvaluateResult => ({
  nodes: {
    [`${kind}-1`]: {
      kind,
      state: "ok",
      status: "B-1 · 833 m³/h",
      badge: ["OK", "ok"],
      notes: [],
      view: {},
    },
  },
  errors: [],
});

function show(kind: string, onClose = vi.fn()) {
  render(
    <FormPanel
      engine={fakeEngine()}
      doc={doc(kind)}
      catalog={CATALOG}
      result={result(kind)}
      nodeId={`${kind}-1`}
      dispatch={vi.fn()}
      onClose={onClose}
    />,
  );
  return onClose;
}

describe("FormPanel", () => {
  it("says to use the desktop app for a kind without a web form", () => {
    show("future_kind");
    expect(screen.getByText("Edit this node in the desktop app.")).toBeTruthy();
  });

  it("shows the title bar, the node id and the status line", () => {
    show("future_kind");
    expect(screen.getByText("future_kind-1")).toBeTruthy();
    expect(screen.getByText("OK")).toBeTruthy();
    expect(screen.getByText("B-1 · 833 m³/h")).toBeTruthy();
  });

  it("closes with the button and with Esc", () => {
    const onClose = show("selection");
    fireEvent.click(screen.getByRole("button", { name: "Close" }));
    fireEvent.keyDown(window, { key: "Escape" });
    expect(onClose).toHaveBeenCalledTimes(2);
  });

  it.each([
    ["test_points", "Pump TAG"],
    ["correction", "Fit degree"],
    ["curve_fit", "Polynomial degree"],
    ["compliance", /awaiting inputs/],
    ["performance_plot", /Polynomial curve/],
    ["explore_plot", /Nothing to plot yet/],
    ["npsh", "Pump TAG"],
    ["mechanical_run", "Pump TAG"],
    ["mechanical_run_check", /awaiting a log/],
    ["markdown_note", "Markdown"],
    ["report_export", "Language"],
    ["point", "Head source"],
    ["trim", "Target diameter"],
    ["system_curve", "Name"],
    ["operating_point", "Pump head curve"],
    ["selection", "Capacity Q"],
  ])("routes %s to its form", async (kind, marker) => {
    show(kind);
    expect(
      await (typeof marker === "string" ? screen.findByLabelText(marker) : screen.findByText(marker)),
    ).toBeTruthy();
  });

  it("routes rated_point to its form", async () => {
    show("rated_point");
    expect(await screen.findByLabelText("Service TAG")).toBeTruthy();
  });
});

const handle = () => screen.getByRole("separator", { name: "Resize panel" });
const panelWidth = () =>
  (document.querySelector(".form-panel") as HTMLElement).style.getPropertyValue("--form-panel-width");

describe("FormPanel resize handle", () => {
  it("is a vertical separator with its aria values", () => {
    show("selection");
    const h = handle();
    expect(h.getAttribute("aria-orientation")).toBe("vertical");
    expect(h.getAttribute("aria-valuemin")).toBe("320");
    expect(h.getAttribute("aria-valuemax")).toBe("960");
    expect(h.getAttribute("aria-valuenow")).toBe("420");
    expect(h.getAttribute("tabindex")).toBe("0");
    expect(panelWidth()).toBe("420px");
  });

  it("widens with ArrowLeft, narrows with ArrowRight and saves", () => {
    show("selection");
    fireEvent.keyDown(handle(), { key: "ArrowLeft" });
    expect(panelWidth()).toBe("436px");
    expect(localStorage.getItem(PANEL_WIDTH_KEY)).toBe("436");
    fireEvent.keyDown(handle(), { key: "ArrowRight" });
    expect(panelWidth()).toBe("420px");
  });

  it("steps 64 px with Shift", () => {
    show("selection");
    fireEvent.keyDown(handle(), { key: "ArrowLeft", shiftKey: true });
    expect(panelWidth()).toBe("484px");
    expect(localStorage.getItem(PANEL_WIDTH_KEY)).toBe("484");
  });

  it("goes to the limits with Home and End", () => {
    show("selection");
    fireEvent.keyDown(handle(), { key: "Home" });
    expect(panelWidth()).toBe("320px");
    fireEvent.keyDown(handle(), { key: "End" });
    expect(panelWidth()).toBe("960px");
  });

  it("resets to 420 with Enter and with a double-click", () => {
    show("selection");
    fireEvent.keyDown(handle(), { key: "ArrowLeft", shiftKey: true });
    fireEvent.keyDown(handle(), { key: "Enter" });
    expect(panelWidth()).toBe("420px");
    expect(localStorage.getItem(PANEL_WIDTH_KEY)).toBe("420");
    fireEvent.keyDown(handle(), { key: "End" });
    fireEvent.doubleClick(handle());
    expect(panelWidth()).toBe("420px");
    expect(localStorage.getItem(PANEL_WIDTH_KEY)).toBe("420");
  });

  it("changes the width by a pointer drag and saves it at the end", () => {
    show("selection");
    fireEvent.pointerDown(handle(), { clientX: 1000, pointerId: 1 });
    fireEvent.pointerMove(handle(), { clientX: 900, pointerId: 1 });
    expect(panelWidth()).toBe("520px");
    expect(localStorage.getItem(PANEL_WIDTH_KEY)).toBeNull();
    fireEvent.pointerMove(handle(), { clientX: 5000, pointerId: 1 });
    expect(panelWidth()).toBe("320px");
    fireEvent.pointerMove(handle(), { clientX: 900, pointerId: 1 });
    fireEvent.pointerUp(handle(), { clientX: 900, pointerId: 1 });
    expect(localStorage.getItem(PANEL_WIDTH_KEY)).toBe("520");
    fireEvent.pointerMove(handle(), { clientX: 800, pointerId: 1 });
    expect(panelWidth()).toBe("520px");
  });

  it("applies the saved width on mount", () => {
    localStorage.setItem(PANEL_WIDTH_KEY, "600");
    show("selection");
    expect(panelWidth()).toBe("600px");
    expect(handle().getAttribute("aria-valuenow")).toBe("600");
  });

  it("re-clamps the width when the window shrinks", () => {
    localStorage.setItem(PANEL_WIDTH_KEY, "900");
    show("selection");
    expect(panelWidth()).toBe("900px");
    window.innerWidth = 1000;
    fireEvent(window, new Event("resize"));
    expect(panelWidth()).toBe("600px");
    expect(handle().getAttribute("aria-valuemax")).toBe("600");
  });
});
