import type { ChartData, ChartMark, ChartSeries } from "./Chart";
import { type PanelSpec, alignExact, alignLine, unionX } from "./panels";
import type { CurveSeries, OperatingPointView, SystemCurveView, TrimView } from "../engine/types";

/*
 * Chart panels of the Impeller Trim, System Curve and Operating Point forms.  Python
 * supplies every number; this only aligns the layers onto one x grid.
 */

type Field = "head" | "power" | "eff";
const PANELS: Array<{ key: PanelSpec["key"]; f: Field; label: string; token: string; height: number }> = [
  { key: "head", f: "head", label: "Head (m)", token: "--chart-head", height: 210 },
  { key: "power", f: "power", label: "Power (kW)", token: "--chart-power", height: 140 },
  { key: "efficiency", f: "eff", label: "Efficiency (%)", token: "--chart-efficiency", height: 150 },
];

/** Reference (dashed, hollow points) against trimmed (solid) H, P and η. */
export function buildTrimPanels(view: Pick<TrimView, "reference" | "trimmed" | "rated">): PanelSpec[] {
  const { reference, trimmed, rated } = view;
  const xs = unionX(reference.points.q, reference.poly.q, trimmed.points.q, trimmed.poly.q);
  return PANELS.flatMap(({ key, f, label, token, height }) => {
    const data: ChartData = [xs];
    const series: ChartSeries[] = [];
    const layers: Array<[string, CurveSeries, "dashed" | "line", "hollow" | "markers"]> = [
      ["Reference", reference, "dashed", "hollow"],
      ["Trimmed", trimmed, "line", "markers"],
    ];
    for (const [name, curve, line, marker] of layers) {
      const y = curve.poly[f];
      const points = curve.points[f];
      if (points) {
        data.push(alignExact(xs, curve.points.q, points));
        series.push({ label: `${name} data`, token, style: marker });
      }
      if (y) {
        data.push(alignLine(xs, curve.poly.q, y));
        series.push({ label: name, token, style: line });
      }
    }
    if (series.length === 0) return [];
    const marks: ChartMark[] = key === "head" ? [{ x: rated.q, y: rated.head, shape: "cross" }] : [];
    return [{ key, yLabel: label, data, series, marks, yRange: null, height }];
  });
}

/** The system curve, with the two given points when the curve was solved through them. */
export function buildSystemPanel(view: Pick<SystemCurveView, "curve" | "points">): PanelSpec | null {
  const { curve, points } = view;
  if (!curve) return null;
  const xs = unionX(curve.q, points?.q);
  const data: ChartData = [xs, alignLine(xs, curve.q, curve.head)];
  const series: ChartSeries[] = [{ label: "System curve", token: "--chart-series-4", style: "line" }];
  if (points) {
    data.push(alignExact(xs, points.q, points.head));
    series.push({ label: "Given points", token: "--chart-series-4", style: "markers" });
  }
  return { key: "head", yLabel: "Head (m)", data, series, marks: [], yRange: null, height: 240 };
}

/** Pump curve (solid in the tested range), system curve and their intersection. */
export function buildOperatingPanel(view: OperatingPointView): PanelSpec {
  const { data: tested, pump, extended, system, point } = view;
  const xs = unionX(tested.q, pump.q, extended.q, system.q);
  const data: ChartData = [
    xs,
    alignLine(xs, extended.q, extended.head),
    alignLine(xs, pump.q, pump.head),
    alignExact(xs, tested.q, tested.head),
    alignLine(xs, system.q, system.head),
  ];
  const series: ChartSeries[] = [
    { label: "Pump curve (beyond tested range)", token: "--chart-head", style: "dashed" },
    { label: "Pump curve", token: "--chart-head", style: "line" },
    { label: "Test data", token: "--chart-head", style: "markers" },
    { label: "System curve", token: "--chart-series-4", style: "line" },
  ];
  return {
    key: "head",
    yLabel: "Head (m)",
    data,
    series,
    marks: [{ x: point.q, y: point.head, shape: "cross" }],
    yRange: null,
    height: 260,
  };
}
