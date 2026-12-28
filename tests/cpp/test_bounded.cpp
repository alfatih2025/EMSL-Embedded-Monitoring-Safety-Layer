#include <cassert>
#include <cstddef>
#include <cstdint>
#include <string>
#include "emsl_bounded.h"

struct MockSerial {
  std::string bytes;
  size_t write(const uint8_t *data,size_t length){bytes.append(reinterpret_cast<const char*>(data),length);return length;}
  size_t write(uint8_t value){bytes.push_back(static_cast<char>(value));return 1;}
};
int main(){
  assert(emsl_frame_length_valid(511,512));
  assert(!emsl_frame_length_valid(512,513));
  assert(!emsl_frame_length_valid(0,512));
  assert(emsl_sequence_gap(4,8)==3);
  assert(emsl_sequence_gap(8,4)==0);
  MockSerial port; const char line[]="{}";
  assert(emsl_write_line(port,line,2,sizeof(line)));
  assert(port.bytes=="{}\n");
  assert(!emsl_write_line(port,line,512,sizeof(line)));
}
