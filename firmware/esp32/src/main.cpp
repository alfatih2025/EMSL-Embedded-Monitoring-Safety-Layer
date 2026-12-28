#include <Arduino.h>
#include <esp_heap_caps.h>
#include "emsl_bounded.h"

#ifndef EMSL_SAMPLE_INTERVAL_MS
#define EMSL_SAMPLE_INTERVAL_MS 2000
#endif
#ifndef EMSL_FIRMWARE_VERSION
#define EMSL_FIRMWARE_VERSION "0.1.0"
#endif
#ifndef EMSL_DEVICE_ID
#define EMSL_DEVICE_ID "esp32-classic-01"
#endif

static char frame[EMSL_MAX_FRAME_BYTES + 1];
static char session_id[24];
static char device_id[24];
static uint32_t sequence_number = 0;
static uint32_t minimum_heap = UINT32_MAX;
static uint32_t dropped_frames = 0;

static bool emit(size_t length) {
  if (length == 0 || length >= sizeof(frame)) { ++dropped_frames; return false; }
  if (!emsl_write_line(Serial, frame, length, sizeof(frame))) { ++dropped_frames; return false; }
  return true;
}

static void send_hello() {
  const uint64_t mac = ESP.getEfuseMac();
  snprintf(device_id, sizeof(device_id), "esp32-%012llx", static_cast<unsigned long long>(mac));
  snprintf(session_id, sizeof(session_id), "boot-%08lx", static_cast<unsigned long>(millis() ^ static_cast<uint32_t>(mac)));
  const int length = snprintf(frame, sizeof(frame),
    "{\"protocol_version\":\"1.0\",\"type\":\"hello\",\"device_id\":\"%s\",\"session_id\":\"%s\",\"sequence\":0,\"uptime_ms\":%lu,\"sampling_interval_ms\":%u,\"platform\":{\"vendor\":\"Espressif\",\"mcu\":\"%s\",\"board\":\"ESP32 DevKit V1\",\"architecture\":\"Xtensa\",\"framework\":\"Arduino-ESP32\",\"firmware_version\":\"%s\"},\"capabilities\":{\"memory\":{\"free_heap\":\"supported\",\"heap_min\":\"supported\",\"largest_block\":\"supported\"},\"cpu\":{\"frequency\":\"supported\",\"cores\":\"supported\",\"utilization\":\"unsupported\"}},\"simulated\":false}",
    device_id, session_id, static_cast<unsigned long>(millis()), EMSL_SAMPLE_INTERVAL_MS,
    ESP.getChipModel(), EMSL_FIRMWARE_VERSION);
  if (length < 0 || static_cast<size_t>(length) >= sizeof(frame)) { ++dropped_frames; return; }
  emit(static_cast<size_t>(length));
}

static void send_sample() {
  const uint32_t heap = ESP.getFreeHeap();
  if (heap < minimum_heap) minimum_heap = heap;
  const uint32_t largest = heap_caps_get_largest_free_block(MALLOC_CAP_8BIT);
  const int length = snprintf(frame, sizeof(frame),
    "{\"protocol_version\":\"1.0\",\"type\":\"telemetry\",\"device_id\":\"%s\",\"session_id\":\"%s\",\"sequence\":%lu,\"uptime_ms\":%lu,\"timestamp_ms\":null,\"sampling_interval_ms\":%u,\"metrics\":{\"memory\":{\"free_heap_bytes\":%lu,\"minimum_free_heap_bytes\":%lu,\"largest_free_block_bytes\":%lu},\"cpu\":{\"frequency_hz\":%lu,\"core_count\":%u,\"utilization_percent\":null}},\"simulated\":false}",
    device_id, session_id, static_cast<unsigned long>(++sequence_number), static_cast<unsigned long>(millis()), EMSL_SAMPLE_INTERVAL_MS,
    static_cast<unsigned long>(heap), static_cast<unsigned long>(minimum_heap), static_cast<unsigned long>(largest),
    static_cast<unsigned long>(ESP.getCpuFreqMHz()) * 1000000UL, static_cast<unsigned int>(ESP.getChipCores()));
  if (length < 0 || static_cast<size_t>(length) >= sizeof(frame)) { ++dropped_frames; return; }
  emit(static_cast<size_t>(length));
}

void setup() {
  Serial.begin(115200);
  delay(30);
  send_hello();
}
void loop() {
  static uint32_t previous = 0;
  const uint32_t now = millis();
  if (static_cast<uint32_t>(now - previous) >= EMSL_SAMPLE_INTERVAL_MS) {
    previous = now;
    send_sample();
  }
  (void)dropped_frames; // retained for debugger inspection; no unbounded error output
}
