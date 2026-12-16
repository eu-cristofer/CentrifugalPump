import type uPlot from "uplot";
import { downloadBlob } from "../forms/download";
import { type ChartSeries, cssVar } from "./Chart";

/** One panel of a stack: its plot and the description of its series. */
export interface PngPanel {
  plot: uPlot;
  series: ChartSeries[];
}

// legend layout, CSS px
const PAD = 8;
const ROW = 18;
const SWATCH = 18;
const GAP = 4;
const SPACING = 14;

interface LegendItem {
  s: ChartSeries;
  x: number;
  row: number;
}

/** `<tag>_<suffix>.png`, with characters unsafe in file names replaced; `fallback` without a tag. */
export function pngName(tag: string | undefined, suffix: string, fallback: string): string {
  const safe = (tag ?? "").trim().replace(/[\\/:*?"<>|\s]+/g, "_");
  return safe ? `${safe}_${suffix}.png` : fallback;
}

function legendFont(): string {
  const size = cssVar("--fs-caption").replace(/^currentColor$/, "11px");
  const family = cssVar("--font-sans").replace(/^currentColor$/, "sans-serif");
  return `${size} ${family}`;
}

/** Place the entries of the visible series, wrapping at `width`. */
function layout(ctx: CanvasRenderingContext2D, panel: PngPanel, width: number): LegendItem[] {
  const items: LegendItem[] = [];
  let x = PAD;
  let row = 0;
  panel.series.forEach((s, i) => {
    if (panel.plot.series[i + 1]?.show === false) return; // [0] is x
    const w = SWATCH + GAP + ctx.measureText(s.label).width;
    if (x > PAD && x + w > width - PAD) {
      row += 1;
      x = PAD;
    }
    items.push({ s, x, row });
    x += w + SPACING;
  });
  return items;
}

function drawSwatch(ctx: CanvasRenderingContext2D, s: ChartSeries, x: number, y: number): void {
  const color = cssVar(s.token);
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = s.style === "line" ? 2 : 1.5;
  ctx.beginPath();
  if (s.style === "markers" || s.style === "hollow") {
    ctx.arc(x + SWATCH / 2, y, 3.5, 0, 2 * Math.PI);
    if (s.style === "markers") ctx.fill();
    else ctx.stroke();
    return;
  }
  ctx.setLineDash(s.style === "dashed" ? [6, 4] : s.style === "dashdot" ? [8, 3, 2, 3] : []);
  ctx.moveTo(x, y);
  ctx.lineTo(x + SWATCH, y);
  ctx.stroke();
  ctx.setLineDash([]);
}

/**
 * The panels stacked into one canvas on the `--surface` background, each followed by
 * a drawn legend of its visible series.  Null when there is nothing to draw on.
 */
export function composePng(panels: PngPanel[]): HTMLCanvasElement | null {
  const out = document.createElement("canvas");
  const ctx = out.getContext("2d");
  if (!ctx || panels.length === 0) return null;
  const font = legendFont();
  ctx.font = font;
  const parts = panels.map((panel) => {
    const source = panel.plot.ctx.canvas;
    const scale = source.width / panel.plot.width || 1; // device pixels per CSS px
    const items = layout(ctx, panel, source.width / scale);
    const rows = items.length ? items[items.length - 1]!.row + 1 : 0;
    return { source, scale, items, height: source.height + Math.ceil((rows * ROW + PAD) * scale) };
  });
  // resizing resets the context state: set sizes first, then styles
  out.width = Math.max(...parts.map((p) => p.source.width));
  out.height = parts.reduce((sum, p) => sum + p.height, 0);
  ctx.fillStyle = cssVar("--surface");
  ctx.fillRect(0, 0, out.width, out.height);
  let top = 0;
  for (const { source, scale, items, height } of parts) {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.drawImage(source, 0, top);
    ctx.setTransform(scale, 0, 0, scale, 0, top + source.height);
    ctx.font = font;
    ctx.textBaseline = "middle";
    for (const { s, x, row } of items) {
      const y = row * ROW + ROW / 2;
      drawSwatch(ctx, s, x, y);
      ctx.fillStyle = cssVar("--chart-ink");
      ctx.fillText(s.label, x + SWATCH + GAP, y);
    }
    top += height;
  }
  return out;
}

/** Compose the panels and download them; resolves to false when no image could be made. */
export function savePng(panels: PngPanel[], fileName: string): Promise<boolean> {
  const canvas = composePng(panels);
  if (!canvas) return Promise.resolve(false);
  return new Promise((resolve) => {
    canvas.toBlob((blob) => {
      if (blob) downloadBlob(blob, fileName);
      resolve(blob !== null);
    }, "image/png");
  });
}
