import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import "@testing-library/jest-dom/vitest";
import { afterEach, describe, expect, it } from "vitest";
import App from "./App";

class ResizeObserverMock {
  observe() {}
  unobserve() {}
  disconnect() {}
}

globalThis.ResizeObserver = ResizeObserverMock as typeof ResizeObserver;

afterEach(() => cleanup());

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

  it("persists dashboard settings", () => {
    window.location.hash = "#settings";
    localStorage.clear();
    render(<App />);
    fireEvent.change(screen.getByLabelText("Display interval"), { target: { value: "5 seconds" } });
    fireEvent.change(screen.getByLabelText("Motion preference"), { target: { value: "System" } });
    fireEvent.click(screen.getByRole("button", { name: "Save preferences" }));
    expect(screen.getByText("Preferences saved for this browser.")).toBeInTheDocument();
    expect(JSON.parse(localStorage.getItem("emsl.dashboard.settings") || "{}")).toEqual({
      interval: "5 seconds",
      motion: "System",
    });
    expect(document.documentElement).toHaveAttribute("data-motion", "system");
  });

  it("changes chart range and pauses live fixture updates", () => {
    window.location.hash = "#overview";
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "10 min" }));
    expect(screen.getByRole("button", { name: "10 min" })).toHaveAttribute("aria-pressed", "true");
    fireEvent.click(screen.getByRole("button", { name: "Pause updates" }));
    expect(screen.getByRole("button", { name: "Resume updates" })).toBeInTheDocument();
  });
});
