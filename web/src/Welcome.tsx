import type { BundledExample } from "./engine/types";
import { type RecentEntry, openedLabel } from "./project/recent";

/**
 * Welcome screen, as on the desktop (pumpflow/welcome.py): recent projects, the bundled
 * examples, and New / Open / Demo pipeline.  Shown when no project is open.
 */
export interface WelcomeProps {
  /** null while the engine is loading them */
  examples: BundledExample[] | null;
  recent: RecentEntry[];
  /** "Remember projects I open" (off by default: projects can be confidential) */
  remember: boolean;
  onRemember: (on: boolean) => void;
  onNew: () => void;
  onOpenFile: (file: File) => void;
  onOpenRecent: (entry: RecentEntry) => void;
  onOpenExample: (example: BundledExample) => void;
  onDemo: () => void;
  onForget: (name: string) => void;
  onClearRecent: () => void;
}

export default function Welcome({
  examples,
  recent,
  remember,
  onRemember,
  onNew,
  onOpenFile,
  onOpenRecent,
  onOpenExample,
  onDemo,
  onForget,
  onClearRecent,
}: WelcomeProps) {
  return (
    <section className="welcome" aria-labelledby="welcome-title">
      <header className="welcome-header">
        <h1 id="welcome-title" className="welcome-title">
          PumpFlow
        </h1>
        <p className="welcome-subtitle">
          API 610 Pump Performance Workbench — Factory Acceptance Test
        </p>
      </header>

      <div className="welcome-content">
        <div className="welcome-panel">
          <div className="welcome-section-head">
            <h2 className="welcome-section-label">Recent projects</h2>
            {recent.length > 0 && (
              <button type="button" className="welcome-link" onClick={onClearRecent}>
                Clear
              </button>
            )}
          </div>
          {!remember ? (
            <p className="welcome-placeholder">Not remembered in this browser</p>
          ) : recent.length === 0 ? (
            <p className="welcome-placeholder">No recent projects</p>
          ) : (
            <ul className="welcome-list">
              {recent.map((r) => (
                <li key={r.name} className="welcome-row">
                  <button
                    type="button"
                    className="welcome-item"
                    title={`Opened ${openedLabel(r.opened)}`}
                    onClick={() => onOpenRecent(r)}
                  >
                    <span className="welcome-item-title">{r.name}</span>
                    <span className="welcome-item-desc">{openedLabel(r.opened)}</span>
                  </button>
                  <button
                    type="button"
                    className="welcome-forget"
                    aria-label={`Forget ${r.name}`}
                    title="Remove from this list (the copy kept in this browser is deleted)"
                    onClick={() => onForget(r.name)}
                  >
                    ×
                  </button>
                </li>
              ))}
            </ul>
          )}
          <label className="welcome-note welcome-remember">
            <input
              type="checkbox"
              checked={remember}
              onChange={(e) => onRemember(e.target.checked)}
            />
            <span>
              Remember projects I open: a copy of each stays in this browser until you
              remove it. Leave off on a shared computer or for confidential projects.
            </span>
          </label>
        </div>

        <div className="welcome-panel">
          <div className="welcome-section-head">
            <h2 className="welcome-section-label">Examples</h2>
          </div>
          {examples === null ? (
            <p className="welcome-placeholder">Loading examples…</p>
          ) : examples.length === 0 ? (
            <p className="welcome-placeholder">No examples in this build</p>
          ) : (
            <ul className="welcome-list">
              {examples.map((ex) => (
                <li key={ex.file} className="welcome-row">
                  <button
                    type="button"
                    className="welcome-item"
                    onClick={() => onOpenExample(ex)}
                  >
                    <span className="welcome-item-title">{ex.title}</span>
                    <span className="welcome-item-desc">{ex.description}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      <footer className="welcome-footer">
        <p className="welcome-hint">You can also drop a .pumpflow file anywhere on this page.</p>
        <div className="welcome-actions">
          <button type="button" className="btn" onClick={onDemo}>
            Demo pipeline
          </button>
          <label className="btn">
            Open file…
            <input
              type="file"
              accept=".pumpflow,application/json"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) onOpenFile(file);
                e.target.value = "";
              }}
            />
          </label>
          <button type="button" className="btn btn-primary" onClick={onNew}>
            New empty canvas
          </button>
        </div>
      </footer>
    </section>
  );
}
