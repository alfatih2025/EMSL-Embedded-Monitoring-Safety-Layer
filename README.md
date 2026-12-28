# EMSL: Lapisan Pemantauan dan Keselamatan Sistem Tertanam

EMSL adalah proyek untuk mengirim telemetri dari mikrokontroler ke gateway lokal, menyimpan riwayat sesi, dan membantu pengembang melihat kondisi perangkat. Firmware mengirim data melalui USB serial dengan protokol JSON berbatas ukuran. Gateway Python memvalidasi data, menyimpan sampel ke SQLite, menyediakan REST API dan WebSocket, serta menjalankan diagnostik berbasis aturan.

EMSL membantu menemukan gejala seperti heap bebas yang rendah atau terus menurun. EMSL tidak mencegah kerusakan memori, memperbaiki firmware, atau menjamin kompatibilitas dengan semua mikrokontroler. Setiap papan perlu adaptor yang sesuai dan pengujian pada perangkat fisik.

> **Status:** pratinjau pengembang. CI terbaru berhasil membangun firmware ESP32, Uno, dan Pico serta menjalankan tes dashboard, gateway, dan Rust. Pengujian pada papan fisik dan pengukuran penggunaan RAM, flash, serta CPU belum dilakukan.

## Fungsi proyek

- **Mengirim telemetri dengan batas yang jelas.** Protokol v1 memakai JSON berbasis baris dengan batas ukuran frame 512 byte. Perangkat mengumumkan metrik yang didukung, lalu mengirim sampel dengan nomor urut dan waktu aktif.
- **Menghubungkan firmware ke aplikasi lokal.** Gateway menerima koneksi USB serial, memvalidasi frame, mencatat status perangkat dan sesi, lalu menyediakan data melalui REST API dan WebSocket.
- **Menyimpan dan mengekspor riwayat.** Gateway menyimpan sesi, peristiwa, dan sampel telemetri di SQLite. Sesi dapat diekspor sebagai JSON atau CSV, serta diimpor kembali dalam batas ukuran yang ditetapkan.
- **Menampilkan tren dan status.** Dashboard menampilkan grafik, informasi perangkat, sesi, dan diagnostik. Aplikasi React di direktori utama masih menggunakan data simulasi. Dashboard di `apps/dashboard/` terhubung ke REST API dan WebSocket gateway.
- **Menandai gejala, bukan memperbaiki perangkat.** Diagnostik dapat memberi peringatan untuk heap rendah, tren heap menurun, blok bebas terbesar yang kecil, telemetri terlambat, atau perangkat yang berulang kali reset. Hasilnya merupakan petunjuk untuk pemeriksaan, bukan bukti pasti adanya kerusakan atau kebocoran memori.
- **Membedakan jenis pengukuran.** Kapasitas SRAM, heap bebas, heap minimum, blok bebas terbesar, dan estimasi SRAM bebas memiliki arti berbeda. Nilai yang tidak didukung tidak diisi dengan angka buatan.
- **Menyediakan adaptor firmware terbatas.** Source saat ini mencakup ESP32 klasik, Arduino Uno R3 berbasis ATmega328P, dan Raspberry Pi Pico berbasis RP2040. Tiap adaptor memakai buffer berukuran tetap dan penulisan frame berbatas.
- **Menyertakan helper Rust opsional.** Modul `no_std` menyediakan pemeriksaan panjang dan nomor urut melalui C ABI. Jalur firmware C++ tidak bergantung pada modul ini.

## Papan dan metrik yang tersedia

| Target yang didukung | Metrik dari adaptor | Batasan |
|---|---|---|
| ESP32 DevKit V1 klasik | Heap bebas, heap minimum, blok bebas terbesar, frekuensi CPU, jumlah inti, waktu aktif | Utilisasi CPU tidak didukung |
| Arduino Uno R3, ATmega328P | Kapasitas SRAM, estimasi SRAM bebas, clock, waktu aktif | Tidak melaporkan heap, penggunaan stack, atau utilisasi CPU. Buffer frame 512 byte mengambil bagian besar dari SRAM 2 KB |
| Raspberry Pi Pico, RP2040 | Kapasitas SRAM, frekuensi CPU, jumlah inti, waktu aktif | Adaptor saat ini tidak melaporkan heap bebas. Dukungan ini hanya untuk Pico yang disebutkan, bukan seluruh papan berbasis RP2040 |
| Simulator | Metrik sintetis untuk profil ESP32 | Bukan data perangkat fisik dan selalu ditandai sebagai simulasi |

