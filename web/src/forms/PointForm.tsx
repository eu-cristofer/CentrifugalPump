import { useRef } from "react";
import type { PointView } from "../engine/types";
import { useEngine } from "./engineContext";
import {
  Banner,
  Divider,
  NumberField,
  Row,
  Section,
  Select,
  TextField,
  UnitField,
  UnitSelect,
} from "./fields";
import type { FormProps } from "./forms.types";
import { getNum, getStr } from "./settings";
import { useNodeForm } from "./useNodeForm";

const MODES: Array<[string, string]> = [
  ["Direct head", "direct"],
  ["From pressures + fluid", "pressures"],
];
const REFS: Array<[string, string]> = [
  ["g", "g"],
  ["a", "a"],
];

/** Point — mirrors pumpflow/nodes/point.py (one ad-hoc marker for the Explorer). */
export default function PointForm({ nodeId, doc, result, dispatch }: FormProps) {
  const engine = useEngine();
  const { runtime: s, update, error } = useNodeForm(engine, doc, nodeId, dispatch);
  const view = (result?.view ?? {}) as Partial<PointView> & { error?: string };
  const seq = useRef(0);
  if (!s) return <p className="form-loading">{error || "Loading…"}</p>;

  const mode = getStr(s, "mode", "direct");
  const fluids = view.fluids ?? [];
  const pUnit = getStr(s, "p_unit", "bar");
  const pRef = getStr(s, "p_ref", "g");
  const pSuc = getNum(s, "p_suc");
  const pDis = getNum(s, "p_dis");

  // both pressures share one unit and one g/a reference, as on the desktop
  const changeUnit = (next: string) => {
    if (next === pUnit) return;
    const id = ++seq.current;
    Promise.all([pSuc, pDis].map((v) => engine.convert(v, pUnit, next, "pressure"))).then(
      ([suc, dis]) => {
        if (id === seq.current) update({ p_suc: suc ?? pSuc, p_dis: dis ?? pDis, p_unit: next });
      },
      () => undefined,
    );
  };
  const changeRef = (next: string) => {
    if (next === pRef) return;
    const id = ++seq.current;
    engine.atmosphere(pUnit).then(
      (atm) => {
        if (id !== seq.current) return;
        const delta = next === "a" ? atm : -atm;
        update({ p_suc: pSuc + delta, p_dis: pDis + delta, p_ref: next });
      },
      () => undefined,
    );
  };

  const quantity = (key: string, dimension: string, fallback: string) => (
    <UnitField
      dimension={dimension}
      value={getNum(s, key)}
      unit={getStr(s, `${key}_unit`, fallback)}
      onChange={(v, u) => update({ [key]: v ?? 0, [`${key}_unit`]: u })}
    />
  );
  const pressure = (key: "p_suc" | "p_dis", name: string) => (
    <span className="unit-field">
      <NumberField value={getNum(s, key)} onChange={(v) => update({ [key]: v ?? 0 })} />
      <UnitSelect dimension="pressure" unit={pUnit} ariaLabel={`${name} unit`} onPick={changeUnit} />
      <Select value={pRef} options={REFS} ariaLabel={`${name} reference`} onChange={changeRef} />
    </span>
  );

  return (
    <div className="form-body">
      <p className="field-hint">A single ad-hoc point to overlay on the Performance Explorer.</p>
      <Section title="Marker" />
      <Row label="Label">
        <TextField
          value={getStr(s, "label", "Point")}
          placeholder="marker label"
          onChange={(v) => update({ label: v })}
        />
      </Row>
      <Divider />

      <Section title="Values" />
      <Row label="Capacity  Q">{quantity("q", "capacity", "m³/h")}</Row>
      <Row label="Head source">
        <Select value={mode} options={MODES} onChange={(v) => update({ mode: v })} />
      </Row>
      {mode === "pressures" ? (
        <>
          <Row label="Suction  P_suc">{pressure("p_suc", "Suction")}</Row>
          <Row label="Discharge  P_dis">{pressure("p_dis", "Discharge")}</Row>
          {fluids.length > 0 && (
            <Row label="Fluid">
              <Select
                value={view.choice ?? fluids[0]!}
                options={fluids.map((f): [string, string] => [f, f])}
                onChange={(v) => update({ fluid_choice: v })}
              />
            </Row>
          )}
        </>
      ) : (
        <Row label="Head  H">{quantity("head", "head", "m")}</Row>
      )}
      <Row label="Power  P">{quantity("power", "power", "kW")}</Row>
      <Row label="Efficiency  η">{quantity("eff", "efficiency", "%")}</Row>

      {error && <Banner kind="error">{error}</Banner>}
      {view.error && <Banner kind="error">{view.error}</Banner>}
      {result?.state === "invalid" && <Banner kind="error">{result.status}</Banner>}
    </div>
  );
}
