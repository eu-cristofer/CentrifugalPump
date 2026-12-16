import { Suspense, lazy, useCallback, useEffect, useRef, useState } from "react";
import Canvas, { type CanvasHandle } from "./canvas/Canvas";
import Toolbox from "./canvas/Toolbox";
import type { Engine } from "./engine/client";
import { spawnEngine } from "./engine/spawn";
import type { BundledExample, CatalogEntry, Progress, PumpflowDoc } from "./engine/types";
import { parseProject, saveProjectText } from "./project/files";
import {
  type RecentEntry,
  clearRecent,
  forgetRecent,
  loadRecent,
  recentEnabled,
  rememberRecent,
  setRecentEnabled,
} from "./project/recent";
import Welcome from "./Welcome";
import { type DecimalSep, decimalSep, setDecimalSep } from "./decimal";
import { serializeDocument, useProject } from "./project/store";
import {
  type OfflineHandle,
  type OfflineState,
  megabytes,
  offlineLabel,
  registerServiceWorker,
} from "./sw/register";

// The property forms (and the charts they draw) load on first use: the first screen
// needs only the canvas.
const FormPanel = lazy(() => import("./forms/FormPanel"));

const EMPTY_DOC: PumpflowDoc = {
  meta: { unit_preset: "SI", schema_version: 2 },
  nodes: [],
  edges: [],
};

