import { type ReactNode, useRef, useState } from "react";
import type uPlot from "uplot";
import Chart from "./Chart";
import { type PanelKey, type PanelSpec, X_LABEL } from "./panels";
import { savePng } from "./png";

export interface ChartStackProps {
  /** accessible name of the stack */
  label: string;
  panels: PanelSpec[];
  syncKey: string;
  /** name of the saved PNG */
  fileName: string;
  children?: ReactNode;
}

/** Restore the full x range of one plot. */
function resetZoom(u: uPlot): void {
  const xs = u.data[0];
  const min = xs[0];
  const max = xs[xs.length - 1];
  if (min === undefined || max === undefined) return;
  if (min === max) u.setData(u.data); // uPlot pads a single-value range itself
  else u.setScale("x", { min, max });
}

/** Panels sharing the cursor and the x range, with "Reset zoom" and "Save PNG". */
export default function ChartStack({
  label,
  panels,
  syncKey,
  fileName,
  children,
}: ChartStackProps) {
  const plots = useRef(new Map<PanelKey, uPlot>());
  const [failed, setFailed] = useState(false);

  const save = () => {
    const list = panels.flatMap((p) => {
      const plot = plots.current.get(p.key);
      return plot ? [{ plot, series: p.series }] : [];
    });
    void savePng(list, fileName).then((ok) => setFailed(!ok));
  };

  return (
    <div className="chart-stack" aria-label={label}>
      <div className="chart-tools">
        <button type="button" className="tool-button" onClick={() => plots.current.forEach(resetZoom)}>
          Reset zoom
        </button>
        <button type="button" className="tool-button" onClick={save}>
          Save PNG
        </button>
        <span className="field-hint">Drag across a chart to zoom.</span>
      </div>
      {failed && <p className="field-hint">The image could not be saved in this browser.</p>}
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
          syncKey={syncKey}
          onPlot={(u) => {
            if (u) plots.current.set(p.key, u);
            else plots.current.delete(p.key);
          }}
        />
      ))}
      {children}
    </div>
  );
}
