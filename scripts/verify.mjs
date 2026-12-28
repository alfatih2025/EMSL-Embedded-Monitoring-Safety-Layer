import { chromium } from "playwright";

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
const consoleErrors = [];

page.on("console", (message) => {
  if (message.type() === "error") consoleErrors.push(message.text());
});
page.on("pageerror", (error) => consoleErrors.push(error.message));

await page.goto("http://127.0.0.1:4173/", { waitUntil: "networkidle" });
await page.screenshot({ path: "screenshots/overview-desktop.png", fullPage: true });

for (const route of ["memory", "processor", "diagnostics", "devices", "sessions", "settings", "overview"]) {
  await page.goto(`http://127.0.0.1:4173/#${route}`, { waitUntil: "networkidle" });
  await page.waitForTimeout(120);
  if (route === "devices") {
    await page.getByRole("button", { name: "stale" }).click();
    await page.getByText("Telemetry is stale").waitFor();
    await page.getByRole("button", { name: "disconnected" }).click();
    await page.getByText("Gateway disconnected").waitFor();
  }
  if (route === "sessions") {
    const download = page.waitForEvent("download");
    await page.getByRole("button", { name: "Export JSON" }).click();
    await download;
  }
  if (route === "settings") {
    await page.getByRole("button", { name: "Save preferences" }).click();
    await page.getByText("Preferences saved for this browser.").waitFor();
  }
}

const desktopOverflow = await page.evaluate(() =>
  document.documentElement.scrollWidth > document.documentElement.clientWidth
);

await page.setViewportSize({ width: 390, height: 844 });
await page.goto("http://127.0.0.1:4173/#overview", { waitUntil: "networkidle" });
await page.screenshot({ path: "screenshots/overview-mobile.png", fullPage: true });

const mobileOverflow = await page.evaluate(() =>
  document.documentElement.scrollWidth > document.documentElement.clientWidth
);

await browser.close();

if (consoleErrors.length) {
  throw new Error(`Console errors:\n${consoleErrors.join("\n")}`);
}
if (desktopOverflow || mobileOverflow) {
  throw new Error(`Horizontal overflow: desktop=${desktopOverflow}, mobile=${mobileOverflow}`);
}

console.log("PASS: overview, memory, processor, diagnostics, devices, sessions, settings");
console.log("PASS: stale and disconnected notices, export JSON, settings feedback");
console.log("PASS: no console errors and no horizontal overflow at 1440px or 390px");
