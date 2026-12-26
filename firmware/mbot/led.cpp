// Two discrete LEDs: GREEN (GPIO8, active low) and RED (GPIO20, active high), LEDC PWM at 1 kHz / 8 bit.
// `L r g b`: r -> red LED, g -> green LED, b is ignored (no blue LED). Yellow = both.
// With the servo arm enabled GPIO20 is the servo signal: only the green LED is driven.
#include <Arduino.h>
#include "led.h"
#include "config.h"

namespace {
uint8_t ur = 0, ug = 255;              // default connected colour: green steady
uint32_t identUntil = 0, identStart = 0;
bool identActive = false;
int lr = -1, lg = -1;                  // last written (cap-applied), -1 = force first write
uint32_t lastWrite = 0;
bool red = true;                       // red LED owns GPIO20
constexpr int kFull = 1 << kLedPwmBits;

void write(uint8_t r, uint8_t g) {     // before cap
  int rc = (uint16_t)r * kLedMaxPercent / 100;
  int gc = (uint16_t)g * kLedMaxPercent / 100;
  if (rc == lr && gc == lg) return;
  lr = rc; lg = gc;
  if (red) ledcWrite(PIN_LED_R, rc);       // active high; 0 = constant low
  ledcWrite(PIN_LED_G, kFull - gc);        // active low; duty == 2^bits = constant high = off
}
uint8_t tri(uint32_t t, uint32_t period) {          // 0..255..0 triangle
  uint32_t p = t % period, h = period / 2;
  return (uint8_t)((p < h ? p : period - p) * 255 / h);
}
}  // namespace

namespace led {
void begin(bool redAvailable) {
  red = redAvailable;
  if (red) ledcAttachChannel(PIN_LED_R, kLedPwmHz, kLedPwmBits, CH_LED_R);
  ledcAttachChannel(PIN_LED_G, kLedPwmHz, kLedPwmBits, CH_LED_G);
  lr = lg = -1; write(0, 0);
}
void setUser(uint8_t r, uint8_t g, uint8_t) { ur = r; ug = g; }
void identify(uint32_t now) { identActive = true; identStart = now; identUntil = now + 2400; }
// Factory test: without the red LED any colour shows on green, so every prompt stays visible.
void setRaw(uint8_t r, uint8_t g, uint8_t) { write(r, red ? g : (r > g ? r : g)); }
void setRedAvailable(bool on) {
  if (on == red) return;
  red = on;
  if (on) ledcAttachChannel(PIN_LED_R, kLedPwmHz, kLedPwmBits, CH_LED_R);
  else ledcDetach(PIN_LED_R);
  lr = lg = -1; write(0, 0);
}
void off() { write(0, 0); }

void update(uint32_t now, const Status& s) {
  if (now - lastWrite < 20) return;
  lastWrite = now;
  if (identActive) {     // both LEDs blink 3x
    if ((int32_t)(now - identUntil) >= 0 || (now - identStart) >= 2400) identActive = false;
    else { if ((now - identStart) % 800 < 400) write(255, 255); else write(0, 0); return; }
  }
  if (s.lowBatt) {
    if (red) write(tri(now, 1200), 0);                                 // red pulse
    else write(0, now % 200 < 100 ? 255 : 0);                          // arm mode: fast green blink
    return;
  }
  if (s.connected) { write(ur, ug); return; }                          // green steady (dim, 40 % cap) or user colour (r ignored in arm mode)
  if (now % 2000 < 200) write(0, 255); else write(0, 0);               // slow green blink = advertising
}
}  // namespace led
