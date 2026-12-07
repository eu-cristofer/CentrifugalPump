import { type KeyboardEvent, useEffect, useId, useRef, useState } from "react";
import { createPortal } from "react-dom";
import type { PumpTypeCatalog, PumpTypeEntry } from "../engine/pumpTypes";
import { useEngine } from "./engineContext";
import { useLoaded } from "./useLoaded";
import "./pumpTypeGuide.css";

export interface PumpTypeGuideProps {
  value: string;
  readonly?: boolean;
  origin?: string;
  onConfirm?: (code: string) => void;
}
type Language = "en" | "pt";
type View = "construction" | "measurements";

export function pumpTypeDocumentationUrl(base = import.meta.env.BASE_URL, origin = window.location.origin) {
  return new URL("../concepts/pump-types.html", new URL(base, origin)).toString();
}

function Diagram({ svg, alt, unavailable }: { svg: string | null; alt: string; unavailable: string }) {
  const [failed, setFailed] = useState(false);
  return !svg || failed ? <span>{unavailable}</span> : (
    <img className="pump-type-diagram" src={`data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`} alt={alt} onError={() => setFailed(true)} />
  );
}

function svgFor(entry: PumpTypeEntry, view: View) {
  return view === "construction" ? entry.construction_svg : entry.measurement_svg;
}

function Preview({ value, data, view }: { value: string; data: PumpTypeCatalog; view: View }) {
  const [variant, setVariant] = useState("");
  const entry = data.entries.find((e) => e.code === value);
  const l = data.labels;
  if (!entry) return <p>{value ? <>{l.unknown}: <span>{value}</span></> : l.none}</p>;
  const variants = entry.construction_variants ?? [];
  const svg = view === "construction" ? (variants.find((v) => v.code === variant)?.svg ?? entry.construction_svg) : entry.measurement_svg;
  return <div className="pump-type-preview">
    <h3>{entry.code}</h3><p>{entry.description}</p>
    {variants.length > 0 && <select className="field" aria-label={data.labels.construction} value={variant} onChange={(e) => setVariant(e.target.value)}>
      <option value="">{entry.code} — {data.labels.construction}</option>
      {variants.map((v) => <option key={v.code} value={v.code}>{v.label}</option>)}
    </select>}
    {(entry.presentation_notes ?? []).map((note, i) => <p className="field-hint" key={i}>{note}</p>)}
    <ul>{entry.distinctions.map((d, i) => <li key={`${i}:${d}`}>{d}</li>)}</ul>
    <figure>
      <Diagram key={`${view}:${svg}`} svg={svg} alt={`${entry.alt} ${l[view]}`} unavailable={l.unavailable ?? ""} />
      {entry.generic && <figcaption>{entry.generic_note}</figcaption>}
    </figure>
    {view === "measurements" && <>
      <dl aria-label={l.measurements}>{entry.locations.map((loc) => <div key={loc.key}><dt>{loc.key.toUpperCase()}</dt><dd>{loc.label}</dd></div>)}</dl>
      <p className="field-hint">{l.location_note}</p>
    </>}
    <p className="field-hint">{l.check_datasheet}</p>
  </div>;
}

function Controls({ data, language, view, onLanguage, onView }: {
  data: PumpTypeCatalog | null; language: Language; view: View;
  onLanguage: (v: Language) => void; onView: (v: View) => void;
}) {
  const id = useId();
  return <div className="pump-type-controls">
    <label htmlFor={id}>{data?.labels.language ?? "Loading…"}
      <select id={id} aria-label={data?.labels.language ?? "Loading…"} className="field" value={language} onChange={(e) => onLanguage(e.target.value === "pt" ? "pt" : "en")}>
        <option value="en">EN</option><option value="pt">PT</option>
      </select>
    </label>
    {data && <div className="tool-bar">{(["construction", "measurements"] as const).map((v) =>
      <button type="button" className="tool-button" key={v} aria-pressed={view === v} onClick={() => onView(v)}>{data.labels[v]}</button>,
    )}</div>}
  </div>;
}

function Documentation({ data }: { data: PumpTypeCatalog }) {
  return <div><a href={pumpTypeDocumentationUrl()} target="_blank" rel="noopener noreferrer">{data.labels.documentation}</a>
    <p className="field-hint">{data.labels.documentation_offline}</p></div>;
}

interface ComparisonProps extends PumpTypeGuideProps {
  data: PumpTypeCatalog | null; language: Language; view: View;
  onLanguage: (v: Language) => void; onView: (v: View) => void;
  onClose: () => void; trigger: HTMLElement;
}

