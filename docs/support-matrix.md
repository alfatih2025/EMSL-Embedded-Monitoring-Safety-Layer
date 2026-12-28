# Matriks dukungan papan

| Target spesifik | MCU | Framework / transport | Metrik yang dikirim | Status build | Diuji pada hardware | Catatan |
|---|---|---|---|---|---|---|
| ESP32 DevKit V1 klasik | ESP32 | Arduino-ESP32 / USB serial | Heap bebas dan minimum, blok bebas terbesar, frekuensi CPU, jumlah inti, waktu aktif | Build PlatformIO lulus di CI | Tidak | Utilisasi CPU tidak didukung |
| Arduino Uno R3 | ATmega328P | Arduino AVR / USB serial | Kapasitas SRAM, estimasi SRAM bebas, clock, waktu aktif | Build PlatformIO lulus di CI | Tidak | Tidak mengklaim pengukuran heap, stack, atau utilisasi CPU; memakai buffer tetap |
| Raspberry Pi Pico | RP2040 | Arduino-Pico / USB serial | Kapasitas SRAM, frekuensi CPU, jumlah inti, waktu aktif | Build PlatformIO lulus di CI | Tidak | Heap bebas tidak dilaporkan; target ini hanya mencakup Pico, bukan seluruh keluarga RP2040 |
| Simulator | Profil ESP32 simulasi | Gateway HTTP/WebSocket | Metrik sintetis dengan penanda simulasi | Dapat diuji di host | Tidak berlaku | Penanda `simulated` dipertahankan dan data tidak ditampilkan sebagai hasil pengukuran hardware |

Build yang lulus di CI membuktikan source dapat dikompilasi pada konfigurasi CI, bukan bahwa adaptor telah diuji di papan fisik. Catat versi toolchain dan bukti pengujian sebelum menyatakan sebuah target lolos uji hardware.
