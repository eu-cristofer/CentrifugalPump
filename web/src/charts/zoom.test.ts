import { describe, expect, it } from "vitest";
import {
  MIN_FRACTION,
  clampRange,
  dataExtent,
  panRange,
  wheelFactor,
  zoomRange,
} from "./zoom";

const full = { min: 0, max: 100 };

describe("zoom arithmetic", () => {
  it("reads the data extent", () => {
    expect(dataExtent([1, 2, 3])).toEqual({ min: 1, max: 3 });
    expect(dataExtent([])).toBeNull();
    expect(dataExtent(undefined)).toBeNull();
  });

  it("keeps the view inside the data and at least the minimum width", () => {
    expect(clampRange({ min: -10, max: 30 }, full)).toEqual({ min: 0, max: 40 });
    expect(clampRange({ min: 90, max: 130 }, full)).toEqual({ min: 60, max: 100 });
    expect(clampRange({ min: -50, max: 200 }, full)).toEqual(full);
    expect(clampRange({ min: 50, max: 50.5 }, full)).toEqual({ min: 49.25, max: 51.25 });
    expect(100 * MIN_FRACTION).toBe(2);
  });

  it("leaves a data range without width alone", () => {
    const view = { min: 4, max: 6 };
    expect(clampRange(view, { min: 5, max: 5 })).toEqual(view);
    expect(zoomRange(view, 0.5, 5, { min: 5, max: 5 })).toEqual(view);
  });

  it("zooms about the anchor", () => {
    expect(zoomRange(full, 0.5, 25, full)).toEqual({ min: 12.5, max: 62.5 });
    expect(zoomRange({ min: 20, max: 60 }, 0.5, 20, full)).toEqual({ min: 20, max: 40 });
    expect(zoomRange({ min: 12.5, max: 62.5 }, 2, 25, full)).toEqual(full);
    expect(zoomRange({ min: 49, max: 51 }, 0.5, 50, full)).toEqual({ min: 49, max: 51 });
  });

  it("pans up to the edges without changing the width", () => {
    const view = { min: 20, max: 40 };
    expect(panRange(view, 5, full)).toEqual({ min: 25, max: 45 });
    expect(panRange(view, 100, full)).toEqual({ min: 80, max: 100 });
    expect(panRange(view, -100, full)).toEqual({ min: 0, max: 20 });
  });

  it("turns wheel events into bounded factors", () => {
    expect(wheelFactor(-100, 0)).toBeLessThan(1);
    expect(wheelFactor(100, 0)).toBeGreaterThan(1);
    expect(wheelFactor(5000, 0)).toBe(wheelFactor(100, 0));
    expect(wheelFactor(3, 1)).toBe(wheelFactor(48, 0));
  });
});
