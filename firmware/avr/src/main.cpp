#include <Arduino.h>
#include <avr/io.h>
#include <EEPROM.h>
#include "emsl_bounded.h"

#ifndef EMSL_SAMPLE_INTERVAL_MS
#define EMSL_SAMPLE_INTERVAL_MS 5000
#endif
#ifndef EMSL_FIRMWARE_VERSION
#define EMSL_FIRMWARE_VERSION "0.1.0"
#endif
#ifndef EMSL_DEVICE_ID
#define EMSL_DEVICE_ID ""
#endif

extern char __heap_start;
extern char *__brkval;
static char frame[EMSL_MAX_FRAME_BYTES];
static char session_id[20] = "uno-boot-1";
static char device_id[40];
static uint32_t sequence_number = 0;
static uint32_t dropped_frames = 0;

static void init_device_id() {
  const char configured[] = EMSL_DEVICE_ID;
  if (configured[0] != '\0') {
    snprintf(device_id, sizeof(device_id), "%s", configured);
    return;
  }

  constexpr uint8_t magic[4] = {'E','M','S','L'};
  if (EEPROM.read(0) == magic[0] && EEPROM.read(1) == magic[1] &&
      EEPROM.read(2) == magic[2] && EEPROM.read(3) == magic[3]) {
    uint32_t stored = 0;
    EEPROM.get(4, stored);
    snprintf(device_id, sizeof(device_id), "uno328p-%08lx", static_cast<unsigned long>(stored));
    return;
  }

  randomSeed(analogRead(A0) ^ micros());
  const uint32_t generated = random(0L, 0x7fffffffL) ^ static_cast<uint32_t>(micros());
  EEPROM.put(4, generated);
  EEPROM.write(0, magic[0]);
  EEPROM.write(1, magic[1]);
  EEPROM.write(2, magic[2]);
  EEPROM.write(3, magic[3]);
  snprintf(device_id, sizeof(device_id), "uno328p-%08lx", static_cast<unsigned long>(generated));
}

static uint16_t free_sram_estimate() {
  char stack_marker;
  char *heap_end = __brkval ? __brkval : &__heap_start;
  const intptr_t difference = reinterpret_cast<intptr_t>(&stack_marker) - reinterpret_cast<intptr_t>(heap_end);
  return difference > 0 ? static_cast<uint16_t>(difference) : 0;
}
static void send_line(int length) {
  if (length < 0 || static_cast<size_t>(length) >= sizeof(frame)) { ++dropped_frames; return; }
  if (!emsl_write_line(Serial, frame, static_cast<size_t>(length), sizeof(frame))) ++dropped_frames;
}
static void send_hello() {
  const int n = snprintf(frame, sizeof(frame),
    "{\"protocol_version\":\"1.0\",\"type\":\"hello\",\"device_id\":\"%s\",\"session_id\":\"%s\",\"sequence\":0,\"uptime_ms\":%lu,\"sampling_interval_ms\":%u,\"platform\":{\"vendor\":\"Arduino\",\"mcu\":\"ATmega328P\",\"board\":\"Uno R3\",\"architecture\":\"AVR\",\"framework\":\"Arduino AVR\",\"firmware_version\":\"%s\"},\"capabilities\":{\"memory\":{\"sram_total\":\"supported\",\"free_sram_estimate\":\"supported\",\"free_heap_bytes\":\"unsupported\",\"stack_high_water\":\"unsupported\"},\"cpu\":{\"frequency\":\"supported\",\"utilization\":\"unsupported\"}},\"simulated\":false}",
    device_id, session_id, static_cast<unsigned long>(millis()), EMSL_SAMPLE_INTERVAL_MS, EMSL_FIRMWARE_VERSION);
  send_line(n);
}
static void send_sample() {
  const int n = snprintf(frame, sizeof(frame),
    "{\"protocol_version\":\"1.0\",\"type\":\"telemetry\",\"device_id\":\"%s\",\"session_id\":\"%s\",\"sequence\":%lu,\"uptime_ms\":%lu,\"timestamp_ms\":null,\"sampling_interval_ms\":%u,\"metrics\":{\"memory\":{\"sram_total_bytes\":2048,\"free_sram_estimate_bytes\":%u},\"cpu\":{\"frequency_hz\":%lu,\"utilization_percent\":null}},\"simulated\":false}",
    device_id, session_id, static_cast<unsigned long>(++sequence_number), static_cast<unsigned long>(millis()), EMSL_SAMPLE_INTERVAL_MS,
    free_sram_estimate(), static_cast<unsigned long>(F_CPU));
  send_line(n);
}
void setup() { Serial.begin(115200); randomSeed(analogRead(A0) ^ micros()); init_device_id(); snprintf(session_id,sizeof(session_id),"u%08lx",static_cast<unsigned long>(random(0x7fffffffL))); send_hello(); }
void loop() {
  static uint32_t previous = 0;
  const uint32_t now = millis();
  if (static_cast<uint32_t>(now - previous) >= EMSL_SAMPLE_INTERVAL_MS) { previous = now; send_sample(); }
  (void)dropped_frames;
}
