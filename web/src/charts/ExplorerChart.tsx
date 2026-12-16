import { useId, useMemo } from "react";
import type { ExplorerView } from "../engine/types";
import ChartStack from "./ChartStack";
import { buildExplorerPanels } from "./explorerPanels";
import { pngName } from "./png";

/**
 * Stacked Q×H / Q×P / Q×η panels of the Performance Explorer: every model (fit and
 * spline), test set and corrected set, the Point overlays (diamonds), the rated flow
 * and the readout flow.  The panels share the cursor and the x range; the legend of
 * each panel toggles its series.
 */
export default function ExplorerChart({ view }: { view: ExplorerView }) {
  const sync = useId();
  const panels = useMemo(() => buildExplorerPanels(view), [view]);
  const labels = view.points.map((p) => p.label);
  // without a fitted model the tag is the one in the test set's "<tag> data" label
  const tag = view.models[0]?.pump_tag ?? view.testsets[0]?.label.replace(/ data$/, "");
  return (
    <ChartStack
      label="Explorer curves"
      panels={panels}
      syncKey={`explore${sync}`}
      fileName={pngName(tag, "performance_explorer", "performance_explorer.png")}
    >
      {labels.length > 0 && <p className="field-hint">◇ Points: {labels.join(", ")}</p>}
    </ChartStack>
  );
}
