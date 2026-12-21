#pragma once
#include <stdint.h>
namespace led {
struct Status { bool connected; bool usbPower; bool lowBatt; };
void begin();
void setUser(uint8_t r, uint8_t g, uint8_t b);   // colour shown while connected (before 40 % cap)
void identify(uint32_t nowMs);                   // blink white 3x
void update(uint32_t nowMs, const Status& s);
void setRaw(uint8_t r, uint8_t g, uint8_t b);    // direct (factory test); cap still applied
void off();
}
