/* Range arithmetic of the chart zoom controls: pure numbers, no uPlot and no DOM. */

export interface Range {
  min: number;
  max: number;
}

/** Width factor of one "Zoom in" / "Zoom out" step. */
export const ZOOM_STEP = 1.5;
/** Narrowest view, as a fraction of the data range. */
export const MIN_FRACTION = 1 / 50;

const WHEEL_RATE = 0.003;
const WHEEL_MAX_PX = 100;
const LINE_PX = 16;
const PAGE_PX = 400;

/** First and last of the sorted x values; null without data. */
export function dataExtent(xs: ArrayLike<number> | undefined): Range | null {
  if (!xs || xs.length === 0) return null;
  return { min: xs[0]!, max: xs[xs.length - 1]! };
}

/**
 * `view` kept inside `full` and no narrower than the minimum width.  Data with no
 * width (a single x value) leaves the view as it is: uPlot pads that range itself.
 */
export function clampRange(view: Range, full: Range): Range {
  const span = full.max - full.min;
  if (!(span > 0)) return { ...view };
  const narrowest = span * MIN_FRACTION;
  const asked = view.max - view.min;
  if (
    asked >= narrowest * (1 - 1e-9) &&
    asked <= span &&
    view.min >= full.min &&
    view.max <= full.max
  ) {
    return { ...view };
  }
  const width = Math.max(asked, narrowest);
  if (width >= span) return { ...full };
  const min = (view.min + view.max) / 2 - width / 2;
  if (min <= full.min) return { min: full.min, max: full.min + width };
  if (min + width >= full.max) return { min: full.max - width, max: full.max };
  return { min, max: min + width };
}

/** Scale the width of `view` by `factor` (below 1 zooms in), keeping `anchor` in place. */
export function zoomRange(view: Range, factor: number, anchor: number, full: Range): Range {
  const span = full.max - full.min;
  const before = view.max - view.min;
  if (!(span > 0) || !(before > 0)) return { ...view };
  const width = Math.min(Math.max(before * factor, span * MIN_FRACTION), span);
  const ratio = Math.min(Math.max((anchor - view.min) / before, 0), 1);
  const at = view.min + ratio * before;
  const min = at - ratio * width;
  return clampRange({ min, max: min + width }, full);
}

/** Move `view` by `delta` (in x units), stopping at the ends of the data. */
export function panRange(view: Range, delta: number, full: Range): Range {
  return clampRange({ min: view.min + delta, max: view.max + delta }, full);
}

/** Zoom factor of one wheel event; `deltaMode` as in `WheelEvent` (pixels, lines, pages). */
export function wheelFactor(deltaY: number, deltaMode: number): number {
  const px = deltaY * (deltaMode === 1 ? LINE_PX : deltaMode === 2 ? PAGE_PX : 1);
  return Math.exp(Math.min(Math.max(px, -WHEEL_MAX_PX), WHEEL_MAX_PX) * WHEEL_RATE);
}
