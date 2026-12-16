import { vi } from "vitest";

type XRange = (u: unknown, min: number, max: number) => [number | null, number | null];

/** Test double for the `uplot` module (jsdom has no canvas): records what it is given. */
export interface MockOptions {
  width: number;
  height: number;
  series: Array<{ label?: string; stroke?: string; dash?: number[]; paths?: unknown }>;
  scales?: { x?: { range?: XRange }; y?: { auto?: boolean; range?: unknown } };
  axes?: Array<{ show?: boolean; label?: string }>;
  cursor?: { sync?: { key: string }; drag?: { x?: boolean; y?: boolean } };
  hooks?: { draw?: Array<(u: unknown) => void> };
}

export const plots: FakePlot[] = [];
export const failure = { next: false };

/** The x scale uPlot would give the data: first to last value. */
function xScale(data: unknown): { min?: number; max?: number } {
  const xs = (data as number[][])[0] ?? [];
  return xs.length ? { min: xs[0]!, max: xs[xs.length - 1]! } : {};
}

export class FakePlot {
  data: unknown;
  width: number;
  /** series state as uPlot keeps it; `show` is what the legend toggles */
  series: Array<{ label?: string; show: boolean }>;
  ctx: { canvas: HTMLCanvasElement };
  scales: Record<string, { min?: number; max?: number }>;
  /** the plot area that takes pointer and wheel events */
  over: HTMLDivElement;
  bbox: { left: number; top: number; width: number; height: number };
  cursor: { drag: { x?: boolean; y?: boolean } };
  setData = vi.fn((d: unknown) => {
    this.data = d;
    this.scales.x = xScale(d);
  });
  setScale = vi.fn((key: string, range: { min: number; max: number }) => {
    this.scales[key] = { ...range };
  });
  posToVal = vi.fn((pos: number, key: string) => {
    const { min = 0, max = 0 } = this.scales[key] ?? {};
    return min + (pos / this.bbox.width) * (max - min);
  });
  setSize = vi.fn();
  redraw = vi.fn();
  destroy = vi.fn();

  constructor(
    readonly opts: MockOptions,
    data: unknown,
    readonly target: HTMLElement,
  ) {
    if (failure.next) {
      failure.next = false;
      throw new Error("no canvas");
    }
    this.data = data;
    this.width = opts.width;
    this.series = opts.series.map((s) => ({ ...s, show: true }));
    const canvas = document.createElement("canvas");
    canvas.width = opts.width;
    canvas.height = opts.height;
    this.ctx = { canvas };
    this.scales = { x: xScale(data) };
    this.bbox = { left: 0, top: 0, width: opts.width, height: opts.height };
    this.cursor = { drag: { ...opts.cursor?.drag } };
    this.over = document.createElement("div");
    target.appendChild(this.over);
    plots.push(this);
  }
}

export function resetPlots(): void {
  plots.length = 0;
  failure.next = false;
}
