import { useEffect, useState } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

type Page = "overview" | "memory" | "processor" | "diagnostics" | "devices" | "sessions" | "settings";
type Connection = "connected" | "stale" | "disconnected";

const pages: { id: Page; label: string }[] = [
  { id: "overview", label: "Overview" },
  { id: "memory", label: "Memory" },
  { id: "processor", label: "Processor" },
  { id: "diagnostics", label: "Diagnostics" },
  { id: "devices", label: "Devices" },
  { id: "sessions", label: "Sessions" },
  { id: "settings", label: "Settings" },
];

const demoSeries = [
  { time: "09:20", heap: 118, sram: 58 },
  { time: "09:25", heap: 116, sram: 57 },
  { time: "09:30", heap: 114, sram: 57 },
  { time: "09:35", heap: 112, sram: 56 },
  { time: "09:40", heap: 113, sram: 56 },
  { time: "09:45", heap: 111, sram: 55 },
  { time: "09:50", heap: 109, sram: 55 },
];

function readPage(): Page {
  const hash = window.location.hash.slice(1) as Page;
  return pages.some((page) => page.id === hash) ? hash : "overview";
}

function App() {
  const [page, setPage] = useState<Page>(readPage);
  const [connection, setConnection] = useState<Connection>("connected");
  const [range, setRange] = useState("30 min");
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    const onHash = () => setPage(readPage());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  useEffect(() => {
    document.title = `${pages.find((item) => item.id === page)?.label} | EMSL`;
  }, [page]);

  return (
    <div className="app-shell">
      <aside className="side-rail" aria-label="Primary navigation">
        <a className="wordmark" href="#overview" aria-label="EMSL overview">
          <strong>emsl</strong>
          <span>field instruments</span>
        </a>

        <nav className="rail-nav">
          {pages.map((item) => (
            <a
              key={item.id}
              href={`#${item.id}`}
              className={page === item.id ? "rail-link is-active" : "rail-link"}
              aria-current={page === item.id ? "page" : undefined}
            >
              {item.label}
            </a>
          ))}
        </nav>

        <div className="rail-device">
          <span className={`status-mark status-mark--${connection}`} aria-hidden="true" />
          <div>
            <strong>ESP32 DevKit V1</strong>
            <small>{connection === "connected" ? "Telemetry current" : connection === "stale" ? "Telemetry stale" : "Disconnected"}</small>
          </div>
        </div>
      </aside>

      <main className="main-panel">
        <header className="topbar">
          <div>
            <span className="demo-badge">SIMULATED DATA</span>
            <span className="topbar-status">Demo fixture / local gateway</span>
          </div>
          <button className="session-button" type="button" onClick={() => setPage("sessions")}>
            Session 01
          </button>
        </header>

        {connection === "disconnected" && <StateNotice kind="disconnected" />}
        {connection === "stale" && <StateNotice kind="stale" />}

        {page === "overview" && (
          <Overview
            range={range}
            setRange={setRange}
            paused={paused}
            setPaused={setPaused}
            connection={connection}
          />
        )}
        {page === "memory" && <Memory />}
        {page === "processor" && <Processor />}
        {page === "diagnostics" && <Diagnostics />}
        {page === "devices" && <Devices connection={connection} setConnection={setConnection} />}
        {page === "sessions" && <Sessions />}
        {page === "settings" && <Settings />}
      </main>

      <nav className="mobile-nav" aria-label="Mobile navigation">
        {pages.slice(0, 5).map((item) => (
          <a
            key={item.id}
            href={`#${item.id}`}
            className={page === item.id ? "mobile-link is-active" : "mobile-link"}
            aria-current={page === item.id ? "page" : undefined}
          >
            {item.label}
          </a>
        ))}
      </nav>
    </div>
  );
}

function StateNotice({ kind }: { kind: "disconnected" | "stale" }) {
  return (
    <div className={`state-notice state-notice--${kind}`} role="status">
      <strong>{kind === "disconnected" ? "Gateway disconnected" : "Telemetry is stale"}</strong>
      <span>
        {kind === "disconnected"
          ? "Last received fixture values remain visible and are not live."
          : "No valid frame has arrived within the configured freshness window."}
      </span>
    </div>
  );
}

