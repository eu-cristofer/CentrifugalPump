import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { PumpTypeCatalog } from "../engine/pumpTypes";
import PumpTypeGuide, { pumpTypeDocumentationUrl, type PumpTypeGuideProps } from "./PumpTypeGuide";
import { EngineContext } from "./engineContext";
import { fakeEngine } from "./fakeEngine";

afterEach(cleanup);

function catalog(language: "en" | "pt" = "en"): PumpTypeCatalog {
  const labels = {
    title: language === "en" ? "Pump-type visual guide" : "Guia visual",
    compare: language === "en" ? "Compare pump types" : "Comparar tipos",
    construction: "Construction", measurements: "Measurement locations", language: "Guide language",
    confirm: language === "en" ? "Confirm" : "Confirmar", cancel: "Cancel", close: "Close",
    none: "No pump type selected", unknown: "Unknown pump type", unavailable: "Illustration unavailable",
    generic: "General configuration; not an exact cutaway", readonly: "Read-only: supplied by Rated Point",
    documentation: "Open documentation", documentation_offline: "External documentation may be unavailable offline.",
    family_all: "All construction families", select: "Select pump type", origin: "Value origin",
    check_datasheet: "Check datasheet", location_note: "Existing mapping, not sensor coordinates",
  };
  return { language, labels, entries: ["OH1", "OH3", "BB1", "VS1"].map((code) => ({
    code, family: code.slice(0, 2), family_label: code.slice(0, 2),
    description: `${code} ${language} description`, distinctions: ["Construction distinction"], generic: true,
    generic_note: labels.generic, alt: `${code} generic configuration`,
    locations: [{ key: "de", label: "Drive-end housing" }],
    construction_svg: `<svg xmlns="${"http:" + "//www.w3.org/2000/svg"}"><title>${code} ${language} construction</title></svg>`,
    measurement_svg: `<svg xmlns="${"http:" + "//www.w3.org/2000/svg"}"><title>${code} ${language} measurements</title></svg>`,
  })) };
}

function show(props: PumpTypeGuideProps = { value: "OH1" }) {
  const engine = fakeEngine();
  engine.pumpTypeCatalog.mockImplementation(async (lang: string) => catalog(lang === "pt" ? "pt" : "en"));
  const onConfirm = vi.fn();
  const draw = (p: PumpTypeGuideProps) => <EngineContext.Provider value={engine}><PumpTypeGuide {...p} onConfirm={onConfirm} /></EngineContext.Provider>;
  const out = render(draw(props));
  return { ...out, engine, onConfirm, redraw: (p: PumpTypeGuideProps) => out.rerender(draw(p)) };
}

async function open() {
  const trigger = await screen.findByRole("button", { name: "Compare pump types" });
  trigger.focus(); fireEvent.click(trigger);
  const dialog = screen.getByRole("dialog");
  return { trigger, dialog, modal: within(dialog) };
}

