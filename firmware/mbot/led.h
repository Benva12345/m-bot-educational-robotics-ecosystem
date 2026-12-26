#pragma once
#include <stdint.h>
namespace led {
struct Status { bool connected; bool usbPower; bool lowBatt; };
void begin(bool redAvailable = true);            // false: never touch GPIO20
void setUser(uint8_t r, uint8_t g, uint8_t b);   // colour shown while connected (before 40 % cap)
void identify(uint32_t nowMs);                   // blink white 3x
void update(uint32_t nowMs, const Status& s);
void setRaw(uint8_t r, uint8_t g, uint8_t b);    // direct (factory test); cap still applied
void off();
void setRedAvailable(bool on);                   // false: GPIO20 belongs to the servo arm, green-only patterns
}