function PageHeading({ title, detail }: { title: string; detail: string }) {
  return (
    <div className="page-heading">
      <h1>{title}</h1>
      <p>{detail}</p>
    </div>
  );
}

function Overview({
  range,
  setRange,
  paused,
  setPaused,
  connection,
}: {
  range: string;
  setRange: (value: string) => void;
  paused: boolean;
  setPaused: (value: boolean) => void;
  connection: Connection;
}) {
  return (
    <div className="page overview-page">
      <PageHeading title="Device observatory" detail="ESP32 DevKit V1, USB serial, firmware 0.1.0" />

      <section className="overview-grid" aria-label="Device overview">
        <article className="device-record">
          <div className="record-heading">
            <div>
              <span className="meta-label">Selected device</span>
              <h2>Workshop board</h2>
            </div>
            <span className={`connection-label connection-label--${connection}`}>
              {connection === "connected" ? "Connected" : connection === "stale" ? "Stale" : "Disconnected"}
            </span>
          </div>
          <dl className="identity-grid">
            <div><dt>MCU</dt><dd>ESP32</dd></div>
            <div><dt>Transport</dt><dd>USB serial</dd></div>
            <div><dt>Firmware</dt><dd>0.1.0</dd></div>
            <div><dt>Last frame</dt><dd>09:50:12</dd></div>
          </dl>
        </article>

        <article className="memory-note">
          <span className="meta-label">Memory condition</span>
          <h2>Free heap is easing down.</h2>
          <p>The demo trend fell across the sample window. It is a pattern to investigate, not a confirmed leak.</p>
        </article>
      </section>

      <section className="timeline-section" aria-labelledby="timeline-title">
        <div className="section-head">
          <div>
            <h2 id="timeline-title">Resource timeline</h2>
            <p>Free heap and SRAM, KiB</p>
          </div>
          <div className="range-control" aria-label="Time range">
            {["10 min", "30 min", "2 hr"].map((item) => (
              <button
                type="button"
                key={item}
                className={range === item ? "range-button is-active" : "range-button"}
                aria-pressed={range === item}
                onClick={() => setRange(item)}
              >
                {item}
              </button>
            ))}
          </div>
        </div>

        <div className="chart-wrap">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={demoSeries} margin={{ top: 12, right: 8, bottom: 0, left: -12 }}>
              <CartesianGrid stroke="var(--color-grid)" strokeDasharray="2 4" vertical={false} />
              <XAxis dataKey="time" stroke="var(--color-muted)" tickLine={false} axisLine={false} />
              <YAxis stroke="var(--color-muted)" tickLine={false} axisLine={false} unit=" KiB" />
              <Tooltip
                cursor={{ stroke: "var(--color-muted)", strokeDasharray: "2 4" }}
                contentStyle={{
                  background: "var(--color-paper-2)",
                  border: "1px solid var(--color-rule)",
                  borderRadius: "6px",
                  color: "var(--color-ink)",
                  fontSize: "14px",
                }}
              />
              <ReferenceLine x="09:40" stroke="var(--color-clay)" strokeDasharray="4 4" />
              <Line type="monotone" dataKey="heap" name="Free heap" stroke="var(--color-forest)" strokeWidth={3} dot={{ r: 3 }} activeDot={{ r: 5 }} />
              <Line type="monotone" dataKey="sram" name="SRAM" stroke="var(--color-moss)" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <button
          type="button"
          className="pause-button"
          aria-pressed={paused}
          onClick={() => setPaused(!paused)}
        >
          {paused ? "Resume updates" : "Pause updates"}
        </button>
      </section>

      <section className="lower-grid" aria-label="Processor and field notes">
        <article className="processor-strip">
          <span className="meta-label">Processor</span>
          <dl>
            <div><dt>Clock</dt><dd>240 MHz</dd></div>
            <div><dt>Cores</dt><dd>2</dd></div>
            <div><dt>Utilization</dt><dd className="unsupported">Unsupported</dd></div>
            <div><dt>Uptime</dt><dd>2h 14m</dd></div>
          </dl>
        </article>

        <article className="field-notes">
          <span className="meta-label">Field notes</span>
          <h2>Measurement caveat</h2>
          <p>Free heap and SRAM are distinct measurements. CPU utilization is not exposed by this adapter.</p>
        </article>
      </section>

      <section className="event-log" aria-labelledby="event-title">
        <div className="section-head compact-head">
          <h2 id="event-title">Recent events</h2>
          <a href="#sessions">View session</a>
        </div>
        <ol>
          <li><time>09:50:12</time><span>Telemetry frame received</span><small>Sequence 042</small></li>
          <li><time>09:40:03</time><span>Device reset marker</span><small>Uptime reset</small></li>
          <li><time>09:38:44</time><span>Session connected</span><small>USB serial</small></li>
        </ol>
      </section>
    </div>
  );
}

