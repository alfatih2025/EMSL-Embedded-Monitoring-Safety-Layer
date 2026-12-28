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
  { id: "overview", label: "Ringkasan" },
  { id: "memory", label: "Memori" },
  { id: "processor", label: "Prosesor" },
  { id: "diagnostics", label: "Diagnostik" },
  { id: "devices", label: "Perangkat" },
  { id: "sessions", label: "Sesi" },
  { id: "settings", label: "Pengaturan" },
];

const mobilePrimaryPages: Page[] = ["overview", "memory", "processor", "devices"];

const timeRanges = [
  { label: "10 menit", value: "10 min" },
  { label: "30 menit", value: "30 min" },
  { label: "2 jam", value: "2 hr" },
];

const connectionLabels: Record<Connection, string> = {
  connected: "Terhubung",
  stale: "Data terlambat",
  disconnected: "Terputus",
};

const demoSeries = [
  { time: "09:20", heap: 118, sram: 58 },
  { time: "09:25", heap: 116, sram: 57 },
  { time: "09:30", heap: 114, sram: 57 },
  { time: "09:35", heap: 112, sram: 56 },
  { time: "09:40", heap: 113, sram: 56 },
  { time: "09:45", heap: 111, sram: 55 },
  { time: "09:50", heap: 109, sram: 55 },
];

type DashboardSettings = {
  interval: "1 detik" | "5 detik" | "30 detik";
  motion: "Dikurangi" | "Ikuti sistem";
};

const defaultSettings: DashboardSettings = {
  interval: "1 detik",
  motion: "Dikurangi",
};

function loadSettings(): DashboardSettings {
  try {
    const saved = localStorage.getItem("emsl.dashboard.settings");
    if (!saved) return defaultSettings;
    const parsed: unknown = JSON.parse(saved);
    if (!parsed || typeof parsed !== "object") return defaultSettings;
    const candidate = parsed as Record<string, unknown>;
    return {
      interval: candidate.interval === "5 detik" || candidate.interval === "5 seconds"
        ? "5 detik"
        : candidate.interval === "30 detik" || candidate.interval === "30 seconds"
          ? "30 detik"
          : defaultSettings.interval,
      motion: candidate.motion === "Ikuti sistem" || candidate.motion === "System"
        ? "Ikuti sistem"
        : defaultSettings.motion,
    };
  } catch {
    return defaultSettings;
  }
}

function readPage(): Page {
  const hash = window.location.hash.slice(1) as Page;
  return pages.some((page) => page.id === hash) ? hash : "overview";
}

function App() {
  const [page, setPage] = useState<Page>(readPage);
  const [connection, setConnection] = useState<Connection>("connected");
  const [range, setRange] = useState("30 min");
  const [paused, setPaused] = useState(false);
  const [settings, setSettings] = useState<DashboardSettings>(loadSettings);

  useEffect(() => {
    const onHash = () => setPage(readPage());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  useEffect(() => {
    document.title = `${pages.find((item) => item.id === page)?.label} | EMSL`;
  }, [page]);

  useEffect(() => {
    document.documentElement.dataset.motion = settings.motion === "Dikurangi" ? "reduced" : "system";
  }, [settings.motion]);

  const saveSettings = (next: DashboardSettings) => {
    setSettings(next);
    localStorage.setItem("emsl.dashboard.settings", JSON.stringify(next));
  };

  return (
    <div className="app-shell">
      <a className="skip-link" href="#main-content">Lewati ke konten</a>
      <aside className="side-rail" aria-label="Navigasi utama">
        <a className="wordmark" href="#overview" aria-label="EMSL, buka ringkasan">
          <strong>emsl</strong>
          <span>pemantauan perangkat</span>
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
            <small>{connectionLabels[connection]}</small>
          </div>
        </div>
      </aside>

      <main className="main-panel" id="main-content">
        <header className="topbar">
          <div className="topbar-brand">
            <a className="mobile-wordmark" href="#overview" aria-label="EMSL, buka ringkasan">
              <strong>emsl</strong>
              <span>pemantauan perangkat</span>
            </a>
            <div className="topbar-copy">
              <span className="demo-badge">Data simulasi</span>
              <span className="topbar-status">Pratinjau lokal</span>
            </div>
          </div>
          <a className="session-button" href="#sessions">Buka sesi</a>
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
            updateIntervalMs={settings.interval === "1 detik" ? 1000 : settings.interval === "5 detik" ? 5000 : 30000}
          />
        )}
        {page === "memory" && <Memory />}
        {page === "processor" && <Processor />}
        {page === "diagnostics" && <Diagnostics />}
        {page === "devices" && <Devices connection={connection} setConnection={setConnection} />}
        {page === "sessions" && <Sessions />}
        {page === "settings" && <Settings settings={settings} onSave={saveSettings} />}
      </main>

      <nav className="mobile-nav" aria-label="Navigasi seluler">
        {pages.filter((item) => mobilePrimaryPages.includes(item.id)).map((item) => (
          <a
            key={item.id}
            href={`#${item.id}`}
            className={page === item.id ? "mobile-link is-active" : "mobile-link"}
            aria-current={page === item.id ? "page" : undefined}
          >
            {item.id === "overview" ? "Pantau" : item.label}
          </a>
        ))}
        <details
          className={pages.some((item) => item.id === page && !mobilePrimaryPages.includes(item.id)) ? "mobile-more is-active" : "mobile-more"}
        >
          <summary>Lainnya</summary>
          <div className="mobile-more-menu">
            {pages.filter((item) => !mobilePrimaryPages.includes(item.id)).map((item) => (
              <a
                key={item.id}
                href={`#${item.id}`}
                aria-current={page === item.id ? "page" : undefined}
                onClick={(event) => event.currentTarget.closest("details")?.removeAttribute("open")}
              >
                {item.label}
              </a>
            ))}
          </div>
        </details>
      </nav>
    </div>
  );
}

