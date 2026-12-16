import {
  type ComponentType,
  type CSSProperties,
  type KeyboardEvent as ReactKeyboardEvent,
  type PointerEvent as ReactPointerEvent,
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";
import { Pill, StateDot } from "../canvas/NodeCard";
import { statusBeside } from "../canvas/card";
import type { Dispatch } from "react";
import type { CatalogEntry, EvaluateResult, PumpflowDoc } from "../engine/types";
import { docNodes } from "../project/model";
import type { Action } from "../project/store";
import {
  DEFAULT_PANEL_WIDTH,
  MIN_PANEL_WIDTH,
  clampPanelWidth,
  loadPanelWidth,
  maxPanelWidth,
  savePanelWidth,
} from "../ui/panelWidth";
import { EngineContext, type FormEngine } from "./engineContext";
import ComplianceForm from "./ComplianceForm";
import CorrectionForm from "./CorrectionForm";
import CurveFitForm from "./CurveFitForm";
import ExplorePlotForm from "./ExplorePlotForm";
import FluidForm from "./FluidForm";
import MrtCheckForm from "./MrtCheckForm";
import MrtLogForm from "./MrtLogForm";
import NoteForm from "./NoteForm";
import NpshForm from "./NpshForm";
import OperatingPointForm from "./OperatingPointForm";
import PerformancePlotForm from "./PerformancePlotForm";
import PointForm from "./PointForm";
import SystemCurveForm from "./SystemCurveForm";
import TrimForm from "./TrimForm";
import RatedPointForm from "./RatedPointForm";
import ReportExportForm from "./ReportExportForm";
import SelectionForm from "./SelectionForm";
import type { FormProps } from "./forms.types";
import TestPointsForm from "./TestPointsForm";
import "./forms.css";

/** Kinds with a web form (the 12 witness kinds, the Performance Explorer, Point, Impeller
 * Trim, System Curve, Operating Point and Pump Selection; a kind missing here says "Edit
 * this node in the desktop app."). */
export const FORMS: Record<string, ComponentType<FormProps>> = {
  rated_point: RatedPointForm,
  fluid: FluidForm,
  test_points: TestPointsForm,
  correction: CorrectionForm,
  curve_fit: CurveFitForm,
  compliance: ComplianceForm,
  performance_plot: PerformancePlotForm,
  explore_plot: ExplorePlotForm,
  npsh: NpshForm,
  mechanical_run: MrtLogForm,
  mechanical_run_check: MrtCheckForm,
  markdown_note: NoteForm,
  report_export: ReportExportForm,
  point: PointForm,
  trim: TrimForm,
  system_curve: SystemCurveForm,
  operating_point: OperatingPointForm,
  selection: SelectionForm,
};

const KEY_STEP = 16;
const KEY_STEP_SHIFT = 64;

/** The panel width (px), kept clamped to the window and remembered across visits. */
function usePanelWidth() {
  const [width, setWidth] = useState(() => loadPanelWidth(window.innerWidth));
  const [viewport, setViewport] = useState(() => window.innerWidth);
  const widthRef = useRef(width);

  const apply = useCallback((px: number) => {
    const next = clampPanelWidth(px, window.innerWidth);
    widthRef.current = next;
    setWidth(next);
    return next;
  }, []);

  useEffect(() => {
    const onResize = () => {
      setViewport(window.innerWidth);
      apply(widthRef.current);
    };
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, [apply]);

  const commit = useCallback(() => savePanelWidth(widthRef.current), []);
  return { width, viewport, widthRef, apply, commit };
}

export interface FormPanelProps {
  engine: FormEngine;
  doc: PumpflowDoc;
  catalog: CatalogEntry[];
  result: EvaluateResult | null;
  nodeId: string;
  dispatch: Dispatch<Action>;
  onClose: () => void;
}

/**
 * Right-side property panel of one node: 420 px by default, resizable by dragging its
 * left edge or with the keyboard (the width is remembered in this browser); full screen
 * under 900 px.  Esc or × closes it.  Remounts per node so each form starts from its own
 * settings.
 */
export default function FormPanel({
  engine,
  doc,
  catalog,
  result,
  nodeId,
  dispatch,
  onClose,
}: FormPanelProps) {
  const node = docNodes(doc).find((n) => n.id === nodeId);
  const { width, viewport, widthRef, apply, commit } = usePanelWidth();
  const drag = useRef<{ startX: number; startWidth: number } | null>(null);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);
  if (!node) return null;

  const entry = catalog.find((c) => c.kind === node.kind);
  const title = entry?.title ?? node.kind;
  const res = result?.nodes[nodeId];
  const state = res?.state ?? "idle";
  const badge = res?.badge ?? null;
  const Form = FORMS[node.kind];

  const onPointerDown = (e: ReactPointerEvent<HTMLDivElement>) => {
    drag.current = { startX: e.clientX, startWidth: widthRef.current };
    const el = e.currentTarget;
    if (typeof el.setPointerCapture === "function") {
      try {
        el.setPointerCapture(e.pointerId);
      } catch {
        /* pointer already gone: the drag still works while it stays over the handle */
      }
    }
  };
  const onPointerMove = (e: ReactPointerEvent<HTMLDivElement>) => {
    const d = drag.current;
    if (!d) return;
    apply(d.startWidth + (d.startX - e.clientX));
  };
  const endDrag = () => {
    if (!drag.current) return;
    drag.current = null;
    commit();
  };
  const onKeyDown = (e: ReactKeyboardEvent<HTMLDivElement>) => {
    const step = e.shiftKey ? KEY_STEP_SHIFT : KEY_STEP;
    let next: number;
    switch (e.key) {
      case "ArrowLeft":
        next = widthRef.current + step;
        break;
      case "ArrowRight":
        next = widthRef.current - step;
        break;
      case "Home":
        next = MIN_PANEL_WIDTH;
        break;
      case "End":
        next = maxPanelWidth(window.innerWidth);
        break;
      case "Enter":
        next = DEFAULT_PANEL_WIDTH;
        break;
      default:
        return;
    }
    e.preventDefault();
    apply(next);
    commit();
  };
  const reset = () => {
    apply(DEFAULT_PANEL_WIDTH);
    commit();
  };

  return (
    <aside
      className="form-panel"
      aria-label={`${title} form`}
      style={{ "--form-panel-width": `${width}px` } as CSSProperties}
    >
      <div
        className="form-resize"
        role="separator"
        aria-orientation="vertical"
        aria-label="Resize panel"
        aria-valuemin={MIN_PANEL_WIDTH}
        aria-valuemax={maxPanelWidth(viewport)}
        aria-valuenow={width}
        tabIndex={0}
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={endDrag}
        onPointerCancel={endDrag}
        onKeyDown={onKeyDown}
        onDoubleClick={reset}
      />
      <header className="form-title">
        <span className="node-glyph">{entry?.glyph ?? ""}</span>
        <span className="form-title-text">{title}</span>
        <span className="form-node-id">{nodeId}</span>
        <button type="button" className="form-close" aria-label="Close" onClick={onClose}>
          ×
        </button>
      </header>
      <div className="form-status">
        {badge ? <Pill text={badge[0]} tone={badge[1]} /> : <StateDot state={state} />}
        {(res?.notes ?? []).map((note) => (
          <Pill key={note} text={note} tone="warn" outline />
        ))}
        <span className={`status-text${state === "ok" ? " status-ok" : ""}`}>
          {statusBeside(res?.status ?? "", badge)}
        </span>
      </div>
      <div className="form-scroll">
        {Form ? (
          <EngineContext.Provider value={engine}>
            <Form key={nodeId} nodeId={nodeId} doc={doc} result={res} dispatch={dispatch} />
          </EngineContext.Provider>
        ) : (
          <p className="form-desktop-only">Edit this node in the desktop app.</p>
        )}
      </div>
    </aside>
  );
}