describe("PumpTypeGuide", () => {
  it("updates previews without writing and uses data images only", async () => {
    const { container, redraw, onConfirm } = show();
    await screen.findByRole("button", { name: "Compare pump types" });
    expect(within(container).getByRole("heading", { name: "OH1" })).toBeTruthy();
    expect(within(container).getByRole("img").getAttribute("src")).toMatch(/^data:image\/svg\+xml/);
    redraw({ value: "VS1" });
    expect(within(container).getByRole("heading", { name: "VS1" })).toBeTruthy();
    expect(container.querySelector("svg")).toBeNull(); expect(onConfirm).not.toHaveBeenCalled();
  });

  it.each(["", "<script>unknown</script>"])("does not guess %j or implicitly confirm", async (value) => {
    const { container, onConfirm } = show({ value });
    const { modal } = await open();
    expect(within(container).queryByRole("img")).toBeNull();
    expect((modal.getByRole("button", { name: "Confirm" }) as HTMLButtonElement).disabled).toBe(true);
    fireEvent.click(modal.getByRole("button", { name: "Cancel" }));
    expect(container.querySelector("script")).toBeNull(); expect(onConfirm).not.toHaveBeenCalled();
  });

  it("isolates draft, cancels, and resets on reopening", async () => {
    const { onConfirm } = show();
    let { modal } = await open();
    fireEvent.click(modal.getByRole("button", { name: /^Select pump type BB1/ }));
    expect(modal.getByRole("heading", { name: "BB1" })).toBeTruthy();
    expect(onConfirm).not.toHaveBeenCalled(); fireEvent.click(modal.getByRole("button", { name: "Cancel" }));
    ({ modal } = await open());
    expect(modal.getByRole("heading", { name: "OH1" })).toBeTruthy();
  });

  it("confirms once and restores focus", async () => {
    const { onConfirm } = show(); const { trigger, modal } = await open();
    fireEvent.click(modal.getByRole("button", { name: /^Select pump type OH3/ }));
    fireEvent.click(modal.getByRole("button", { name: "Confirm" }));
    expect(onConfirm).toHaveBeenCalledExactlyOnceWith("OH3");
    expect(screen.queryByRole("dialog")).toBeNull(); expect(document.activeElement).toBe(trigger);
  });

  it("traps focus and Escape cancels", async () => {
    const { onConfirm } = show(); const { trigger, modal, dialog } = await open();
    expect(dialog.getAttribute("aria-modal")).toBe("true");
    const first = modal.getByLabelText("Guide language"), last = modal.getByRole("button", { name: "Cancel" });
    first.focus(); fireEvent.keyDown(first, { key: "Tab", shiftKey: true }); expect(document.activeElement).toBe(last);
    fireEvent.keyDown(last, { key: "Tab" }); expect(document.activeElement).toBe(first);
    fireEvent.keyDown(dialog, { key: "Escape" });
    expect(document.activeElement).toBe(trigger); expect(onConfirm).not.toHaveBeenCalled();
  });

  it.each(["OH1", "", "UNKNOWN"])("supports inherited read-only browsing for %j", async (value) => {
    const { onConfirm } = show({ value, readonly: true, origin: "Rated Point" });
    const { modal } = await open(); fireEvent.click(modal.getByRole("button", { name: /^Select pump type BB1/ }));
    expect(modal.queryByRole("button", { name: "Confirm" })).toBeNull();
    expect(modal.getByText(/Value origin: Rated Point/)).toBeTruthy();
    fireEvent.click(modal.getByRole("button", { name: "Close" })); expect(onConfirm).not.toHaveBeenCalled();
  });

  it("filters construction families and shows measurement legends", async () => {
    show(); const { modal } = await open();
    fireEvent.change(modal.getByLabelText("All construction families"), { target: { value: "OH" } });
    expect(modal.getAllByRole("button", { name: /^Select pump type / })).toHaveLength(2);
    fireEvent.click(modal.getByRole("button", { name: "Measurement locations" }));
    expect(modal.getByText("Drive-end housing")).toBeTruthy();
    expect(modal.getByText("Existing mapping, not sensor coordinates")).toBeTruthy();
  });

  it("preserves draft and layer when language changes", async () => {
    const { onConfirm } = show(); const { modal } = await open();
    fireEvent.click(modal.getByRole("button", { name: /^Select pump type VS1/ }));
    fireEvent.click(modal.getByRole("button", { name: "Measurement locations" }));
    await act(async () => { fireEvent.change(modal.getByLabelText("Guide language"), { target: { value: "pt" } }); });
    expect(modal.getByRole("heading", { name: "VS1" })).toBeTruthy();
    expect(modal.getByRole("button", { name: "Measurement locations" }).getAttribute("aria-pressed")).toBe("true");
    fireEvent.click(modal.getByRole("button", { name: "Confirmar" })); expect(onConfirm).toHaveBeenCalledExactlyOnceWith("VS1");
  });

  it("blocks a stale draft after an external effective-value change", async () => {
    const { redraw, onConfirm } = show(); const { modal } = await open();
    fireEvent.click(modal.getByRole("button", { name: /^Select pump type BB1/ })); redraw({ value: "VS1" });
    expect((modal.getByRole("button", { name: "Confirm" }) as HTMLButtonElement).disabled).toBe(true);
    expect(onConfirm).not.toHaveBeenCalled();
  });

  it("retains text and locations on image error", async () => {
    const { container } = show(); await screen.findByRole("button", { name: "Compare pump types" });
    fireEvent.click(within(container).getByRole("button", { name: "Measurement locations" }));
    fireEvent.error(within(container).getByRole("img"));
    expect(within(container).getByText("Illustration unavailable")).toBeTruthy();
    expect(within(container).getByText("Drive-end housing")).toBeTruthy();
  });

  it("resolves documentation beside app under deployment prefixes", () => {
    const origin = "https:" + "//example.test";
    expect(pumpTypeDocumentationUrl("/app/", origin)).toBe(origin + "/concepts/pump-types.html");
    expect(pumpTypeDocumentationUrl("/CentrifugalPump/app/", origin)).toBe(origin + "/CentrifugalPump/concepts/pump-types.html");
  });
});