function StateNotice({ kind }: { kind: "disconnected" | "stale" }) {
  return (
    <div className={`state-notice state-notice--${kind}`} role="status">
      <strong>{kind === "disconnected" ? "Gateway terputus" : "Data perangkat terlambat"}</strong>
      <span>
        {kind === "disconnected"
          ? "Nilai terakhir masih terlihat dan tidak diperbarui."
          : "Belum ada data baru dalam batas waktu pemantauan."}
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
  updateIntervalMs,
}: {
  range: string;
  setRange: (value: string) => void;
  paused: boolean;
  setPaused: (value: boolean) => void;
  connection: Connection;
  updateIntervalMs: number;
}) {
  const [series, setSeries] = useState(demoSeries);

  useEffect(() => {
    if (paused) return;
    const timer = window.setInterval(() => {
      setSeries((current) => {
        const last = current[current.length - 1];
        const [hour, minute] = last.time.split(":").map(Number);
        const total = hour * 60 + minute + 5;
        const nextTime = `${String(Math.floor(total / 60) % 24).padStart(2, "0")}:${String(total % 60).padStart(2, "0")}`;
        const nextHeap = Math.max(96, Math.min(118, last.heap - (current.length % 3 === 0 ? -1 : 1)));
        const nextSram = Math.max(52, Math.min(58, last.sram - (current.length % 4 === 0 ? -1 : 0)));
        return [...current, { time: nextTime, heap: nextHeap, sram: nextSram }].slice(-18);
      });
    }, updateIntervalMs);
    return () => window.clearInterval(timer);
  }, [paused, updateIntervalMs]);

  const visibleSeries = range === "10 min" ? series.slice(-3) : range === "30 min" ? series.slice(-6) : series.slice(-12);

  return (
    <div className="page overview-page">
      <PageHeading title="Pemantauan perangkat" detail="ESP32 DevKit V1, USB serial, firmware 0.1.0" />

      <section className="overview-grid" aria-label="Ringkasan perangkat">
        <article className="device-record">
          <div className="record-heading">
            <div>
              <span className="meta-label">Perangkat aktif</span>
              <h2>Papan bengkel</h2>
            </div>
            <span className={`connection-label connection-label--${connection}`}>
              {connectionLabels[connection]}
            </span>
          </div>
          <dl className="identity-grid">
            <div><dt>MCU</dt><dd>ESP32</dd></div>
            <div><dt>Antarmuka</dt><dd>USB serial</dd></div>
            <div><dt>Firmware</dt><dd>0.1.0</dd></div>
            <div><dt>Data terakhir</dt><dd>09.50.12</dd></div>
          </dl>
        </article>

        <article className="memory-note">
          <span className="meta-label">Kondisi memori</span>
          <h2>Heap bebas menurun.</h2>
          <p>Tren pada data simulasi turun. Periksa lebih lanjut sebelum menyimpulkan ada kebocoran.</p>
        </article>
      </section>

      <section className="timeline-section" aria-labelledby="timeline-title">
        <div className="section-head">
          <div>
            <h2 id="timeline-title">Riwayat sumber daya</h2>
            <p>Heap bebas dan SRAM, KiB</p>
          </div>
          <div className="range-control" aria-label="Rentang waktu">
            {timeRanges.map(({ label, value }) => (
              <button
                type="button"
                key={value}
                className={range === value ? "range-button is-active" : "range-button"}
                aria-pressed={range === value}
                onClick={() => setRange(value)}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        <div className="chart-wrap">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={visibleSeries} margin={{ top: 12, right: 8, bottom: 0, left: 0 }}>
              <CartesianGrid stroke="var(--color-grid)" strokeDasharray="2 4" vertical={false} />
              <XAxis dataKey="time" stroke="var(--color-muted)" tickLine={false} axisLine={false} />
              <YAxis width={36} stroke="var(--color-muted)" tickLine={false} axisLine={false} />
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
              <Line type="monotone" dataKey="heap" name="Heap bebas" stroke="var(--color-forest)" strokeWidth={3} dot={{ r: 3 }} activeDot={{ r: 5 }} />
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
          {paused ? "Lanjutkan pembaruan" : "Jeda pembaruan"}
        </button>
      </section>

      <section className="lower-grid" aria-label="Prosesor dan catatan">
        <article className="processor-strip">
          <span className="meta-label">Prosesor</span>
          <dl>
            <div><dt>Frekuensi clock</dt><dd>240 MHz</dd></div>
            <div><dt>Jumlah inti</dt><dd>2</dd></div>
            <div><dt>Penggunaan</dt><dd className="unsupported">Tidak tersedia</dd></div>
            <div><dt>Waktu aktif</dt><dd>2j 14m</dd></div>
          </dl>
        </article>

        <article className="field-notes">
          <span className="meta-label">Catatan teknis</span>
          <h2>Perbedaan pengukuran</h2>
          <p>Heap bebas dan SRAM adalah ukuran berbeda. Adaptor ini tidak menyediakan penggunaan CPU.</p>
        </article>
      </section>

      <section className="event-log" aria-labelledby="event-title">
        <div className="section-head compact-head">
          <h2 id="event-title">Aktivitas terbaru</h2>
          <a href="#sessions">Lihat sesi</a>
        </div>
        <ol>
          <li><time>09.50.12</time><span>Data perangkat diterima</span><small>Urutan 042</small></li>
          <li><time>09.40.03</time><span>Perangkat dimulai ulang</span><small>Waktu aktif diatur ulang</small></li>
          <li><time>09.38.44</time><span>Sesi dimulai</span><small>USB serial</small></li>
        </ol>
      </section>
    </div>
  );
}

function Memory() {
  const regions = [
    { name: "SRAM", kind: "Memori fisik", free: "58 KiB", total: "320 KiB", source: "Adaptor" },
    { name: "Heap", kind: "Heap tersedia", free: "109 KiB", total: "180 KiB", source: "API ESP32" },
    { name: "Blok terbesar", kind: "Alokasi berurutan", free: "36 KiB", total: "Tidak berlaku", source: "API ESP32" },
    { name: "Flash", kind: "Kapasitas build", free: "2,5 MiB", total: "4 MiB", source: "Metadata build" },
  ];

  return (
    <div className="page">
      <PageHeading title="Kapasitas memori" detail="Data simulasi dan sumber tiap pengukuran." />
      <div className="memory-table-wrap">
        <table className="memory-table">
          <caption className="visually-hidden">Ringkasan wilayah memori</caption>
          <thead>
            <tr><th scope="col">Wilayah</th><th scope="col">Tersedia</th><th scope="col">Kapasitas</th><th scope="col">Sumber</th></tr>
          </thead>
          <tbody>
            {regions.map((region) => (
              <tr key={region.name}>
                <th scope="row"><strong>{region.name}</strong><small>{region.kind}</small></th>
                <td data-label="Tersedia" className="num">{region.free}</td>
                <td data-label="Kapasitas" className="num">{region.total}</td>
                <td data-label="Sumber">{region.source}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <aside className="caveat-panel">
        <h2>Bandingkan dengan cermat</h2>
        <p>SRAM, heap bebas, dan blok memori terbesar mengukur hal berbeda. Data simulasi ini tidak cukup untuk menyimpulkan adanya fragmentasi.</p>
      </aside>
    </div>
  );
}

function Processor() {
  return (
    <div className="page">
      <PageHeading title="Prosesor" detail="Data yang tersedia dari platform." />
      <section className="processor-layout">
        <article className="processor-main">
          <span className="meta-label">Frekuensi CPU</span>
          <strong className="large-readout">240 MHz</strong>
          <p>Frekuensi yang dikonfigurasi, bukan persentase penggunaan CPU.</p>
        </article>
        <dl className="processor-facts">
          <div><dt>Jumlah inti</dt><dd>2</dd></div>
          <div><dt>Waktu aktif</dt><dd>2j 14m</dd></div>
          <div><dt>Penggunaan CPU</dt><dd>Tidak tersedia</dd></div>
          <div><dt>Tugas</dt><dd>Tidak tersedia</dd></div>
        </dl>
      </section>
      <aside className="caveat-panel">
        <h2>Penggunaan CPU tidak ditebak</h2>
        <p>Adaptor tidak mengirim nilai penggunaan CPU. Frekuensi clock tidak dapat menggantikan pengukuran tersebut.</p>
      </aside>
    </div>
  );
}

function Diagnostics() {
  return (
    <div className="page">
      <PageHeading title="Diagnostik" detail="Temuan dari sesi simulasi." />
      <section className="finding">
        <div className="finding-status">Periksa</div>
        <div>
          <h2>Tren heap menurun</h2>
          <p className="finding-summary">Data simulasi menunjukkan heap bebas turun selama rentang pengamatan.</p>
          <dl className="finding-grid">
            <div><dt>Bukti</dt><dd>Heap bebas turun dari 118 ke 109 KiB pada sampel simulasi.</dd></div>
            <div><dt>Tingkat keyakinan</dt><dd>Rendah</dd></div>
            <div><dt>Kemungkinan penyebab</dt><dd>Alokasi bertambah atau memori terfragmentasi.</dd></div>
            <div><dt>Pemeriksaan lanjutan</dt><dd>Bandingkan heap total, blok bebas terbesar, dan riwayat alokasi.</dd></div>
          </dl>
        </div>
      </section>
      <aside className="caveat-panel">
        <h2>Makna temuan</h2>
        <p>Tren turun adalah tanda untuk diperiksa, bukan bukti kebocoran. Alokasi normal dan kondisi firmware juga dapat memengaruhi hasil.</p>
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
      <PageHeading title="Perangkat" detail="Status koneksi pada pratinjau lokal." />
      <section className="device-list">
        <div className="device-row">
          <div>
            <strong>Papan bengkel</strong>
            <small>ESP32 DevKit V1 / USB serial</small>
          </div>
          <span className={`connection-label connection-label--${connection}`}>
            {connectionLabels[connection]}
          </span>
          {connection === "disconnected" ? (
            <button type="button" className="btn btn-primary" onClick={() => setConnection("connected")}>Hubungkan</button>
          ) : (
            <button type="button" className="btn" onClick={() => setConnection("disconnected")}>Putuskan</button>
          )}
        </div>
      </section>
      <div className="state-controls" aria-label="Status koneksi simulasi">
        <span>Uji status koneksi</span>
        {(["connected", "stale", "disconnected"] as Connection[]).map((state) => (
          <button
            type="button"
            key={state}
            className={connection === state ? "range-button is-active" : "range-button"}
            aria-pressed={connection === state}
            onClick={() => setConnection(state)}
          >
            {connectionLabels[state]}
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
    anchor.download = "sesi-emsl-01.json";
    anchor.click();
    URL.revokeObjectURL(url);
    setExported(true);
  };

  return (
    <div className="page">
      <PageHeading title="Sesi" detail="Riwayat dan ekspor sesi simulasi." />
      <section className="session-list">
        <div className="session-row">
          <div><strong>Sesi 01</strong><small>Hari ini, 09.38</small></div>
          <span>Data simulasi</span>
          <button type="button" className="btn" onClick={exportSession}>Ekspor JSON</button>
        </div>
      </section>
      <p className="export-feedback" role="status">{exported ? "Berkas sesi simulasi berhasil disiapkan." : ""}</p>
    </div>
  );
}

function Settings({
  settings,
  onSave,
}: {
  settings: DashboardSettings;
  onSave: (next: DashboardSettings) => void;
}) {
  const [interval, setInterval] = useState<DashboardSettings["interval"]>(settings.interval);
  const [motion, setMotion] = useState<DashboardSettings["motion"]>(settings.motion);
  const [saved, setSaved] = useState(false);

  return (
    <div className="page">
      <PageHeading title="Pengaturan" detail="Atur pembaruan data dan gerakan antarmuka." />
      <form className="settings-form" onSubmit={(event) => {
        event.preventDefault();
        onSave({ interval, motion });
        setSaved(true);
      }}>
        <label>
          <span>Interval pembaruan</span>
          <select value={interval} onChange={(event) => setInterval(event.target.value as DashboardSettings["interval"])}>
            <option>1 detik</option>
            <option>5 detik</option>
            <option>30 detik</option>
          </select>
        </label>
        <label>
          <span>Gerakan antarmuka</span>
          <select value={motion} onChange={(event) => setMotion(event.target.value as DashboardSettings["motion"])}>
            <option>Dikurangi</option>
            <option>Ikuti sistem</option>
          </select>
        </label>
        <button type="submit" className="btn btn-primary">Simpan pengaturan</button>
      </form>
      <p className="form-feedback" role="status">
        {saved ? "Pengaturan tersimpan di browser ini." : "Pengaturan berlaku untuk browser ini."}
      </p>
    </div>
  );
}

export default App;
