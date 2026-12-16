import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import type { ExplorerView, FitSeries } from "../engine/types";
import { downloadBlob } from "../forms/download";
import ExplorerChart from "./ExplorerChart";
import PerformanceChart from "./PerformanceChart";
import { pngName } from "./png";
import { plots, resetPlots } from "./uplotMock";

vi.mock("uplot", async () => ({ default: (await import("./uplotMock")).FakePlot }));
vi.mock("../forms/download", () => ({ downloadBlob: vi.fn() }));

const context = {
  font: "",
  fillStyle: "",
  strokeStyle: "",
  lineWidth: 1,
  textBaseline: "",
  measureText: vi.fn(() => ({ width: 40 })),
  fillRect: vi.fn(),
  fillText: vi.fn(),
  drawImage: vi.fn(),
  setTransform: vi.fn(),
  setLineDash: vi.fn(),
  beginPath: vi.fn(),
  moveTo: vi.fn(),
  lineTo: vi.fn(),
  arc: vi.fn(),
  fill: vi.fn(),
  stroke: vi.fn(),
};

beforeEach(() => {
  resetPlots();
  vi.clearAllMocks();
  vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue(
    context as unknown as CanvasRenderingContext2D,
  );
  vi.spyOn(HTMLCanvasElement.prototype, "toBlob").mockImplementation((cb) => cb(new Blob()));
});
afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

const block = { q: [1, 2, 3], head: [30, 20, 10], power: [1, 2, 3], eff: [10, 20, 15] };
const fit: FitSeries = { degree: 3, points: block, poly: block, spline: block };
const show = { poly: true, spline: true, points: true };
const click = (name: string) => fireEvent.click(screen.getByRole("button", { name }));

describe("ChartStack", () => {
  it("restores the full x range on every panel", () => {
    render(<PerformanceChart fit={fit} show={show} />);
    click("Reset zoom");
    expect(plots).toHaveLength(3);
    for (const p of plots) expect(p.setScale).toHaveBeenCalledWith("x", { min: 1, max: 3 });
    expect(screen.getByText(/Drag across a chart to zoom/)).toBeTruthy();
  });

  it("saves one PNG of all panels named after the pump tag", async () => {
    render(<PerformanceChart fit={fit} show={show} pumpTag="P-9001A" />);
    click("Save PNG");
    await waitFor(() =>
      expect(downloadBlob).toHaveBeenCalledWith(expect.any(Blob), "P-9001A_curve.png"),
    );
    expect(context.drawImage).toHaveBeenCalledTimes(3);
    expect(context.fillRect).toHaveBeenCalledTimes(1);
  });

  it("leaves a panel's hidden series out of its legend", () => {
    render(<PerformanceChart fit={fit} show={show} />);
    plots[0]!.series[3]!.show = false; // the spline of the head panel
    click("Save PNG");
    const labels = context.fillText.mock.calls.map((c) => c[0]);
    expect(labels.filter((l) => l === "Spline")).toHaveLength(2);
    expect(labels.filter((l) => l === "Data")).toHaveLength(3);
  });

  it("says so when the browser cannot draw the image", async () => {
    vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue(null);
    render(<PerformanceChart fit={fit} show={show} />);
    click("Save PNG");
    expect(await screen.findByText(/could not be saved/)).toBeTruthy();
    expect(downloadBlob).not.toHaveBeenCalled();
  });

  it("names the explorer image after the first model's tag", async () => {
    const view: ExplorerView = {
      models: [{ index: 0, label: "P-9002A fit", pump_tag: "P-9002A", poly: block, spline: null }],
      testsets: [],
      corrected: [],
      points: [],
      rated_q: null,
      span: [1, 3],
      readout: { q: null, rows: [] },
    };
    render(<ExplorerChart view={view} />);
    click("Save PNG");
    await waitFor(() =>
      expect(downloadBlob).toHaveBeenCalledWith(
        expect.any(Blob),
        "P-9002A_performance_explorer.png",
      ),
    );
  });
});

describe("pngName", () => {
  it("replaces unsafe characters and falls back without a tag", () => {
    expect(pngName("P 1/A", "curve", "x.png")).toBe("P_1_A_curve.png");
    expect(pngName("  ", "curve", "x.png")).toBe("x.png");
    expect(pngName(undefined, "curve", "x.png")).toBe("x.png");
  });
});
