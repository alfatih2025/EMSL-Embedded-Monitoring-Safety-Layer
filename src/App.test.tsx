import { fireEvent, render, screen } from "@testing-library/react";
import "@testing-library/jest-dom/vitest";
import { describe, expect, it } from "vitest";
import App from "./App";

class ResizeObserverMock {
  observe() {}
  unobserve() {}
  disconnect() {}
}

globalThis.ResizeObserver = ResizeObserverMock as typeof ResizeObserver;

describe("EMSL dashboard", () => {
  it("keeps the simulated data label visible", () => {
    window.location.hash = "#overview";
    render(<App />);
    expect(screen.getByText("SIMULATED DATA")).toBeInTheDocument();
  });

  it("shows stale and disconnected connection states", () => {
    window.location.hash = "#devices";
    render(<App />);

    fireEvent.click(screen.getByRole("button", { name: "stale" }));
    expect(screen.getByText("Telemetry is stale")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "disconnected" }));
    expect(screen.getByText("Gateway disconnected")).toBeInTheDocument();
  });
});
