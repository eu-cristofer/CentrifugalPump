/**
 * Width of the right-side form panel: limits, clamping and the per-viewer
 * memory kept in localStorage (same access pattern as `decimal.ts`).  A width
 * is a display preference, never project data.
 */

export const DEFAULT_PANEL_WIDTH = 420;
export const MIN_PANEL_WIDTH = 320;
export const MAX_PANEL_WIDTH = 960;
export const PANEL_WIDTH_KEY = "pumpflow.ui.panelWidth";

/** Largest width allowed in a window of `viewport` px: 60 % of it, at most 960, at least the minimum. */
export function maxPanelWidth(viewport: number): number {
  const sixty = Number.isFinite(viewport) ? Math.floor(0.6 * viewport) : MAX_PANEL_WIDTH;
  return Math.max(MIN_PANEL_WIDTH, Math.min(sixty, MAX_PANEL_WIDTH));
}

/** `px` forced into [minimum, maximum for `viewport`]; a non-number gives the default (clamped). */
export function clampPanelWidth(px: number, viewport: number): number {
  const value = Number.isFinite(px) ? Math.round(px) : DEFAULT_PANEL_WIDTH;
  return Math.min(Math.max(value, MIN_PANEL_WIDTH), maxPanelWidth(viewport));
}

/** The remembered width (clamped), or the default when missing or damaged. */
export function loadPanelWidth(viewport: number): number {
  try {
    const raw = globalThis.localStorage?.getItem(PANEL_WIDTH_KEY);
    if (raw === null || raw === undefined || raw.trim() === "") {
      return clampPanelWidth(DEFAULT_PANEL_WIDTH, viewport);
    }
    return clampPanelWidth(Number(raw), viewport);
  } catch {
    return clampPanelWidth(DEFAULT_PANEL_WIDTH, viewport);
  }
}

/** Remember `px` for this viewer. */
export function savePanelWidth(px: number): void {
  try {
    globalThis.localStorage?.setItem(PANEL_WIDTH_KEY, String(Math.round(px)));
  } catch {
    /* private window or blocked storage: the width lasts this session */
  }
}
