import { type Dispatch, useCallback, useEffect, useReducer, useRef, useState } from "react";
import type { Engine } from "../engine/client";
import type { CatalogEntry, EvaluateResult, PumpflowDoc } from "../engine/types";
import {
  type DocEdge,
  type DocNode,
  type View,
  docEdges,
  docNodes,
  newNodeId,
  sameEdge,
} from "./model";
import { connectEdge } from "./ports";

export const MAX_HISTORY = 100;
export const EVAL_DELAY_MS = 150;
/** Longest pause between two edits of the same settings that still share one undo step. */
export const MERGE_MS = 2000;

/** What the last commit changed, when it was a settings edit that a next one may join. */
export interface SettingsEdit {
  id: string;
  /** the changed setting keys, sorted, as JSON */
  keys: string;
  at: number;
}

export interface ProjectState {
  doc: PumpflowDoc | null;
  name: string;
  /** document snapshots, oldest first */
  past: PumpflowDoc[];
  future: PumpflowDoc[];
  /** the document as last opened or saved */
  saved: PumpflowDoc | null;
  dirty: boolean;
  /** bumped by every open; the canvas remounts (and fits or restores the view) */
  openId: number;
  /** cleared by every other change, undo, redo and save */
  lastEdit: SettingsEdit | null;
}

export const INITIAL_STATE: ProjectState = {
  doc: null,
  name: "",
  past: [],
  future: [],
  saved: null,
  dirty: false,
  openId: 0,
  lastEdit: null,
};

export type Action =
  | { type: "open"; doc: PumpflowDoc; name: string }
  /** back to the welcome screen */
  | { type: "close" }
  | { type: "move"; moves: Array<{ id: string; x: number; y: number }> }
  | { type: "add"; kind: string; settings: Record<string, unknown>; x: number; y: number }
  /** `at` (ms) is stamped by `useProject`; without it the edit never merges */
  | { type: "setSettings"; id: string; settings: Record<string, unknown>; at?: number }
  | { type: "remove"; nodeIds: string[]; edges: DocEdge[] }
  | { type: "connect"; edge: DocEdge; catalog: CatalogEntry[] }
  | { type: "disconnect"; edge: DocEdge }
  | { type: "undo" }
  | { type: "redo" }
  | { type: "markSaved" }
  /** evaluate again: the engine's inputs changed (catalogue files), not the document */
  | { type: "reevaluate" };

/** Record `doc` as the new current document (history + dirty); same doc = no-op. */
function commit(
  state: ProjectState,
  doc: PumpflowDoc,
  lastEdit: SettingsEdit | null = null,
): ProjectState {
  if (!state.doc || doc === state.doc) return state;
  const past = [...state.past, state.doc].slice(-MAX_HISTORY);
  return { ...state, doc, past, future: [], dirty: doc !== state.saved, lastEdit };
}

/** The keys whose values differ (by content: every encode makes new objects). */
function changedKeys(a: Record<string, unknown>, b: Record<string, unknown>): string {
  const keys = [...new Set([...Object.keys(a), ...Object.keys(b)])];
  return JSON.stringify(
    keys.filter((k) => JSON.stringify(a[k]) !== JSON.stringify(b[k])).sort(),
  );
}

