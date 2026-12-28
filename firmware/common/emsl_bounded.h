#pragma once
#include <stddef.h>
#include <stdint.h>

// Shared host/firmware contract helper. Does not parse or trust JSON contents.
static const size_t EMSL_MAX_FRAME_BYTES = 512;
inline bool emsl_frame_length_valid(size_t bytes, size_t capacity) {
  return bytes > 0 && bytes + 1 <= EMSL_MAX_FRAME_BYTES && bytes + 1 <= capacity;
}
inline uint32_t emsl_sequence_gap(uint32_t previous, uint32_t current) {
  return current > previous && current - previous > 1 ? current - previous - 1 : 0;
}

template <typename SerialPort>
inline bool emsl_write_line(SerialPort &port, const char *buffer, size_t bytes,
                            size_t capacity) {
  if (!buffer || !emsl_frame_length_valid(bytes, capacity)) return false;
  // Blocking is bounded by the validated line length and configured serial baud.
  // This permits frames larger than the UART TX ring without dynamic buffering.
  port.write(reinterpret_cast<const uint8_t *>(buffer), bytes);
  port.write(static_cast<uint8_t>('\n'));
  return true;
}
