import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "./App";

vi.mock("./engine/spawn", () => ({
  spawnEngine: () => ({
    ready: Promise.resolve(),
    catalog: async () => [],
    examples: async () => [],
    dispose: () => {},
  }),
}));

afterEach(cleanup);

describe("App top bar", () => {
  it("links to the documentation in a new tab", async () => {
    render(<App />);
    const link = await screen.findByRole("link", { name: "Docs" });
    expect(link.getAttribute("href")).toBe("https://eu-cristofer.github.io/CentrifugalPump/");
    expect(link.getAttribute("target")).toBe("_blank");
    expect(link.getAttribute("rel")).toContain("noopener");
  });
});
