import { useState } from "react";
import type { SelectionView } from "../engine/types";
import { useEngine } from "./engineContext";
import { Banner, Checkbox, Divider, Row, Section, UnitField } from "./fields";
import type { FormProps } from "./forms.types";
import { getBool, getNum, getStr } from "./settings";
import { useNodeForm } from "./useNodeForm";

/** Pump Selection — mirrors pumpflow/nodes/selection.py (UC-01).  The desktop reads a
 * folder; here the curve files are picked and held by the engine, never saved. */
export default function SelectionForm({ nodeId, doc, result, dispatch }: FormProps) {
  const engine = useEngine();
  const { runtime: s, update, error } = useNodeForm(engine, doc, nodeId, dispatch);
  const [reading, setReading] = useState(false);
  const [pickError, setPickError] = useState("");
  const view = (result?.view ?? {}) as Partial<SelectionView> & { error?: string };
  if (!s) return <p className="form-loading">{error || "Loading…"}</p>;

  const rows = view.rows ?? [];
  const stored = Math.trunc(getNum(s, "choice", 0));
  const choice = Math.min(Math.max(stored, 0), Math.max(rows.length - 1, 0));
  const folder = getStr(s, "folder");
  const loadErrors = view.load_errors ?? [];
  const rejections = view.rejections ?? [];
  const failed = result && result.state !== "ok" && result.state !== "idle";

  const pick = async (files: File[]) => {
    if (files.length === 0) return;
    setReading(true);
    setPickError("");
    try {
      const items = await Promise.all(
        files.map(async (f) => ({ name: f.name, text: await f.text() })),
      );
      await engine.loadCatalogue(items);
      dispatch({ type: "reevaluate" });
    } catch (err) {
      setPickError(String(err));
    } finally {
      setReading(false);
    }
  };

  return (
    <div className="form-body">
      <p className="field-hint">
        Ranks the catalogue pumps for the duty, adapting each by speed (VFD) and/or impeller trim
        (affinity laws). Preferred operating region: unverified seed from the standards data.
      </p>
      <Section title="Duty" />
      <Row label="Capacity Q">
        <UnitField
          dimension="capacity"
          value={getNum(s, "duty_q", 100)}
          unit={getStr(s, "duty_q_unit", "m³/h")}
          onChange={(v, u) => {
            if (v !== null) update({ duty_q: v, duty_q_unit: u, choice: 0 });
          }}
        />
      </Row>
      <Row label="Differential head H">
        <UnitField
          dimension="head"
          value={getNum(s, "duty_h", 50)}
          unit={getStr(s, "duty_h_unit", "m")}
          onChange={(v, u) => {
            if (v !== null) update({ duty_h: v, duty_h_unit: u, choice: 0 });
          }}
        />
      </Row>
      <Checkbox
        label="Allow speed change (VFD)"
        checked={getBool(s, "allow_speed", true)}
        onChange={(v) => update({ allow_speed: v, choice: 0 })}
      />
      <Checkbox
        label="Allow impeller trim"
        checked={getBool(s, "allow_trim", true)}
        onChange={(v) => update({ allow_trim: v, choice: 0 })}
      />

      <Section title="Catalogue" />
      <p className="field-hint">
        Pick the *.pumpcurve.json files, one pump curve each. They are not saved in the project:
        after a page reload, pick them again. A new pick replaces the previous one.
      </p>
      <input
        className="field"
        type="file"
        multiple
        accept=".json"
        aria-label="Curve files"
        disabled={reading}
        onChange={(e) => {
          const files = Array.from(e.target.files ?? []);
          e.target.value = "";
          void pick(files);
        }}
      />
      {reading && <p className="form-loading">Reading the files…</p>}
      {view.source === "uploaded" && <Banner kind="ok">{`Curves loaded: ${view.curves}`}</Banner>}
      {view.source === "none" && <Banner>No curve files loaded: pick them above.</Banner>}
      {view.source === "folder" && <Banner>{`Using the project's folder: ${folder}`}</Banner>}
      {view.source !== "folder" && folder && (
        <p className="field-hint">{`Desktop folder saved in the project (kept): ${folder}`}</p>
      )}
      {pickError && <Banner kind="error">{pickError}</Banner>}
      {loadErrors.length > 0 && (
        <Banner kind="warn">
          Files not read:
          <ul>
            {loadErrors.map((line, i) => (
              <li key={i}>{line}</li>
            ))}
          </ul>
        </Banner>
      )}
      <Divider />

      <Section title="Ranked candidates (the selected row is sent to the canvas)" />
      <div className="grid-wrap">
        <table className="grid" aria-label="Ranked candidates">
          <thead>
            <tr>
              {(view.columns ?? []).map((c) => (
                <th key={c}>{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr
                key={i}
                className={i === choice ? "selected" : undefined}
                onClick={() => update({ choice: i })}
              >
                <th scope="row">
                  <button
                    type="button"
                    className="row-select"
                    aria-label={`Choose candidate ${i + 1}`}
                    aria-pressed={i === choice}
                  >
                    {row.cells[0]}
                  </button>
                </th>
                {row.cells.slice(1).map((cell, j) => (
                  <td key={j}>{cell}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Row label="Chosen">
        <span className="readout">{result?.state === "ok" ? result.status : "—"}</span>
      </Row>
      {rejections.length > 0 && (
        <div className="field-hint">
          Not offered:
          <ul>
            {rejections.map((line, i) => (
              <li key={i}>{line}</li>
            ))}
          </ul>
        </div>
      )}
      {error && <Banner kind="error">{error}</Banner>}
      {view.error && <Banner kind="error">{view.error}</Banner>}
      {failed && <Banner kind="error">{result.status}</Banner>}
    </div>
  );
}