function Comparison({ value, readonly, origin, onConfirm, data, language, view, onLanguage, onView, onClose, trigger }: ComparisonProps) {
  const [openedValue] = useState(value);
  const [draft, setDraft] = useState(() => data?.entries.some((e) => e.code === value) ? value : "");
  const [family, setFamily] = useState("");
  const overlay = useRef<HTMLDivElement>(null);
  const dialog = useRef<HTMLDivElement>(null);
  const title = useId();
  const desc = useId();
  const filter = useId();
  const candidate = data?.entries.find((e) => e.code === draft);
  const canConfirm = !readonly && !!onConfirm && !!candidate && value === openedValue;
  const families = new Map(data?.entries.map((e) => [e.family, e.family_label]));

  useEffect(() => {
    const node = dialog.current;
    if (!node) return;
    const siblings = Array.from(document.body.children).filter((e) => e !== overlay.current).map((element) => ({ element, inert: element.getAttribute("inert") }));
    for (const { element } of siblings) element.setAttribute("inert", "");
    const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    node.focus();
    const contain = (e: FocusEvent) => { if (e.target instanceof Node && !node.contains(e.target)) node.focus(); };
    document.addEventListener("focusin", contain);
    return () => {
      document.removeEventListener("focusin", contain);
      document.body.style.overflow = overflow;
      for (const { element, inert } of siblings) {
        if (inert === null) element.removeAttribute("inert"); else element.setAttribute("inert", inert);
      }
      if (trigger.isConnected) trigger.focus();
    };
  }, [trigger]);

  const keyDown = (e: KeyboardEvent<HTMLDivElement>) => {
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); onClose(); return; }
    if (e.key !== "Tab" || !dialog.current) return;
    const items = Array.from(dialog.current.querySelectorAll<HTMLElement>('button:not(:disabled),select:not(:disabled),a[href]'));
    const first = items[0], last = items.at(-1), active = document.activeElement;
    if (!first || !last) { e.preventDefault(); dialog.current.focus(); return; }
    if (active === dialog.current || !dialog.current.contains(active) || (e.shiftKey ? active === first : active === last)) {
      e.preventDefault(); (e.shiftKey ? last : first).focus();
    }
  };

  return createPortal(<div className="pump-type-overlay" ref={overlay}>
    <div className="pump-type-dialog" ref={dialog} tabIndex={-1} role="dialog" aria-modal="true" aria-labelledby={title} aria-describedby={desc} aria-busy={!data} onKeyDown={keyDown}>
      <h2 id={title}>{data?.labels.title ?? "Loading…"}</h2>
      <p id={desc}>{data?.labels.check_datasheet ?? "Loading…"}</p>
      <Controls data={data} language={language} view={view} onLanguage={onLanguage} onView={onView} />
      {data ? <>
        <p>{data.labels.select}: <strong>{value || data.labels.none}</strong></p>
        {readonly && <p>{data.labels.readonly}</p>}{origin && <p>{data.labels.origin}: {origin}</p>}
        <label htmlFor={filter}>{data.labels.family_all}
          <select className="field" id={filter} value={family} onChange={(e) => setFamily(e.target.value)}>
            <option value="">{data.labels.family_all}</option>
            {Array.from(families, ([code, name]) => <option key={code} value={code}>{code} — {name}</option>)}
          </select>
        </label>
        <div className="pump-type-cards">{data.entries.filter((e) => !family || e.family === family).map((entry) => {
          const svg = svgFor(entry, view);
          return <button type="button" className="pump-type-card" key={entry.code} aria-label={`${data.labels.select} ${entry.code} — ${entry.description}`} aria-pressed={draft === entry.code} onClick={() => setDraft(entry.code)}>
            <strong>{entry.code}</strong><span>{entry.description}</span>
            <Diagram key={`${view}:${svg}`} svg={svg} alt="" unavailable={data.labels.unavailable ?? ""} />
            <span>{entry.generic_note}</span>
          </button>;
        })}</div>
        <Preview value={draft} data={data} view={view} /><Documentation data={data} />
      </> : <p role="status">Loading…</p>}
      <div className="tool-bar pump-type-actions">
        {!readonly && <button type="button" className="tool-button" disabled={!canConfirm} onClick={() => {
          if (canConfirm && candidate && onConfirm) { onClose(); onConfirm(candidate.code); }
        }}>{data?.labels.confirm ?? "Loading…"}</button>}
        <button type="button" className="tool-button" onClick={onClose}>{data?.labels[readonly ? "close" : "cancel"] ?? "Loading…"}</button>
      </div>
    </div>
  </div>, document.body);
}

/** Help below an existing selector: only explicit editable confirmation writes. */
export default function PumpTypeGuide({ value, readonly = false, origin, onConfirm }: PumpTypeGuideProps) {
  const engine = useEngine();
  const [language, setLanguage] = useState<Language>("en");
  const [view, setView] = useState<View>("construction");
  const [trigger, setTrigger] = useState<HTMLElement | null>(null);
  const loaded = useLoaded(async (e) => ({ engine: e, requested: language, data: await e.pumpTypeCatalog(language) }),
    null as { engine: typeof engine; requested: Language; data: PumpTypeCatalog } | null, language);
  const data = loaded?.engine === engine && loaded.requested === language && loaded.data.language === language ? loaded.data : null;
  if (data && !data.labels.title && !trigger) return null;
  return <>
    <section className="pump-type-guide" aria-label={data?.labels.title ?? "Loading…"} aria-busy={!data}>
      <Controls data={data} language={language} view={view} onLanguage={setLanguage} onView={setView} />
      {data ? <>
        {readonly && <p>{data.labels.readonly}</p>}{origin && <p>{data.labels.origin}: {origin}</p>}
        <Preview value={value} data={data} view={view} />
        <button type="button" className="tool-button" aria-haspopup="dialog" aria-expanded={!!trigger} onClick={(e) => setTrigger(e.currentTarget)}>{data.labels.compare}</button>
        <Documentation data={data} />
      </> : <p role="status">Loading…</p>}
    </section>
    {trigger && <Comparison value={value} readonly={readonly} origin={origin} onConfirm={onConfirm} data={data} language={language} view={view} onLanguage={setLanguage} onView={setView} onClose={() => setTrigger(null)} trigger={trigger} />}
  </>;
}