function Memory() {
  const regions = [
    { name: "SRAM", kind: "Physical RAM", free: "58 KiB", total: "320 KiB", source: "Adapter" },
    { name: "Heap", kind: "Usable heap", free: "109 KiB", total: "180 KiB", source: "ESP32 API" },
    { name: "Largest block", kind: "Contiguous allocation", free: "36 KiB", total: "Not applicable", source: "ESP32 API" },
    { name: "Flash", kind: "Build capacity", free: "2.5 MiB", total: "4 MiB", source: "Build metadata" },
  ];

  return (
    <div className="page">
      <PageHeading title="Memory regions" detail="Each value keeps its source and measurement meaning." />
      <section className="memory-table" aria-label="Memory regions">
        <div className="table-head"><span>Region</span><span>Free</span><span>Capacity</span><span>Source</span></div>
        {regions.map((region) => (
          <div className="table-row" key={region.name}>
            <div><strong>{region.name}</strong><small>{region.kind}</small></div>
            <span className="num">{region.free}</span>
            <span className="num">{region.total}</span>
            <span>{region.source}</span>
          </div>
        ))}
      </section>
      <aside className="caveat-panel">
        <h2>Read these measurements separately</h2>
        <p>Physical SRAM, free heap, and largest contiguous block describe different conditions. Fragmentation is not shown because the adapter fixture does not provide sufficient allocator evidence.</p>
      </aside>
    </div>
  );
}

function Processor() {
  return (
    <div className="page">
      <PageHeading title="Processor" detail="Platform-supported runtime measurements only." />
      <section className="processor-layout">
        <article className="processor-main">
          <span className="meta-label">CPU clock</span>
          <strong className="large-readout">240 MHz</strong>
          <p>Configured clock frequency. This is not CPU utilization.</p>
        </article>
        <dl className="processor-facts">
          <div><dt>Core count</dt><dd>2</dd></div>
          <div><dt>Uptime</dt><dd>2h 14m</dd></div>
          <div><dt>Utilization</dt><dd>Unsupported</dd></div>
          <div><dt>Tasks</dt><dd>Not exposed</dd></div>
        </dl>
      </section>
      <aside className="caveat-panel">
        <h2>Utilization is not inferred</h2>
        <p>The adapter does not expose a defensible utilization measurement, so this value remains unsupported rather than being estimated from clock frequency.</p>
      </aside>
    </div>
  );
}

