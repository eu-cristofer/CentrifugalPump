import ExplorerChart from "../charts/ExplorerChart";
import { fixed } from "../decimal";
import type { ExplorerView } from "../engine/types";
import { useEngine } from "./engineContext";
import { Banner, Divider, Row, Section, UnitField } from "./fields";
import type { FormProps } from "./forms.types";
import { getNumOrNull, getStr } from "./settings";
import { useNodeForm } from "./useNodeForm";

const CANON_Q = "m³/h";

/**
 * Performance Explorer (pumpflow/nodes/explore_plot.py): the stacked chart, the readout
 * flow (setting `readout_q`) and the readout table.  Every number comes from Python; a
 * new readout flow is saved and the engine re-evaluates.
 */
export default function ExplorePlotForm({ nodeId, doc, result, dispatch }: FormProps) {
  const engine = useEngine();
  const { runtime: s, update, error } = useNodeForm(engine, doc, nodeId, dispatch);
  const view = (result?.view ?? {}) as Partial<ExplorerView> & { error?: string };
  if (!s) return <p className="form-loading">{error || "Loading…"}</p>;

  if (typeof view.error === "string" && view.error) {
    return (
      <div className="form-body">
        <Banner kind="error">{view.error}</Banner>
      </div>
    );
  }
  const hasData =
    (view.models?.length ?? 0) +
      (view.testsets?.length ?? 0) +
      (view.corrected?.length ?? 0) +
      (view.points?.length ?? 0) >
    0;
  if (!hasData) {
    return (
      <div className="form-body">
        <Banner kind="info">
          Nothing to plot yet. {result?.status ?? "Wire points, a test set, a corrected curve, or a fitted model"}
        </Banner>
        {error && <Banner kind="error">{error}</Banner>}
      </div>
    );
  }
  const full = view as ExplorerView;
  const setQ = getNumOrNull(s, "readout_q");
  const rows = full.readout?.rows ?? [];
  return (
    <div className="form-body">
      <Section title="Curves" />
      <ExplorerChart view={full} />
      {error && <Banner kind="error">{error}</Banner>}
      <Divider />

      <Section title="Readout" />
      <Row label="Readout flow Q">
        <UnitField
          dimension="capacity"
          value={setQ ?? full.readout?.q ?? null}
          unit={getStr(s, "readout_q_unit", CANON_Q)}
          onChange={(v, u) =>
            update(
              v === null
                ? { readout_q: undefined, readout_q_unit: u }
                : { readout_q: v, readout_q_unit: u },
            )
          }
        />
      </Row>
      <div className="grid-wrap">
        <table className="grid" aria-label="Readout">
          <thead>
            <tr>
              <th className="grid-text">Curve</th>
              <th>Q [m³/h]</th>
              <th>H [m]</th>
              <th>P [kW]</th>
              <th>η [%]</th>
              <th>ΔH [%]</th>
              <th>ΔP [%]</th>
              <th>Δη [%]</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={`${r.label}-${i}`}>
                <td className="grid-text">{r.label}</td>
                <td>{fixed(r.q, 1)}</td>
                <td>{fixed(r.head, 2)}</td>
                <td>{fixed(r.power, 2)}</td>
                <td>{fixed(r.eff, 1)}</td>
                <td>{r.d_head}</td>
                <td>{r.d_power}</td>
                <td>{r.d_eff}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