Build firmware pada target-target tersebut lulus di CI. Belum ada hasil pengukuran overhead atau validasi koneksi dan perilaku pada perangkat fisik. Karena itu, daftar ini tidak berarti EMSL sudah mendukung semua tipe mikrokontroler.

## Status implementasi dan verifikasi

| Bagian | Yang tersedia | Status |
|---|---|---|
| Protokol | Skema v1, fixture, deklarasi kapabilitas, parser, pembatas frame | Tes host berjalan di CI |
| Firmware ESP32 | Adaptor Arduino-ESP32 untuk ESP32 klasik | Build PlatformIO lulus di CI; belum diuji pada papan fisik |
| Gateway dan serial | REST API, WebSocket, pemilihan port serial, simulator, SQLite, status data terlambat dan reset | Tes host lulus; koneksi ke perangkat serial fisik belum divalidasi |
| Dashboard | Aplikasi React simulasi dan dashboard gateway di `apps/dashboard/` | Tes dan build lulus di CI; dashboard React utama belum terhubung langsung ke gateway |
| Diagnostik | Aturan heap rendah dan tren, blok bebas terbesar, stack jika datanya valid, reset dan telemetri terlambat | Tes deterministik lulus |
| Firmware Uno dan Pico | Adaptor Arduino AVR dan Arduino-Pico | Build PlatformIO lulus di CI; belum diuji pada papan fisik |
| Modul Rust opsional | Helper `no_std` dan C ABI | Tes Cargo lulus di CI |
| Pengukuran perangkat | Prosedur pengukuran RAM, flash, CPU, serial, dan stack | Belum dilakukan pada perangkat fisik |

## Kebutuhan

- Python 3.11 atau lebih baru untuk gateway.
- Node.js 20 atau lebih baru untuk tes dashboard dan aplikasi React.
- PlatformIO Core 6.x untuk membangun firmware.
- Papan yang didukung, kabel USB data, dan izin akses port serial untuk pengujian perangkat.
- Rust dan Cargo hanya untuk menguji modul Rust opsional.

## Menjalankan gateway

Buat lingkungan Python, pasang dependensi, lalu jalankan gateway:

```bash
python -m venv .venv
. .venv/bin/activate                 # Windows: .venv\Scripts\activate
python -m pip install -e '.[dev]'
emsl-gateway
```

Secara default, gateway hanya menerima koneksi lokal di `127.0.0.1:8765`. Buka <http://127.0.0.1:8765/> untuk dashboard yang terhubung ke gateway. Basis data SQLite tersimpan di `~/.emsl/emsl.sqlite`; atur `EMSL_DB_PATH` atau argumen `--db PATH` untuk memilih lokasi lain. CLI menolak alamat host non-loopback.

Endpoint utama:

- `GET /api/health`, `/api/ports`, `/api/devices`, `/api/sessions`
- `POST /api/connect`, `/api/disconnect`
- `POST /api/simulator/start`, `/api/simulator/stop`
- `GET /api/sessions/{id}`, `/samples`, `/export?format=json|csv`
- `POST /api/sessions/import`
- `GET /api/devices/{id}/diagnostics`
- `WS /ws/telemetry`

Gateway tidak menyediakan endpoint untuk mem-flash firmware atau menjalankan perintah pada mikrokontroler. Kontrol yang mengubah status terbatas pada koneksi serial dan simulator.

## Menjalankan dashboard React simulasi

Aplikasi React di direktori utama berjalan terpisah dari gateway dan saat ini hanya menampilkan data simulasi:

```bash
npm ci
npm run dev -- --host 127.0.0.1 --port 4173
```

Untuk pemantauan melalui gateway, gunakan dashboard yang disajikan di <http://127.0.0.1:8765/>. Aplikasi tersebut menerima pembaruan REST API dan WebSocket serta menampilkan status kapabilitas dan koneksi.

## Menjalankan simulator

Dashboard gateway memiliki kontrol untuk memulai demo. Simulator juga dapat dijalankan melalui API:

```bash
curl -X POST http://127.0.0.1:8765/api/simulator/start \
  -H 'Content-Type: application/json' \
  -d '{"scenario":"leak","interval_ms":1000}'
```

Skenario yang tersedia: `healthy`, `leak`, `noisy`, dan `reconnect`. Setiap frame simulasi memiliki penanda `simulated`; dashboard menampilkannya agar tidak tertukar dengan data perangkat.

Untuk mencetak fixture tanpa menjalankan gateway:

```bash
emsl-simulator --scenario healthy --interval-ms 1000 --count 10
```

## Protokol dan arti metrik