function Diagnostics() {
  return (
    <div className="page">
      <PageHeading title="Diagnostics" detail="Evidence-led observations from the active session." />
      <section className="finding">
        <div className="finding-status">Watch</div>
        <div>
          <h2>Possible leak pattern</h2>
          <p className="finding-summary">Free heap trends downward across the 30 minute demo window.</p>
          <dl className="finding-grid">
            <div><dt>Evidence</dt><dd>Free heap fell from 118 to 109 KiB in fixture samples.</dd></div>
            <div><dt>Confidence</dt><dd>Low</dd></div>
            <div><dt>Likely causes</dt><dd>Allocation growth or allocator fragmentation.</dd></div>
            <div><dt>Next investigation</dt><dd>Compare total heap, largest free block, and allocation events over a longer window.</dd></div>
          </dl>
        </div>
      </section>
      <aside className="caveat-panel">
        <h2>Why am I seeing this?</h2>
        <p>This watch finding uses a trend rule, not a leak proof. A trend can be influenced by normal allocation, sampling, and firmware state.</p>
      </aside>
    </div>
  );
}

function Devices({
  connection,
  setConnection,
}: {
  connection: Connection;
  setConnection: (value: Connection) => void;
}) {
  return (
    <div className="page">
      <PageHeading title="Devices" detail="One local device session is active." />
      <section className="device-list">
        <div className="device-row">
          <div>
            <strong>Workshop board</strong>
            <small>ESP32 DevKit V1 / USB serial</small>
          </div>
          <span className={`connection-label connection-label--${connection}`}>
            {connection === "connected" ? "Connected" : connection === "stale" ? "Stale" : "Disconnected"}
          </span>
          {connection === "disconnected" ? (
            <button type="button" className="btn btn-primary" onClick={() => setConnection("connected")}>Connect</button>
          ) : (
            <button type="button" className="btn" onClick={() => setConnection("disconnected")}>Disconnect</button>
          )}
        </div>
      </section>
      <div className="state-controls" aria-label="Demo connection state">
        <span>Preview connection state</span>
        {(["connected", "stale", "disconnected"] as Connection[]).map((state) => (
          <button
            type="button"
            key={state}
            className={connection === state ? "range-button is-active" : "range-button"}
            aria-pressed={connection === state}
            onClick={() => setConnection(state)}
          >
            {state}
          </button>
        ))}
      </div>
    </div>
  );
}

function Sessions() {
  const [exported, setExported] = useState(false);

  const exportSession = () => {
    const blob = new Blob([JSON.stringify({ session: "demo-01", source: "simulated fixture" }, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "emsl-session-01.json";
    anchor.click();
    URL.revokeObjectURL(url);
    setExported(true);
  };

  return (
    <div className="page">
      <PageHeading title="Sessions" detail="Local session history and export." />
      <section className="session-list">
        <div className="session-row">
          <div><strong>Session 01</strong><small>Today, 09:38</small></div>
          <span>Demo fixture</span>
          <button type="button" className="btn" onClick={exportSession}>Export JSON</button>
        </div>
      </section>
      <p className="export-feedback" role="status">{exported ? "Demo session export prepared." : ""}</p>
    </div>
  );
}

function Settings() {
  const [interval, setInterval] = useState("1 second");
  const [demo, setDemo] = useState(true);
  const [motion, setMotion] = useState("Reduced");
  const [saved, setSaved] = useState(false);

  return (
    <div className="page">
      <PageHeading title="Settings" detail="Sampling, display, and accessibility preferences." />
      <form className="settings-form" onSubmit={(event) => { event.preventDefault(); setSaved(true); }}>
        <label>
          <span>Display interval</span>
          <select value={interval} onChange={(event) => setInterval(event.target.value)}>
            <option>1 second</option>
            <option>5 seconds</option>
            <option>30 seconds</option>
          </select>
        </label>
        <label>
          <span>Motion preference</span>
          <select value={motion} onChange={(event) => setMotion(event.target.value)}>
            <option>Reduced</option>
            <option>System</option>
          </select>
        </label>
        <label className="check-label">
          <input type="checkbox" checked={demo} onChange={(event) => setDemo(event.target.checked)} />
          <span>Show persistent demo label</span>
        </label>
        <button type="submit" className="btn btn-primary">Save preferences</button>
      </form>
      <p className="form-feedback" role="status">
        {saved ? "Preferences saved for this browser." : "Preferences apply to this browser only."}
      </p>
    </div>
  );
}

export default App;