export function reduce(state: ProjectState, action: Action): ProjectState {
  switch (action.type) {
    case "open":
      return {
        doc: action.doc,
        name: action.name,
        past: [],
        future: [],
        saved: action.doc,
        dirty: false,
        openId: state.openId + 1,
        lastEdit: null,
      };
    case "close":
      return { ...INITIAL_STATE, openId: state.openId + 1 };
    case "move": {
      if (!state.doc) return state;
      const moves = new Map(action.moves.map((m) => [m.id, m]));
      let changed = false;
      const nodes = docNodes(state.doc).map((n) => {
        const m = moves.get(n.id);
        if (!m || (m.x === n.x && m.y === n.y)) return n;
        changed = true;
        return { ...n, x: m.x, y: m.y };
      });
      return changed ? commit(state, { ...state.doc, nodes }) : state;
    }
    case "add": {
      if (!state.doc) return state;
      const old = docNodes(state.doc);
      const node: DocNode = {
        id: newNodeId(action.kind, old.map((n) => n.id)),
        kind: action.kind,
        x: action.x,
        y: action.y,
        settings: action.settings,
      };
      return commit(state, { ...state.doc, nodes: [...old, node] });
    }
    case "setSettings": {
      if (!state.doc) return state;
      const node = docNodes(state.doc).find((n) => n.id === action.id);
      if (!node || node.settings === action.settings) return state;
      const nodes = docNodes(state.doc).map((n) =>
        n.id === action.id ? { ...n, settings: action.settings } : n,
      );
      const edit =
        action.at === undefined
          ? null
          : { id: action.id, keys: changedKeys(node.settings ?? {}, action.settings), at: action.at };
      const next = commit(state, { ...state.doc, nodes }, edit);
      const last = state.lastEdit;
      if (!edit || !last || last.id !== edit.id || last.keys !== edit.keys) return next;
      const gap = edit.at - last.at; // from the previous edit: the window slides
      // merging keeps the history as it was before the first edit of the run
      return gap >= 0 && gap <= MERGE_MS ? { ...next, past: state.past } : next;
    }
    case "remove": {
      if (!state.doc) return state;
      const gone = new Set(action.nodeIds);
      const oldNodes = docNodes(state.doc);
      const oldEdges = docEdges(state.doc);
      const nodes = oldNodes.filter((n) => !gone.has(n.id));
      const edges = oldEdges.filter(
        (e) =>
          !gone.has(e.src_node) &&
          !gone.has(e.dst_node) &&
          !action.edges.some((x) => sameEdge(x, e)),
      );
      if (nodes.length === oldNodes.length && edges.length === oldEdges.length) return state;
      return commit(state, { ...state.doc, nodes, edges });
    }
    case "connect": {
      if (!state.doc) return state;
      const old = docEdges(state.doc);
      const edges = connectEdge(docNodes(state.doc), old, action.catalog, action.edge);
      if (edges === null || edges === old) return state;
      return commit(state, { ...state.doc, edges });
    }
    case "disconnect": {
      if (!state.doc) return state;
      const old = docEdges(state.doc);
      const edges = old.filter((e) => !sameEdge(e, action.edge));
      return edges.length === old.length ? state : commit(state, { ...state.doc, edges });
    }
    case "undo": {
      const prev = state.past[state.past.length - 1];
      if (!state.doc || !prev) return state;
      return {
        ...state,
        doc: prev,
        past: state.past.slice(0, -1),
        future: [state.doc, ...state.future],
        dirty: prev !== state.saved,
        lastEdit: null,
      };
    }
    case "redo": {
      const next = state.future[0];
      if (!state.doc || !next) return state;
      return {
        ...state,
        doc: next,
        past: [...state.past, state.doc].slice(-MAX_HISTORY),
        future: state.future.slice(1),
        dirty: next !== state.saved,
        lastEdit: null,
      };
    }
    case "reevaluate":
      return state; // handled by useProject
    case "markSaved":
      return state.doc ? { ...state, saved: state.doc, dirty: false, lastEdit: null } : state;
  }
}

/** The document as it is written to disk (view replaced when given). */
export function saveDocument(doc: PumpflowDoc, view?: View): PumpflowDoc {
  return view ? { ...doc, view } : doc;
}

/** Desktop format: indent 2, non-ASCII kept, trailing newline. */
export function serializeDocument(doc: PumpflowDoc, view?: View): string {
  return JSON.stringify(saveDocument(doc, view), null, 2) + "\n";
}

export interface UseProject {
  state: ProjectState;
  dispatch: Dispatch<Action>;
  result: EvaluateResult | null;
  evalError: string;
}

/** The project store: reducer state plus debounced, order-safe evaluation. */
export function useProject(
  engine: Pick<Engine, "evaluate"> | null,
  sep: "." | "," = ".",
): UseProject {
  const [state, send] = useReducer(reduce, INITIAL_STATE);
  const [revision, setRevision] = useState(0);
  // the clock is read here so that the reducer stays pure
  const dispatch = useCallback((action: Action) => {
    if (action.type === "reevaluate") setRevision((r) => r + 1);
    send(action.type === "setSettings" ? { at: Date.now(), ...action } : action);
  }, []);
  const [result, setResult] = useState<EvaluateResult | null>(null);
  const [evalError, setEvalError] = useState("");
  const counter = useRef(0);
  const { doc } = state;

  useEffect(() => {
    if (!engine || !doc) return;
    const id = ++counter.current;
    const timer = setTimeout(() => {
      (sep === "." ? engine.evaluate(doc) : engine.evaluate(doc, sep)).then(
        (r) => {
          if (id !== counter.current) return;
          setResult(r);
          setEvalError("");
        },
        (err: unknown) => {
          if (id === counter.current) setEvalError(String(err));
        },
      );
    }, EVAL_DELAY_MS);
    return () => clearTimeout(timer);
  }, [engine, doc, sep, revision]);

  return { state, dispatch, result, evalError };
}
