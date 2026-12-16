import ChartStack from "../charts/ChartStack";
import { buildTrimPanels } from "../charts/nodePanels";
import { pngName } from "../charts/png";
import { fixed } from "../decimal";
import type { TrimView } from "../engine/types";
import { useEngine } from "./engineContext";
import {
  Banner,
  Divider,
  NumberField,
  Row,
  Section,
  Select,
  UnitField,
  UnitSelect,
  useConvertedMany,
} from "./fields";
import type { FormProps } from "./forms.types";
import { getNum, getStr } from "./settings";
import { useNodeForm } from "./useNodeForm";

const MODES: Array<[string, string]> = [
  ["Target diameter", "target"],
  ["Solve for rated duty", "duty"],
];

/** Dimensions of the reference/trimmed table and the units its values arrive in. */
const TABLE_DIMS: Array<{ dim: string; label: string; canonical: string }> = [
  { dim: "capacity", label: "Q", canonical: "m³/h" },
  { dim: "head", label: "Head", canonical: "m" },
  { dim: "power", label: "Power", canonical: "kW" },
];

/** Impeller Trim — mirrors pumpflow/nodes/trim.py (UC-07). */
export default function TrimForm({ nodeId, doc, result, dispatch }: FormProps) {
  const engine = useEngine();
  const { runtime: s, update, error } = useNodeForm(engine, doc, nodeId, dispatch);
  const view = (result?.view ?? {}) as Partial<TrimView> & { error?: string };
  const pairs = view.before_after ?? [];
  const stored =
    s && s.table_units && typeof s.table_units === "object"
      ? (s.table_units as Record<string, string>)
      : {};
  const units = TABLE_DIMS.map((d) => stored[d.dim] ?? d.canonical);
  const [qUnit, hUnit, pUnit] = units as [string, string, string];
  const reference = pairs.map((p) => p.measured);
  const trimmed = pairs.map((p) => p.corrected);
  // fixed hook order: (reference, trimmed) x (capacity, head, power)
  const rQ = useConvertedMany(reference.map((r) => r.q), "m³/h", qUnit, "capacity");
  const tQ = useConvertedMany(trimmed.map((r) => r.q), "m³/h", qUnit, "capacity");
  const rH = useConvertedMany(reference.map((r) => r.head), "m", hUnit, "head");
  const tH = useConvertedMany(trimmed.map((r) => r.head), "m", hUnit, "head");
  const rP = useConvertedMany(reference.map((r) => r.power), "kW", pUnit, "power");
  const tP = useConvertedMany(trimmed.map((r) => r.power), "kW", pUnit, "power");
  if (!s) return <p className="form-loading">{error || "Loading…"}</p>;

  const mode = getStr(s, "mode", "target");
  const manual = mode !== "duty";
  const notes = view.notes ?? [];
  const failed = result && result.state !== "ok" && result.state !== "idle";
  const { reference: refCurve, trimmed: trimCurve, rated } = view;

  return (
    <div className="form-body">
      <p className="field-hint">
        Diameter affinity: Q ∝ D · H ∝ D² · P ∝ D³ · η unchanged. Standard approximation; HI-style
        trim corrections are not applied.
      </p>
      <Section title="Trim" />
      <Row label="Mode">
        <Select value={mode} options={MODES} onChange={(v) => update({ mode: v })} />
      </Row>
      <Row label="Target diameter" disabled={!manual}>
        <UnitField
          dimension="length"
          value={getNum(s, "d_target", 128)}
          unit={getStr(s, "d_target_unit", "mm")}
          disabled={!manual}
          onChange={(v, u) => update({ d_target: v ?? 0, d_target_unit: u })}
        />
      </Row>
      <Row label="Max trim" suffix="%">
        <NumberField
          value={getNum(s, "max_trim_pct", 5)}
          onChange={(v) => {
            if (v !== null && v >= 0 && v <= 100) update({ max_trim_pct: v });
          }}
        />
      </Row>
      <Row label="Result">
        <span className="readout">{view.result_text ?? "—"}</span>
      </Row>
      <Divider />

      <Section title="Reference vs trimmed curve" />
      {refCurve && trimCurve && rated && (
        <ChartStack
          label="Reference and trimmed curves"
          panels={buildTrimPanels({ reference: refCurve, trimmed: trimCurve, rated })}
          syncKey={`trim-${nodeId}`}
          fileName={pngName(view.pump_tag ?? "", "trim", "trim_curve.png")}
        />
      )}
      <div className="tool-bar">
        <span className="row-label">Show in</span>
        {TABLE_DIMS.map((d, i) => (
          <span key={d.dim} className="tool-bar">
            <span className="row-label">{d.label}</span>
            <UnitSelect
              dimension={d.dim}
              unit={units[i]!}
              ariaLabel={`Show ${d.label} in`}
              onPick={(u) =>
                update({
                  table_units: Object.fromEntries(
                    TABLE_DIMS.map((x, j) => [x.dim, x.dim === d.dim ? u : units[j]]),
                  ),
                })
              }
            />
          </span>
        ))}
      </div>
      <div className="grid-wrap">
        <table className="grid" aria-label="Reference and trimmed points">
          <thead>
            <tr>
              <th>{`Q [${qUnit}]`}</th>
              <th>{`Head [${hUnit}]`}</th>
              <th>{`Power [${pUnit}]`}</th>
              <th>η [%]</th>
              <th className="grid-text">stage</th>
            </tr>
          </thead>
          <tbody>
            {pairs.flatMap((p, i) => [
              <tr key={`r${i}`}>
                <td>{fixed(rQ[i], 2)}</td>
                <td>{fixed(rH[i], 2)}</td>
                <td>{fixed(rP[i], 2)}</td>
                <td>{fixed(p.measured.eff, 1)}</td>
                <td className="grid-text v-info">reference</td>
              </tr>,
              <tr key={`t${i}`}>
                <td>{fixed(tQ[i], 2)}</td>
                <td>{fixed(tH[i], 2)}</td>
                <td>{fixed(tP[i], 2)}</td>
                <td>{fixed(p.corrected.eff, 1)}</td>
                <td className="grid-text">trimmed</td>
              </tr>,
            ])}
          </tbody>
        </table>
      </div>
      {error && <Banner kind="error">{error}</Banner>}
      {view.error && <Banner kind="error">{view.error}</Banner>}
      {notes.length > 0 && <Banner kind="warn">{`⚠ ${notes.join("; ")}`}</Banner>}
      {failed && <Banner kind="error">{result.status}</Banner>}
    </div>
  );
}
