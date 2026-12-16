import { type ReactNode, useRef, useState } from "react";
import type uPlot from "uplot";
import Chart from "./Chart";
import { PanIcon, ResetZoomIcon, SaveIcon, ZoomInIcon, ZoomOutIcon } from "./chartIcons";
import { type PanelKey, type PanelSpec, X_LABEL } from "./panels";
import { savePng } from "./png";
import { type Range, ZOOM_STEP, dataExtent, panRange, wheelFactor, zoomRange } from "./zoom";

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

/** The x range a plot shows. */
function viewOf(u: uPlot, full: Range): Range {
  const x = u.scales.x;
  return x?.min != null && x.max != null ? { min: x.min, max: x.max } : full;
}

/** Drag-to-select is off while dragging pans; uPlot reads the flag on every move. */
function setSelectDrag(u: uPlot, pan: boolean): void {
  if (u.cursor.drag) u.cursor.drag.x = !pan;
}

/**
 * Panels sharing the cursor and the x range, with a toolbar (zoom in, zoom out, pan,
 * reset zoom, save PNG) and Ctrl/⌘ + wheel zoom about the pointer.  Only the x range
 * is set here: uPlot refits each automatic y scale to the visible data.
 */
export default function ChartStack({
  label,
  panels,
  syncKey,
  fileName,
  children,
}: ChartStackProps) {
  const plots = useRef(new Map<PanelKey, uPlot>());
  const detachers = useRef(new Map<PanelKey, () => void>());
  const panning = useRef(false);
  const [pan, setPan] = useState(false);
  const [failed, setFailed] = useState(false);

  const showAll = (range: Range) => {
    // uPlot may modify the object it is given: one copy per plot
    plots.current.forEach((u) => u.setScale("x", { ...range }));
  };

  const zoomBy = (factor: number) => {
    const u: uPlot | undefined = plots.current.values().next().value;
    const full = dataExtent(u?.data[0]);
    if (!u || !full) return;
    const view = viewOf(u, full);
    showAll(zoomRange(view, factor, (view.min + view.max) / 2, full));
  };

  /** Wheel and pan listeners on the plot area of one panel; returns their removal. */
  const attach = (u: uPlot): (() => void) => {
    const over = u.over;
    let start: { x: number; view: Range } | null = null;

    const wheel = (e: WheelEvent) => {
      if (!e.ctrlKey && !e.metaKey) return; // a plain wheel scrolls the side panel
      e.preventDefault();
      const full = dataExtent(u.data[0]);
      if (!full) return;
      const anchor = u.posToVal(e.clientX - over.getBoundingClientRect().left, "x");
      showAll(zoomRange(viewOf(u, full), wheelFactor(e.deltaY, e.deltaMode), anchor, full));
    };
    const down = (e: PointerEvent) => {
      const full = dataExtent(u.data[0]);
      if (!panning.current || e.button !== 0 || !full) return;
      start = { x: e.clientX, view: viewOf(u, full) };
      over.setPointerCapture?.(e.pointerId);
    };
    const move = (e: PointerEvent) => {
      const full = dataExtent(u.data[0]);
      const width = u.bbox.width / (window.devicePixelRatio || 1); // CSS px
      if (!start || !panning.current || !full || !(width > 0)) return;
      // measured from the view at pointer down, so that the moving scale does not drift
      const delta = ((start.x - e.clientX) / width) * (start.view.max - start.view.min);
      showAll(panRange(start.view, delta, full));
    };
    const end = () => {
      start = null;
    };

    setSelectDrag(u, panning.current);
    over.addEventListener("wheel", wheel, { passive: false });
    over.addEventListener("pointerdown", down);
    over.addEventListener("pointermove", move);
    over.addEventListener("pointerup", end);
    over.addEventListener("pointercancel", end);
    over.addEventListener("lostpointercapture", end);
    return () => {
      over.removeEventListener("wheel", wheel);
      over.removeEventListener("pointerdown", down);
      over.removeEventListener("pointermove", move);
      over.removeEventListener("pointerup", end);
      over.removeEventListener("pointercancel", end);
      over.removeEventListener("lostpointercapture", end);
    };
  };

  const togglePan = () => {
    const next = !panning.current;
    panning.current = next;
    setPan(next);
    plots.current.forEach((u) => setSelectDrag(u, next));
  };

  const save = () => {
    const list = panels.flatMap((p) => {
      const plot = plots.current.get(p.key);
      return plot ? [{ plot, series: p.series }] : [];
    });
    void savePng(list, fileName).then((ok) => setFailed(!ok));
  };

  const button = (name: string, icon: ReactNode, onClick: () => void, pressed?: boolean) => (
    <button
      type="button"
      className="tool-button chart-icon-button"
      aria-label={name}
      title={name}
      aria-pressed={pressed}
      onClick={onClick}
    >
      {icon}
    </button>
  );

  return (
    <div className={pan ? "chart-stack is-panning" : "chart-stack"} aria-label={label}>
      <div className="chart-tools">
        {button("Zoom in", <ZoomInIcon />, () => zoomBy(1 / ZOOM_STEP))}
        {button("Zoom out", <ZoomOutIcon />, () => zoomBy(ZOOM_STEP))}
        {button("Pan", <PanIcon />, togglePan, pan)}
        {button("Reset zoom", <ResetZoomIcon />, () => plots.current.forEach(resetZoom))}
        {button("Save PNG", <SaveIcon />, save)}
        <span className="field-hint">
          {pan ? "Drag a chart to move the view." : "Drag across a chart to zoom."} Ctrl/⌘ + wheel
          zooms.
        </span>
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
            detachers.current.get(p.key)?.();
            detachers.current.delete(p.key);
            if (u) {
              plots.current.set(p.key, u);
              detachers.current.set(p.key, attach(u));
            } else plots.current.delete(p.key);
          }}
        />
      ))}
      {children}
    </div>
  );
}