export default function App() {
  const [engine, setEngine] = useState<Engine | null>(null);
  const [progress, setProgress] = useState<Progress | null>(null);
  const [catalog, setCatalog] = useState<CatalogEntry[] | null>(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [dragging, setDragging] = useState(false);
  const [openForm, setOpenForm] = useState<string | null>(null);
  const [offline, setOffline] = useState<OfflineState>({ kind: "none" });
  const offlineRef = useRef<OfflineHandle | null>(null);
  const canvasRef = useRef<CanvasHandle>(null);
  const [sep, setSep] = useState<DecimalSep>(decimalSep());
  const [examples, setExamples] = useState<BundledExample[] | null>(null);
  const [recent, setRecent] = useState<RecentEntry[]>(loadRecent);
  const [remember, setRemember] = useState<boolean>(recentEnabled);
  const { state, dispatch, result, evalError } = useProject(catalog ? engine : null, sep);
  const { doc, name, dirty, past, future, openId } = state;

  useEffect(() => {
    let live = true;
    const e = spawnEngine(setProgress);
    setEngine(e);
    e.ready
      .then(() => e.catalog())
      .then(
        (c) => {
          if (!live) return;
          setCatalog(c);
          // the welcome lists them; a failure only empties the list
          e.examples().then(
            (list) => live && setExamples(list),
            () => live && setExamples([]),
          );
        },
        (err: unknown) => live && setError(String(err)),
      );
    return () => {
      live = false;
      e.dispose();
      setEngine(null);
    };
  }, []);

  useEffect(() => {
    // production build only: a no-op in dev and in tests
    const handle = registerServiceWorker(setOffline);
    offlineRef.current = handle;
    return () => {
      handle?.dispose();
      offlineRef.current = null;
    };
  }, []);

  /** Open a parsed project; `text` (the file as read) puts it in the recent list. */
  const openParsed = useCallback(
    (next: PumpflowDoc, docName: string, text?: string) => {
      if (dirty && !window.confirm("Discard unsaved changes?")) return;
      setError("");
      setMessage("");
      setOpenForm(null);
      dispatch({ type: "open", doc: next, name: docName });
      if (text !== undefined) setRecent(rememberRecent(docName, text));
    },
    [dirty, dispatch],
  );

  const openDoc = useCallback(
    async (file: File) => {
      try {
        const text = await file.text();
        openParsed(parseProject(text), file.name, text);
      } catch (err) {
        setError(err instanceof Error ? err.message : String(err));
      }
    },
    [openParsed],
  );

  const openRecent = useCallback(
    (entry: RecentEntry) => {
      try {
        openParsed(parseProject(entry.text), entry.name, entry.text);
      } catch (err) {
        setError(err instanceof Error ? err.message : String(err));
      }
    },
    [openParsed],
  );

  const openDemo = useCallback(async () => {
    if (!engine) return;
    try {
      openParsed(await engine.demoPipeline(), "untitled.pumpflow");
    } catch (err) {
      setError(String(err));
    }
  }, [engine, openParsed]);

  const closeProject = useCallback(() => {
    if (dirty && !window.confirm("Discard unsaved changes?")) return;
    setOpenForm(null);
    setMessage("");
    setError("");
    dispatch({ type: "close" });
  }, [dirty, dispatch]);

  const save = useCallback(async () => {
    if (!doc) return;
    try {
      const text = serializeDocument(doc, canvasRef.current?.view());
      const saved = await saveProjectText(text, name || "project");
      if (saved) {
        dispatch({ type: "markSaved" });
        setMessage(`Saved ${saved}`);
        setRecent(rememberRecent(saved, text));
      }
    } catch (err) {
      setError(String(err));
    }
  }, [doc, name, dispatch]);

  const addNode = useCallback(
    async (kind: string) => {
      if (!engine || !doc) return;
      try {
        const settings = await engine.defaultSettings(kind);
        const c = canvasRef.current?.center() ?? { x: 0, y: 0 };
        dispatch({ type: "add", kind, settings, x: Math.round(c.x), y: Math.round(c.y) });
      } catch (err) {
        setError(String(err));
      }
    },
    [engine, doc, dispatch],
  );

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const mod = e.ctrlKey || e.metaKey;
      if (!mod) return;
      const t = e.target as HTMLElement | null;
      if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.isContentEditable)) return;
      const key = e.key.toLowerCase();
      if (key === "z") {
        e.preventDefault();
        dispatch({ type: e.shiftKey ? "redo" : "undo" });
      } else if (key === "y") {
        e.preventDefault();
        dispatch({ type: "redo" });
      } else if (key === "s") {
        e.preventDefault();
        void save();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [dispatch, save]);

  useEffect(() => {
    if (!dirty) return;
    const guard = (e: BeforeUnloadEvent) => {
      e.preventDefault();
      e.returnValue = "";
    };
    window.addEventListener("beforeunload", guard);
    return () => window.removeEventListener("beforeunload", guard);
  }, [dirty]);

  const pct = progress ? Math.round((progress.loaded / progress.total) * 100) : 0;

  if (!catalog) {
    return (
      <main className="page">
        <h1>PumpFlow Web</h1>
        {!error && (
          <div className="loading">
            <div className="bar">
              <div className="bar-fill" style={{ width: `${pct}%` }} />
            </div>
            <p>Starting the Python engine{progress ? ` (${progress.stage}, ${pct}%)` : ""}</p>
            {offline.kind === "saving" && (
              <p>
                First start: saving PumpFlow for offline use
                {offline.total > 0
                  ? ` (${megabytes(offline.loaded)} of ${megabytes(offline.total)})`
                  : ""}
              </p>
            )}
          </div>
        )}
        {error && <p className="error-text">{error}</p>}
      </main>
    );
  }

  return (
    <div
      className={dragging ? "editor dragging" : "editor"}
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        const file = e.dataTransfer.files[0];
        if (file) void openDoc(file);
      }}
    >
      <header className="topbar">
        {doc ? (
          <button
            type="button"
            className="brand brand-home"
            title="Close the project and go back to the welcome screen"
            onClick={closeProject}
          >
            PumpFlow
          </button>
        ) : (
          <strong className="brand">PumpFlow</strong>
        )}
        <label className="btn">
          Open
          <input
            type="file"
            accept=".pumpflow,application/json"
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) void openDoc(file);
              e.target.value = "";
            }}
          />
        </label>
        <button type="button" className="btn" disabled={!doc} onClick={() => void save()}>
          Save
        </button>
        <button
          type="button"
          className="btn"
          disabled={past.length === 0}
          onClick={() => dispatch({ type: "undo" })}
        >
          Undo
        </button>
        <button
          type="button"
          className="btn"
          disabled={future.length === 0}
          onClick={() => dispatch({ type: "redo" })}
        >
          Redo
        </button>
        {/* relative: the site is one level above the app (offline rule: no URLs) */}
        <a
          className="btn"
          href="../"
          target="_blank"
          rel="noopener noreferrer"
        >
          Docs
        </a>
        <label className="decimal-choice" title="Decimal separator of the numbers shown (reports follow their language)">
          Decimal
          <select
            aria-label="Decimal separator"
            value={sep}
            onChange={(e) => {
              const next: DecimalSep = e.target.value === "," ? "," : ".";
              setDecimalSep(next);
              setSep(next);
            }}
          >
            <option value=".">Point (1234.56)</option>
            <option value=",">Comma (1234,56)</option>
          </select>
        </label>
        <span className="file-name">
          {name}
          {dirty ? " •" : ""}
        </span>
        <span className="topbar-message">{error || evalError || message}</span>
        {offline.kind !== "none" && (
          <span className={`offline-state offline-${offline.kind}`} role="status">
            {offlineLabel(offline)}
            {offline.kind === "update" && (
              <button
                type="button"
                className="btn offline-update"
                onClick={() => offlineRef.current?.applyUpdate()}
              >
                Reload
              </button>
            )}
          </span>
        )}
      </header>

      <div className="workspace">
        {doc ? (
          <>
            <Toolbox catalog={catalog} onAdd={(kind) => void addNode(kind)} />
            <Canvas
              doc={doc}
              catalog={catalog}
              result={result}
              openId={openId}
              dispatch={dispatch}
              onOpenNode={setOpenForm}
              handle={canvasRef}
            />
            {engine && openForm && (
              <Suspense fallback={null}>
                <FormPanel
                  engine={engine}
                  doc={doc}
                  catalog={catalog}
                  result={result}
                  nodeId={openForm}
                  dispatch={dispatch}
                  onClose={() => setOpenForm(null)}
                />
              </Suspense>
            )}
          </>
        ) : (
          <div className="welcome-scroll">
            <Welcome
              examples={examples}
              recent={recent}
              remember={remember}
              onRemember={(on) => {
                setRecentEnabled(on);
                setRemember(recentEnabled());
                setRecent(loadRecent());
              }}
              onNew={() => openParsed(EMPTY_DOC, "untitled.pumpflow")}
              onOpenFile={(file) => void openDoc(file)}
              onOpenRecent={openRecent}
              onOpenExample={(ex) => openParsed(ex.doc, ex.file)}
              onDemo={() => void openDemo()}
              onForget={(n) => setRecent(forgetRecent(n))}
              onClearRecent={() => setRecent(clearRecent())}
            />
          </div>
        )}
      </div>
    </div>
  );
}
