import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { BundledExample } from "./engine/types";
import Welcome, { type WelcomeProps } from "./Welcome";

afterEach(cleanup);

const EXAMPLE: BundledExample = {
  title: "Curve & Report — Clean water",
  description: "Water · SG 1.0 · 400 m³/h · 100 m",
  file: "water_pump_curve_report.pumpflow",
  doc: { nodes: [], edges: [] },
};

function props(over: Partial<WelcomeProps> = {}): WelcomeProps {
  return {
    examples: [EXAMPLE],
    recent: [],
    remember: true,
    onRemember: vi.fn(),
    onNew: vi.fn(),
    onOpenFile: vi.fn(),
    onOpenRecent: vi.fn(),
    onOpenExample: vi.fn(),
    onDemo: vi.fn(),
    onForget: vi.fn(),
    onClearRecent: vi.fn(),
    ...over,
  };
}

describe("Welcome", () => {
  it("offers the desktop's choices: new, open, demo and the examples", () => {
    const p = props();
    render(<Welcome {...p} />);
    fireEvent.click(screen.getByText("New empty canvas"));
    fireEvent.click(screen.getByText("Demo pipeline"));
    fireEvent.click(screen.getByText(EXAMPLE.title));
    expect(p.onNew).toHaveBeenCalledOnce();
    expect(p.onDemo).toHaveBeenCalledOnce();
    expect(p.onOpenExample).toHaveBeenCalledWith(EXAMPLE);
    expect(screen.getByText(EXAMPLE.description)).toBeTruthy();
    expect(screen.getByText("No recent projects")).toBeTruthy();
    expect(screen.queryByText("Clear")).toBeNull();
  });

  it("remembers nothing unless the viewer opts in", () => {
    const p = props({ remember: false });
    render(<Welcome {...p} />);
    expect(screen.getByText("Not remembered in this browser")).toBeTruthy();
    fireEvent.click(screen.getByRole("checkbox"));
    expect(p.onRemember).toHaveBeenCalledWith(true);
  });

  it("shows a loading line until the engine lists the examples", () => {
    render(<Welcome {...props({ examples: null })} />);
    expect(screen.getByText("Loading examples…")).toBeTruthy();
  });

  it("opens, forgets and clears recent projects", () => {
    const entry = { name: "P-9001A.pumpflow", opened: "2026-12-15T14:05:00Z", text: "{}" };
    const p = props({ recent: [entry] });
    render(<Welcome {...p} />);
    fireEvent.click(screen.getByText("P-9001A.pumpflow"));
    expect(p.onOpenRecent).toHaveBeenCalledWith(entry);
    fireEvent.click(screen.getByLabelText("Forget P-9001A.pumpflow"));
    expect(p.onForget).toHaveBeenCalledWith("P-9001A.pumpflow");
    fireEvent.click(screen.getByText("Clear"));
    expect(p.onClearRecent).toHaveBeenCalledOnce();
  });

  it("passes a chosen file on", () => {
    const p = props();
    const { container } = render(<Welcome {...p} />);
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;
    const file = new File(["{}"], "a.pumpflow");
    fireEvent.change(input, { target: { files: [file] } });
    expect(p.onOpenFile).toHaveBeenCalledWith(file);
  });
});
