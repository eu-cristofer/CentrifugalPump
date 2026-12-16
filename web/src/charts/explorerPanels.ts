import type { ChartData, ChartMark, ChartSeries } from "./Chart";
import { type PanelSpec, alignExact, alignLine, unionX } from "./panels";
import type { ExplorerCurve, ExplorerView } from "../engine/types";

/** The desktop `_PALETTE` (pumpflow/nodes/explore_plot.py): dataset i is drawn in PALETTE[i % 6]. */
export const PALETTE = [
  "--chart-head",
  "--chart-power",
  "--chart-efficiency",
  "--chart-series-4",
  "--chart-series-5",
  "--chart-series-6",
] as const;

/** Token of dataset `i` (models: their index; test sets: i; corrected sets: test sets + i). */
export function datasetToken(i: number): string {
  return PALETTE[((i % PALETTE.length) + PALETTE.length) % PALETTE.length]!;
}

type Field = "head" | "power" | "eff";
const PANELS: Array<{ key: PanelSpec["key"]; f: Field; label: string; height: number }> = [
  { key: "head", f: "head", label: "Head (m)", height: 210 },
  { key: "power", f: "power", label: "Power (kW)", height: 140 },
  { key: "efficiency", f: "eff", label: "Efficiency (%)", height: 150 },
];

/**
 * The three stacked panels (H, P, η) of the Performance Explorer on one shared x grid.
 * Python supplies every number; this only aligns the layers.  `readoutQ` defaults to the
 * view's readout flow; pass null for no readout line.
 */
export function buildExplorerPanels(
  view: ExplorerView,
  readoutQ: number | null | undefined = view.readout?.q ?? null,
): PanelSpec[] {
  const blocks: Array<ExplorerCurve | null | undefined> = [
    ...view.models.flatMap((m) => [m.poly, m.spline]),
    ...view.testsets,
    ...view.corrected,
  ];
  const xs = unionX(...blocks.map((b) => b?.q));
  return PANELS.map(({ key, f, label, height }) => {
    const data: ChartData = [xs];
    const series: ChartSeries[] = [];
    for (const m of view.models) {
      const token = datasetToken(m.index);
      const poly = m.poly[f];
      if (poly) {
        data.push(alignLine(xs, m.poly.q, poly));
        series.push({ label: m.label, token, style: "line" });
      }
      const spl = m.spline?.[f];
      if (m.spline && spl) {
        data.push(alignLine(xs, m.spline.q, spl));
        series.push({ label: `${m.label} spline`, token, style: "dashed" });
      }
    }
    view.testsets.forEach((t, i) => {
      const y = t[f];
      if (!y) return;
      data.push(alignExact(xs, t.q, y));
      series.push({ label: t.label, token: datasetToken(i), style: "markers" });
    });
    view.corrected.forEach((c, i) => {
      const y = c[f];
      if (!y) return;
      data.push(alignExact(xs, c.q, y));
      series.push({
        label: c.label,
        token: datasetToken(view.testsets.length + i),
        style: "hollow",
      });
    });
    const marks: ChartMark[] = [];
    for (const p of view.points) {
      const v = p[f];
      if (v !== null && v !== undefined) marks.push({ x: p.q, y: v, shape: "diamond" });
    }
    if (view.rated_q !== null && view.rated_q !== undefined) {
      marks.push({ x: view.rated_q, shape: "line" });
    }
    if (readoutQ !== null && readoutQ !== undefined) {
      marks.push({ x: readoutQ, shape: "line", variant: "readout" });
    }
    return { key, yLabel: label, data, series, marks, yRange: null, height };
  });
}
