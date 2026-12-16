import { afterEach, beforeEach, describe, expect, it } from "vitest";
import {
  MAX_RECENT,
  MAX_TEXT,
  RECENT_KEY,
  clearRecent,
  recentEnabled,
  setRecentEnabled,
  forgetRecent,
  loadRecent,
  rememberRecent,
} from "./recent";

afterEach(() => localStorage.clear());

describe("recent projects: opt-in", () => {
  it("keeps nothing until the viewer turns it on", () => {
    expect(recentEnabled()).toBe(false);
    expect(rememberRecent("a.pumpflow", "{}")).toEqual([]);
    expect(localStorage.getItem(RECENT_KEY)).toBeNull();
  });

  it("turning it off deletes the kept copies", () => {
    setRecentEnabled(true);
    rememberRecent("a.pumpflow", "{}");
    expect(loadRecent()).toHaveLength(1);
    setRecentEnabled(false);
    expect(localStorage.getItem(RECENT_KEY)).toBeNull();
    setRecentEnabled(true);
    expect(loadRecent()).toEqual([]);
  });
});

describe("recent projects", () => {
  beforeEach(() => setRecentEnabled(true));

  it("keeps the newest first, one entry per name, at most MAX_RECENT", () => {
    for (let i = 0; i < MAX_RECENT + 2; i++) rememberRecent(`p${i}.pumpflow`, `{"nodes":[${i}]}`);
    rememberRecent("p3.pumpflow", '{"nodes":[]}');
    const names = loadRecent().map((e) => e.name);
    expect(names).toHaveLength(MAX_RECENT);
    expect(names[0]).toBe("p3.pumpflow");
    expect(names.filter((n) => n === "p3.pumpflow")).toHaveLength(1);
    expect(loadRecent()[0]!.text).toBe('{"nodes":[]}');
  });

  it("does not remember a project larger than MAX_TEXT", () => {
    rememberRecent("big.pumpflow", "x".repeat(MAX_TEXT + 1));
    expect(loadRecent()).toEqual([]);
  });

  it("forgets one entry or all of them", () => {
    rememberRecent("a.pumpflow", "{}");
    rememberRecent("b.pumpflow", "{}");
    expect(forgetRecent("a.pumpflow").map((e) => e.name)).toEqual(["b.pumpflow"]);
    expect(clearRecent()).toEqual([]);
    expect(loadRecent()).toEqual([]);
  });

  it("ignores damaged storage", () => {
    localStorage.setItem(RECENT_KEY, "not json");
    expect(loadRecent()).toEqual([]);
    localStorage.setItem(RECENT_KEY, JSON.stringify([{ name: 1 }, { name: "ok", opened: "t", text: "{}" }]));
    expect(loadRecent().map((e) => e.name)).toEqual(["ok"]);
  });
});
