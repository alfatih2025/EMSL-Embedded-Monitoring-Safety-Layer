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
    expect(screen.getByText("Data simulasi")).toBeInTheDocument();
  });

  it("shows stale and disconnected connection states", () => {
    window.location.hash = "#devices";
    render(<App />);

    fireEvent.click(screen.getByRole("button", { name: "Data terlambat" }));
    expect(screen.getByText("Data perangkat terlambat")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Terputus" }));
    expect(screen.getByText("Gateway terputus")).toBeInTheDocument();
  });

  it("persists dashboard settings", () => {
    window.location.hash = "#settings";
    localStorage.clear();
    render(<App />);
    fireEvent.change(screen.getByLabelText("Interval pembaruan"), { target: { value: "5 detik" } });
    fireEvent.change(screen.getByLabelText("Gerakan antarmuka"), { target: { value: "Ikuti sistem" } });
    fireEvent.click(screen.getByRole("button", { name: "Simpan pengaturan" }));
    expect(screen.getByText("Pengaturan tersimpan di browser ini.")).toBeInTheDocument();
    expect(JSON.parse(localStorage.getItem("emsl.dashboard.settings") || "{}")).toEqual({
      interval: "5 detik",
      motion: "Ikuti sistem",
    });
    expect(document.documentElement).toHaveAttribute("data-motion", "system");
  });

  it("changes chart range and pauses live fixture updates", () => {
    window.location.hash = "#overview";
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "10 menit" }));
    expect(screen.getByRole("button", { name: "10 menit" })).toHaveAttribute("aria-pressed", "true");
    fireEvent.click(screen.getByRole("button", { name: "Jeda pembaruan" }));
    expect(screen.getByRole("button", { name: "Lanjutkan pembaruan" })).toBeInTheDocument();
  });

  it("keeps every page reachable from the compact navigation", () => {
    window.location.hash = "#overview";
    const { container } = render(<App />);
    const moreMenu = container.querySelector<HTMLDetailsElement>(".mobile-more");
    expect(moreMenu).not.toBeNull();
    moreMenu!.open = true;
    const settingsLink = moreMenu!.querySelector<HTMLAnchorElement>('a[href="#settings"]');
    expect(settingsLink).not.toBeNull();
    expect(settingsLink).toHaveAttribute("href", "#settings");
    fireEvent.click(settingsLink!);
    expect(moreMenu!.open).toBe(false);
  });
});
