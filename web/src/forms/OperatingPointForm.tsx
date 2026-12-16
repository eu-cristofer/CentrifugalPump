import ChartStack from "../charts/ChartStack";
import { buildOperatingPanel } from "../charts/nodePanels";
import { pngName } from "../charts/png";
import type { OperatingPointView } from "../engine/types";
import { useEngine } from "./engineContext";
import { Banner, NumberField, Row, Section, Select } from "./fields";
import type { FormProps } from "./forms.types";
import { getNum, getStr } from "./settings";
import { useNodeForm } from "./useNodeForm";

const METHODS: Array<[string, string]> = [
  ["Polynomial fit", "poly"],
  ["Natural cubic spline", "spline"],
];

/** Operating Point — mirrors pumpflow/nodes/operating_point.py (UC-04). */
export default function OperatingPointForm({ nodeId, doc, result, dispatch }: FormProps) {
  const engine = useEngine();
  const { runtime: s, update, error } = useNodeForm(engine, doc, nodeId, dispatch);
  const view = (result?.view ?? {}) as Partial<OperatingPointView> & { error?: string };
  if (!s) return <p className="form-loading">{error || "Loading…"}</p>;

  const full = view.point ? (view as OperatingPointView) : null;

  return (
    <div className="form-body">
      <p className="field-hint">
        Intersection of the fitted pump head curve with the system curve. A solution outside the
        tested capacity range is flagged as extrapolated.
      </p>
      <Section title="Solver" />
      <Row label="Pump head curve">
        <Select
          value={getStr(s, "method", "poly")}
          options={METHODS}
          onChange={(v) => update({ method: v })}
        />
      </Row>
      <Row label="Search up to" suffix="× Q max tested">
        <NumberField
          value={getNum(s, "q_max_factor", 1.5)}
          onChange={(v) => {
            if (v !== null && v >= 1 && v <= 10) update({ q_max_factor: v });
          }}
        />
      </Row>
      <Row label="Result">
        <span className="readout">{result?.state === "ok" ? result.status : "—"}</span>
      </Row>
      {error && <Banner kind="error">{error}</Banner>}
      {view.error && <Banner kind="error">{view.error}</Banner>}
      {full?.extrapolated && (
        <Banner kind="warn">⚠ Operating point is outside the tested capacity range.</Banner>
      )}
      {result && result.state !== "ok" && result.state !== "idle" && (
        <Banner kind="error">{result.status}</Banner>
      )}
      {full && (
        <ChartStack
          label="Operating point chart"
          panels={[buildOperatingPanel(full)]}
          syncKey={`operating-${nodeId}`}
          fileName={pngName(full.pump_tag, "operating_point", "operating_point.png")}
        />
      )}
    </div>
  );
}
