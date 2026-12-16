/**
 * Recent projects for the welcome screen, as the desktop lists them.
 *
 * A browser cannot reopen a file by its path, so each entry keeps the project text
 * itself.  Projects can be confidential, so this is **opt-in**: nothing is kept until
 * the viewer turns on "Remember projects I open" (docs/web.md, "What stays on the
 * machine"), and turning it off deletes the copies.  It lives only in this browser's
 * localStorage: at most MAX_RECENT entries, none larger than MAX_TEXT, and every
 * access is guarded, because storage can be blocked or full.
 */

export const RECENT_KEY = "pumpflow.recent.v1";
export const RECENT_ON_KEY = "pumpflow.recent.on";

export function recentEnabled(): boolean {
  try {
    return globalThis.localStorage?.getItem(RECENT_ON_KEY) === "1";
  } catch {
    return false;
  }
}

/** Turn remembering on or off; off also deletes every kept copy. */
export function setRecentEnabled(on: boolean): void {
  try {
    if (on) globalThis.localStorage?.setItem(RECENT_ON_KEY, "1");
    else {
      globalThis.localStorage?.removeItem(RECENT_ON_KEY);
      globalThis.localStorage?.removeItem(RECENT_KEY);
    }
  } catch {
    // storage blocked: nothing is kept either way
  }
}
export const MAX_RECENT = 5;
/** Larger projects are opened normally but not remembered. */
export const MAX_TEXT = 1_000_000;

export interface RecentEntry {
  name: string;
  /** ISO time of the last open or save */
  opened: string;
  text: string;
}

function isEntry(x: unknown): x is RecentEntry {
  if (typeof x !== "object" || x === null) return false;
  const e = x as Record<string, unknown>;
  return typeof e.name === "string" && typeof e.opened === "string" && typeof e.text === "string";
}

export function loadRecent(): RecentEntry[] {
  if (!recentEnabled()) return [];
  try {
    const raw = globalThis.localStorage?.getItem(RECENT_KEY);
    const list: unknown = raw ? JSON.parse(raw) : [];
    return Array.isArray(list) ? list.filter(isEntry).slice(0, MAX_RECENT) : [];
  } catch {
    return [];
  }
}

function store(list: RecentEntry[]): RecentEntry[] {
  // drop the oldest entries until the list fits in the storage quota
  for (let n = list.length; n >= 0; n--) {
    try {
      globalThis.localStorage?.setItem(RECENT_KEY, JSON.stringify(list.slice(0, n)));
      return list.slice(0, n);
    } catch {
      // quota exceeded or storage blocked: try with fewer entries
    }
  }
  return [];
}

/** Put a project first in the list (replacing an entry of the same name). */
export function rememberRecent(name: string, text: string, now = new Date()): RecentEntry[] {
  if (!recentEnabled()) return [];
  const rest = loadRecent().filter((e) => e.name !== name);
  if (!name || text.length > MAX_TEXT) return rest;
  return store([{ name, opened: now.toISOString(), text }, ...rest].slice(0, MAX_RECENT));
}

export function forgetRecent(name: string): RecentEntry[] {
  return store(loadRecent().filter((e) => e.name !== name));
}

export function clearRecent(): RecentEntry[] {
  try {
    globalThis.localStorage?.removeItem(RECENT_KEY);
  } catch {
    // storage blocked: nothing was kept
  }
  return [];
}

/** "15 Dec 2026, 14:05" in the viewer's locale; the raw text if it is not a date. */
export function openedLabel(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}
