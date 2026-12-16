import { describe, expect, it } from "vitest";
import type { ExplorerView } from "../engine/types";
import { PALETTE, buildExplorerPanels, datasetToken } from "./explorerPanels";

const view: ExplorerView = {
  models: [
    {
      index: 0,
      label: "A",
      pump_tag: "P-1",
      poly: { q: [1, 2, 3], head: [30, 20, 10], power: [1, 2, 3], eff: [10, 20, 30] },
      spline: { q: [1, 2, 3], head: [31, 21, 11], power: [1, 2, 3], eff: [10, 20, 30] },
    },
    {
      index: 1,
      label: "B",
      pump_tag: "P-2",
      poly: { q: [2, 3, 4], head: [25, 15, 5], power: [2, 3, 4], eff: null },
      spline: null,
    },
  ],
  testsets: [{ label: "T", q: [2, 4], head: [22, 6], power: [1, 2], eff: [10, null] }],
  corrected: [{ label: "C", q: [3], head: [14], power: [3], eff: [20] }],
  points: [
    { label: "G", q: 3, head: 12, power: 2.5, eff: 40 },
    { label: "H", q: 4, head: 8, power: null, eff: null },
  ],
  rated_q: 3,
  span: [1, 4],
  readout: { q: 2.5, rows: [] },
};

describe("buildExplorerPanels", () => {
  const panels = buildExplorerPanels(view);

  it("builds the head, power and efficiency panels", () => {
    expect(panels.map((p) => p.key)).toEqual(["head", "power", "efficiency"]);
    expect(panels.map((p) => p.yLabel)).toEqual(["Head (m)", "Power (kW)", "Efficiency (%)"]);
  });

  it("orders series, labels, tokens and styles: models, test sets, corrected", () => {
    const head = panels[0]!;
    expect(head.series.map((s) => s.label)).toEqual(["A", "A spline", "B", "T", "C"]);
    expect(head.series.map((s) => s.style)).toEqual(["line", "dashed", "line", "markers", "hollow"]);
    expect(head.series.map((s) => s.token)).toEqual([
      "--chart-head",
      "--chart-head",
      "--chart-power",
      "--chart-head",
      "--chart-power",
    ]);
    expect(head.data).toHaveLength(head.series.length + 1);
  });

  it("aligns fits on different grids onto one x grid with nulls outside each range", () => {
    const head = panels[0]!;
    expect(head.data[0]).toEqual([1, 2, 3, 4]);
    expect(head.data[1]).toEqual([30, 20, 10, null]); // A
    expect(head.data[3]).toEqual([null, 25, 15, 5]); // B
    expect(head.data[4]).toEqual([null, 22, null, 6]); // T at its own points only
  });

  it("drops a missing quantity and keeps a missing value null", () => {
    const eff = panels[2]!;
    expect(eff.series.map((s) => s.label)).toEqual(["A", "A spline", "T", "C"]); // B has no η
    const t = eff.data[eff.series.findIndex((s) => s.label === "T") + 1]!;
    expect(t).toEqual([null, 10, null, null]);
  });

  it("marks points (when known), the rated flow and the readout flow", () => {
    const head = panels[0]!.marks;
    expect(head.filter((m) => m.shape === "diamond")).toHaveLength(2);
    expect(head).toContainEqual({ x: 3, shape: "line" });
    expect(head).toContainEqual({ x: 2.5, shape: "line", variant: "readout" });
    expect(panels[1]!.marks.filter((m) => m.shape === "diamond")).toHaveLength(1);
  });

  it("omits the readout line for null and follows an explicit readout flow", () => {
    expect(buildExplorerPanels(view, null)[0]!.marks.some((m) => m.variant === "readout")).toBe(false);
    expect(buildExplorerPanels(view, 3.5)[0]!.marks).toContainEqual({
      x: 3.5,
      shape: "line",
      variant: "readout",
    });
  });
});

describe("datasetToken", () => {
  it("cycles through the six palette tokens", () => {
    expect(PALETTE).toHaveLength(6);
    expect(datasetToken(0)).toBe("--chart-head");
    expect(datasetToken(5)).toBe("--chart-series-6");
    expect(datasetToken(6)).toBe("--chart-head");
  });
});
