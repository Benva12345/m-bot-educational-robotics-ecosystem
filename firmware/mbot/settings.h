#pragma once
#include <stdint.h>
#include "protocol.h"

struct Settings {
  int8_t  trimL = 0, trimR = 0;   // percent, -20..20
  uint8_t maxspd = 100;           // percent, 20..100
  bool    safestop = false;
  uint8_t chem = 0;               // 0 = NiMH table, 1 = alkaline table
  bool    arm = false;            // servo arm fitted / enabled (GPIO20)
  uint16_t armmin = 1290, armmax = 1710;   // servo pulse [us] at pos 0 / 100
  uint16_t armspd = 100;          // %/s, 10..300
  char    name[mbot::kNameMax + 1] = {0};   // nickname returned by `I`; BLE adv name stays M-Bot-XXXX
};
extern Settings g_cfg;

namespace settings {
void begin(const char* defaultName);        // load from NVS (defaults if absent)
void apply(const mbot::Command& c);         // validate-applied C command, persists to NVS
}
