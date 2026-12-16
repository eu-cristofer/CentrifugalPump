import { useId } from "react";
import type { FitSeries, NpshSeries, PlotRated, PlotShow } from "../engine/types";
import Chart from "./Chart";
import ChartStack from "./ChartStack";
import { type NpshExtras, type PanelKey, X_LABEL, buildNpshPanel, buildPanels } from "./panels";
import { pngName } from "./png";

export interface PerformanceChartProps {
  fit: FitSeries;
  rated?: PlotRated | null;
  npsh?: (NpshSeries & NpshExtras) | null;
  show: PlotShow;
  ylims?: Partial<Record<PanelKey, [number, number] | null>>;
  /** names the saved PNG; defaults to the fit's pump tag */
  pumpTag?: string | undefined;
}

/**
 * Stacked Q×H / Q×P / Q×η (+ Q×NPSHr) panels with measured points, the polynomial,
 * the dashed spline, the rated-point crosshair and a hover readout.  The panels
 * share the cursor and the x range.
 */
export default function PerformanceChart(props: PerformanceChartProps) {
  const sync = useId();
  const panels = buildPanels(props);
  return (
    <ChartStack
      label="Performance curves"
      panels={panels}
      syncKey={`perf${sync}`}
      fileName={pngName(props.pumpTag || props.fit.pump_tag, "curve", "performance_curve.png")}
    />
  );
}

export interface NpshChartProps {
  npsh: NpshSeries & NpshExtras;
  ratedQ: number | null;
}

/** NPSHr test points, their fit, NPSHa and the quoted NPSHr at the rated flow. */
export function NpshChart({ npsh, ratedQ }: NpshChartProps) {
  const p = buildNpshPanel(npsh, ratedQ);
  if (!p) return null;
  return (
    <Chart
      data={p.data}
      series={p.series}
      yLabel={p.yLabel}
      xLabel={X_LABEL}
      marks={p.marks}
      height={200}
    />
  );
}
