import { useId, useMemo } from "react";
import type { ExplorerView } from "../engine/types";
import Chart from "./Chart";
import { buildExplorerPanels } from "./explorerPanels";
import { X_LABEL } from "./panels";

/**
 * Stacked Q×H / Q×P / Q×η panels of the Performance Explorer: every model (fit and
 * spline), test set and corrected set, the Point overlays (diamonds), the rated flow
 * and the readout flow.  The panels share the cursor and the x range; the legend of
 * each panel toggles its series.
 */
export default function ExplorerChart({ view }: { view: ExplorerView }) {
  const sync = useId();
  const panels = useMemo(() => buildExplorerPanels(view), [view]);
  const labels = view.points.map((p) => p.label);
  return (
    <div className="chart-stack" aria-label="Explorer curves">
      {panels.map((p, i) => (
        <Chart
          key={p.key}
          data={p.data}
          series={p.series}
          yLabel={p.yLabel}
          xLabel={i === panels.length - 1 ? X_LABEL : undefined}
          showXAxis={i === panels.length - 1}
          yRange={p.yRange}
          height={p.height}
          marks={p.marks}
          syncKey={`explore${sync}`}
        />
      ))}
      {labels.length > 0 && <p className="field-hint">◇ Points: {labels.join(", ")}</p>}
    </div>
  );
}
