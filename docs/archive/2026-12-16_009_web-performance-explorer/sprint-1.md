# Sprint 1 — Resizable side panel

## Goal
Make the web's right side panel (`FormPanel`) resizable by dragging its left edge or with the keyboard, and remember the width in the browser. On screens up to 899 px the panel stays full screen, as today.

## Files
- `web/src/forms/FormPanel.tsx`: the handle element and the width state.
- `web/src/forms/forms.css`:
  - `.form-panel { width: var(--form-panel-width, 420px) }`;
  - handle styles: `col-resize` cursor, a highlight on hover and focus, tokens only;
  - the handle hidden in the `@media (max-width: 899px)` rule.
- `web/src/ui/panelWidth.ts` (new): `loadPanelWidth()`, `savePanelWidth(px)`, `clampPanelWidth(px, viewport)`, `DEFAULT_PANEL_WIDTH = 420`.
- Tests: `web/src/ui/panelWidth.test.ts` (new), `web/src/forms/FormPanel.test.tsx`.

## Behaviour
- **Handle:** on the panel's left edge, with `role="separator"`, `aria-orientation="vertical"`, `aria-label="Resize panel"`, `aria-valuemin`, `aria-valuemax`, `aria-valuenow` and `tabIndex=0`.
- **Drag:** pointer events with `setPointerCapture`. The width is the panel's right edge minus the pointer x.
- **Keyboard:**
  - ArrowLeft widens and ArrowRight narrows, by 16 px (Shift: 64 px);
  - Home goes to the minimum and End to the maximum;
  - Enter resets to 420. A double-click also resets.
- **Limits:** the minimum is 320 px. The maximum is the smaller of 60 % of `window.innerWidth` and 960 px. The width is re-clamped on the window `resize` event.
- **Applying the width:** set it as the CSS variable `--form-panel-width` in the panel's inline style, never as `style.width`. That way the narrow-screen rule's `width: auto` keeps winning.
- **Saving:** save at the end of a drag and after a key change, in `localStorage` key `pumpflow.ui.panelWidth`.
  - Follow the `globalThis.localStorage?` + try/catch pattern of `web/src/decimal.ts`.
  - A missing, damaged or out-of-range value falls back to 420 or is clamped.
- **Charts:** they need no change; `charts/Chart.tsx` already resizes with its ResizeObserver (`MIN_WIDTH = 200`).

## Reuse
- `web/src/decimal.ts`: the `localStorage` access pattern.
- `web/src/test-setup.ts`: it already stubs `ResizeObserver` and `matchMedia`.
- The existing `FormPanel.test.tsx` setup (`forms/fakeEngine.ts`).

## Tests
- `panelWidth.test.ts`: clamping (below the minimum, above 60 %, above 960); load with a missing, damaged or out-of-range value; the save/load round trip.
- `FormPanel.test.tsx`:
  - the separator role and its aria values;
  - ArrowLeft changes the variable and saves; Shift steps 64; Enter resets to 420;
  - a pointer drag (pointerdown/move/up via fireEvent) changes the width and saves;
  - the saved width is applied on mount.

## Acceptance
- `npm --prefix web run check` (tokens, tsc, eslint, vitest).
- `npm --prefix web run build`.
- Leak scan of the edited paths; `git diff --check`.

## Definition of done
Dragging or using the keyboard resizes the panel, and the width survives a reload. The narrow-screen layout is unchanged. Nothing in the project document changes. All web checks pass.

## Assumes
- `FormPanel.tsx` renders `<aside className="form-panel">` inside the flex `.workspace` (`App.css`).
- `forms.css` sets `width: 420px` and has the 899 px media rule.
