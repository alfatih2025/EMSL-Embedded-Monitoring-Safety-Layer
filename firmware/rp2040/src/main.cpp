#include <Arduino.h>
#include <pico/unique_id.h>
#include <string.h>
#include "emsl_bounded.h"

#ifndef EMSL_SAMPLE_INTERVAL_MS
#define EMSL_SAMPLE_INTERVAL_MS 2000
#endif
#ifndef EMSL_FIRMWARE_VERSION
#define EMSL_FIRMWARE_VERSION "0.1.0"
#endif

static char frame[EMSL_MAX_FRAME_BYTES + 1];
static char device_id[40] = "rp2040-pico-unknown";
static char session_id[24];
static uint32_t sequence_number=0, dropped_frames=0;
static bool emit(int n) {
  if (n < 0 || static_cast<size_t>(n) >= sizeof(frame)) { ++dropped_frames; return false; }
  if (!emsl_write_line(Serial, frame, static_cast<size_t>(n), sizeof(frame))) { ++dropped_frames; return false; }
  return true;
}
static void send_hello() {
  char board_id[24]; pico_get_unique_board_id_string(board_id,sizeof(board_id));
  snprintf(device_id,sizeof(device_id),"pico-%.16s",board_id);
  snprintf(session_id,sizeof(session_id),"boot-%08lx",static_cast<unsigned long>(micros()));
  const int n=snprintf(frame,sizeof(frame),
   "{\"protocol_version\":\"1.0\",\"type\":\"hello\",\"device_id\":\"%s\",\"session_id\":\"%s\",\"sequence\":0,\"uptime_ms\":%lu,\"sampling_interval_ms\":%u,\"platform\":{\"vendor\":\"Raspberry Pi\",\"mcu\":\"RP2040\",\"board\":\"Raspberry Pi Pico\",\"architecture\":\"ARM Cortex-M0+\",\"framework\":\"Arduino-Pico\",\"firmware_version\":\"%s\"},\"capabilities\":{\"memory\":{\"sram_total\":\"supported\",\"free_heap_bytes\":\"unsupported\"},\"cpu\":{\"frequency\":\"supported\",\"cores\":\"supported\",\"utilization\":\"unsupported\"}},\"simulated\":false}",
   device_id,session_id,static_cast<unsigned long>(millis()),EMSL_SAMPLE_INTERVAL_MS,EMSL_FIRMWARE_VERSION);
  emit(n);
}
static void send_sample() {
  const int n=snprintf(frame,sizeof(frame),
   "{\"protocol_version\":\"1.0\",\"type\":\"telemetry\",\"device_id\":\"%s\",\"session_id\":\"%s\",\"sequence\":%lu,\"uptime_ms\":%lu,\"timestamp_ms\":null,\"sampling_interval_ms\":%u,\"metrics\":{\"memory\":{\"sram_total_bytes\":270336},\"cpu\":{\"frequency_hz\":%lu,\"core_count\":2,\"utilization_percent\":null}},\"simulated\":false}",
   device_id,session_id,static_cast<unsigned long>(++sequence_number),static_cast<unsigned long>(millis()),EMSL_SAMPLE_INTERVAL_MS,static_cast<unsigned long>(F_CPU));
  emit(n);
}
void setup(){Serial.begin(115200);send_hello();}
void loop(){static uint32_t previous=0;const uint32_t now=millis();if(static_cast<uint32_t>(now-previous)>=EMSL_SAMPLE_INTERVAL_MS){previous=now;send_sample();}(void)dropped_frames;}
