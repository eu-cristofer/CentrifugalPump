import { beforeEach, describe, expect, it } from "vitest";
import {
  DEFAULT_PANEL_WIDTH,
  MAX_PANEL_WIDTH,
  MIN_PANEL_WIDTH,
  PANEL_WIDTH_KEY,
  clampPanelWidth,
  loadPanelWidth,
  maxPanelWidth,
  savePanelWidth,
} from "./panelWidth";

beforeEach(() => {
  localStorage.clear();
});

describe("clampPanelWidth", () => {
  it("raises a width below the minimum", () => {
    expect(clampPanelWidth(100, 1600)).toBe(MIN_PANEL_WIDTH);
  });

  it("caps at 60 % of the viewport", () => {
    expect(clampPanelWidth(900, 1200)).toBe(720);
  });

  it("caps at 960 on a very wide viewport", () => {
    expect(clampPanelWidth(2000, 3000)).toBe(MAX_PANEL_WIDTH);
  });

  it("keeps a width inside the limits", () => {
    expect(clampPanelWidth(500, 1600)).toBe(500);
  });

  it("never lets the maximum fall below the minimum", () => {
    expect(maxPanelWidth(400)).toBe(MIN_PANEL_WIDTH);
    expect(clampPanelWidth(900, 400)).toBe(MIN_PANEL_WIDTH);
  });
});

describe("loadPanelWidth", () => {
  it("gives the default when nothing is saved", () => {
    expect(loadPanelWidth(1600)).toBe(DEFAULT_PANEL_WIDTH);
  });

  it("gives the default for a damaged value", () => {
    localStorage.setItem(PANEL_WIDTH_KEY, "wide");
    expect(loadPanelWidth(1600)).toBe(DEFAULT_PANEL_WIDTH);
  });

  it("clamps an out-of-range value", () => {
    localStorage.setItem(PANEL_WIDTH_KEY, "5000");
    expect(loadPanelWidth(1600)).toBe(MAX_PANEL_WIDTH);
    localStorage.setItem(PANEL_WIDTH_KEY, "10");
    expect(loadPanelWidth(1600)).toBe(MIN_PANEL_WIDTH);
  });

  it("round-trips a saved width", () => {
    savePanelWidth(555);
    expect(localStorage.getItem(PANEL_WIDTH_KEY)).toBe("555");
    expect(loadPanelWidth(1600)).toBe(555);
  });
});
