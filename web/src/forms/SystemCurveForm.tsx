import ChartStack from "../charts/ChartStack";
import { buildSystemPanel } from "../charts/nodePanels";
import { pngName } from "../charts/png";
import type { SystemCurveView } from "../engine/types";
import { useEngine } from "./engineContext";
import { Banner, NumberField, Row, Section, Select, TextField, UnitField } from "./fields";
import type { FormProps } from "./forms.types";
import { getNum, getStr } from "./settings";
import { useNodeForm } from "./useNodeForm";

const MODES: Array<[string, string]> = [
  ["Static head + k·Q^n", "static_k"],
  ["Two points", "two_points"],
  ["Pipe data (Darcy–Weisbach)", "pipe"],
];
const DEFAULT_FLUID = "__default__";
const DEFAULT_LABEL = "Water at 20 °C";

/** System Curve — mirrors pumpflow/nodes/system_curve.py (UC-03). */
export default function SystemCurveForm({ nodeId, doc, result, dispatch }: FormProps) {
  const engine = useEngine();
  const { runtime: s, update, error } = useNodeForm(engine, doc, nodeId, dispatch);
  const view = (result?.view ?? {}) as Partial<SystemCurveView> & { error?: string };
  if (!s) return <p className="form-loading">{error || "Loading…"}</p>;

  const mode = getStr(s, "mode", "static_k");
  const fluids = view.fluids ?? [];
  const panel = buildSystemPanel(view);

  const quantity = (key: string, dimension: string, fallback: string) => (
    <UnitField
      dimension={dimension}
      value={getNum(s, key)}
      unit={getStr(s, `${key}_unit`, fallback)}
      onChange={(v, u) => update({ [key]: v ?? 0, [`${key}_unit`]: u })}
    />
  );
  const plain = (key: string, fallback: number, lo: number, hi: number) => (
    <NumberField
      value={getNum(s, key, fallback)}
      onChange={(v) => {
        if (v !== null && v >= lo && v <= hi) update({ [key]: v });
      }}
    />
  );
  const exponent = <Row label="Exponent n">{plain("exponent", 2, 0.1, 5)}</Row>;
  const staticHead = <Row label="Static head">{quantity("static", "head", "m")}</Row>;

  return (
    <div className="form-body">
      <p className="field-hint">
        System resistance: H = H_static + k·Q^n, solved through two points, or computed from pipe
        data (Darcy–Weisbach, Swamee–Jain friction).
      </p>
      <Section title="System curve" />
      <Row label="Name">
        <TextField value={getStr(s, "name", "System")} onChange={(v) => update({ name: v })} />
      </Row>
      <Row label="Mode">
        <Select value={mode} options={MODES} onChange={(v) => update({ mode: v })} />
      </Row>
      {mode === "static_k" && (
        <>
          {staticHead}
          <Row label="k" suffix="m/(m³/h)^n">
            {plain("k", 1e-4, 0, 1e9)}
          </Row>
          {exponent}
        </>
      )}
      {mode === "two_points" && (
        <>
          <Row label="Q₁">{quantity("q1", "capacity", "m³/h")}</Row>
          <Row label="H₁">{quantity("h1", "head", "m")}</Row>
          <Row label="Q₂">{quantity("q2", "capacity", "m³/h")}</Row>
          <Row label="H₂">{quantity("h2", "head", "m")}</Row>
          {exponent}
        </>
      )}
      {mode === "pipe" && (
        <>
          {staticHead}
          <Row label="Pipe length">{quantity("length", "length", "m")}</Row>
          <Row label="Inner diameter">{quantity("diameter", "length", "m")}</Row>
          <Row label="Roughness ε">{quantity("roughness", "length", "m")}</Row>
          <Row label="Σ K (minor losses)">{plain("minor_k", 0, 0, 1e4)}</Row>
          <Row label="Fluid">
            <Select
              value={view.choice ?? DEFAULT_FLUID}
              options={[[DEFAULT_LABEL, DEFAULT_FLUID], ...fluids.map((f): [string, string] => [f, f])]}
              onChange={(v) => update({ fluid_choice: v })}
            />
          </Row>
        </>
      )}
      <Row label="Result">
        <span className="readout">{result?.state === "ok" ? result.status : "—"}</span>
      </Row>
      {error && <Banner kind="error">{error}</Banner>}
      {view.error && <Banner kind="error">{view.error}</Banner>}
      {result && result.state !== "ok" && result.state !== "idle" && (
        <Banner kind="error">{result.status}</Banner>
      )}
      {panel && (
        <ChartStack
          label="System curve chart"
          panels={[panel]}
          syncKey={`system-${nodeId}`}
          fileName={pngName(getStr(s, "name", "System"), "system_curve", "system_curve.png")}
        />
      )}
    </div>
  );
}