Setiap baris berisi satu objek JSON UTF-8 dengan `protocol_version: "1.0"`. Gateway menolak frame yang melebihi 512 byte termasuk karakter newline. Jika sebuah frame terlalu panjang, gateway membuang sisa baris tersebut sampai newline sebelum melanjutkan pembacaan.

Frame `hello` mengumumkan `device_id`, `session_id`, platform, interval sampel, dan status kapabilitas memori atau CPU. Frame telemetri membawa nomor urut yang meningkat dan waktu aktif perangkat. Gateway memakai waktu penerimaan lokal untuk menentukan apakah telemetri terlambat.

Status kapabilitas adalah `supported`, `unsupported`, `unavailable`, atau `disabled`. Nilai `null` berarti pengukuran tidak tersedia, sedangkan angka `0` berarti nilai yang benar-benar terukur nol. Frekuensi CPU bukan ukuran utilisasi CPU. Detail kontrak tersedia di [Protokol v1](docs/protocol/PROTOCOL_V1.md) dan [skema JSON](src/emsl/schemas/emsl-frame-v1.schema.json).

## Membangun firmware

Setiap adaptor memiliki target PlatformIO sendiri:

```bash
pio run -d firmware/esp32
pio run -d firmware/avr
pio run -d firmware/rp2040
```

CI terbaru berhasil membangun ketiga target tersebut. Build yang lulus tidak menggantikan pengujian pada papan fisik. Ukur penggunaan flash dan SRAM, heap saat beban kerja, waktu serialisasi, serta CPU sebelum memakai adaptor bersama aplikasi produksi. Pada Uno dengan SRAM 2 KB, periksa juga ruang untuk stack dan aplikasi karena buffer frame berukuran 512 byte cukup besar dibanding kapasitas tersebut.

## Menjalankan pemeriksaan

```bash
python -m unittest discover -s tests -v
python -m compileall -q src tests
npm test
npm run build
npm test --prefix apps/dashboard
python scripts/stress_gateway.py --count 40
python scripts/soak_gateway.py --duration-seconds 60
python -m json.tool src/emsl/schemas/emsl-frame-v1.schema.json >/dev/null
```

Skrip stress menjalankan gateway dan simulator dalam proses pengujian. Skrip soak memerlukan gateway yang sudah berjalan di `127.0.0.1:8765`; durasi bawaan satu menit. Tes helper C++ berjalan bersama tes Python jika compiler C++ host tersedia.

Untuk modul Rust opsional:

```bash
cargo test --manifest-path firmware/rust-bounded/Cargo.toml
```

## Pekerjaan yang masih diperlukan

- Uji setiap target fisik melalui USB serial, termasuk boot, reset, sesi, reconnect, telemetri terlambat, nomor urut, kapabilitas metrik, dan frame yang dibuang.
- Ukur penggunaan flash, SRAM statis, heap, waktu CPU untuk pengambilan sampel, bandwidth serial, serta ruang stack pada beban kerja nyata.
- Pastikan ambang diagnostik sesuai dengan papan dan aplikasi. Penurunan heap adalah sinyal untuk diperiksa, bukan bukti kebocoran memori.
- Hubungkan aplikasi React utama ke kontrak REST/WebSocket gateway setelah perilakunya disamakan dengan dashboard `apps/dashboard/`.
- Lakukan pengujian soak lebih lama dan validasi pemulihan SQLite setelah proses berhenti atau terjadi kesalahan disk.
- Perluas dukungan mikrokontroler dengan adaptor spesifik. Setiap adaptor harus menyatakan metrik yang benar-benar tersedia dan melewati tes kontrak, build, serta uji hardware sebelum dinyatakan didukung.

Lihat [matriks dukungan](docs/support-matrix.md), [daftar pemeriksaan rilis](docs/release-checklist.md), dan [templat pengukuran overhead](reports/overhead-template.md). Build firmware yang lulus tidak berarti adaptor sudah diuji pada hardware.

## Dokumentasi

- [Arsitektur](docs/architecture.md) dan [ADR 0001](docs/adr/0001-technology-and-protocol.md)
- [Protokol v1](docs/protocol/PROTOCOL_V1.md) dan [panduan penulisan adaptor](docs/adapter-authoring.md)
- [Instalasi](docs/installation.md) dan [pemecahan masalah](docs/troubleshooting.md)
- [Matriks dukungan](docs/support-matrix.md) dan [prosedur uji hardware](docs/hardware-test-procedure.md)
- [Pengukuran overhead](docs/overhead-measurement.md) dan [daftar pemeriksaan rilis](docs/release-checklist.md)
- [PRD](PRD_EMSL.md), [fase 1 hingga 9](PHASE_01.md), dan [arah desain](DESIGN_DIRECTION.md)
