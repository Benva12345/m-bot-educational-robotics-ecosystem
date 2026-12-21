#include <Arduino.h>
#include "led.h"
#include "config.h"

namespace {
uint8_t ur = 0, ug = 255, ub = 0;      // default connected colour: green
uint32_t identUntil = 0, identStart = 0;
bool identActive = false;
uint8_t lr = 255, lg = 255, lb = 255;  // last written (cap-applied), 255 = force first write
uint32_t lastWrite = 0;

void write(uint8_t r, uint8_t g, uint8_t b) {      // r,g,b before cap
  r = (uint16_t)r * kLedMaxPercent / 100;
  g = (uint16_t)g * kLedMaxPercent / 100;
  b = (uint16_t)b * kLedMaxPercent / 100;
  if (r == lr && g == lg && b == lb) return;
  lr = r; lg = g; lb = b;
  rgbLedWrite(PIN_RGB, r, g, b);
}
uint8_t tri(uint32_t t, uint32_t period) {          // 0..255..0 triangle
  uint32_t p = t % period, h = period / 2;
  return (uint8_t)((p < h ? p : period - p) * 255 / h);
}
}  // namespace

namespace led {
void begin() { lr = lg = lb = 255; write(0, 0, 0); }
void setUser(uint8_t r, uint8_t g, uint8_t b) { ur = r; ug = g; ub = b; }
void identify(uint32_t now) { identActive = true; identStart = now; identUntil = now + 1200; }
void setRaw(uint8_t r, uint8_t g, uint8_t b) { write(r, g, b); }
void off() { write(0, 0, 0); }

void update(uint32_t now, const Status& s) {
  if (now - lastWrite < 20) return;
  lastWrite = now;
  if (identActive) {
    if ((int32_t)(now - identUntil) >= 0) identActive = false;
    else { if ((now - identStart) % 400 < 200) write(255, 255, 255); else write(0, 0, 0); return; }
  }
  if (s.lowBatt && !s.usbPower) { uint8_t v = tri(now, 1200); write(v, 0, 0); return; }      // red pulse
  if (s.usbPower) { uint8_t v = 40 + tri(now, 3000) * 215 / 255; write(v, v / 3, 0); return; } // amber breathing = charging
  if (s.connected) { write(ur, ug, ub); return; }
  if (now % 1000 < 100) write(0, 0, 255); else write(0, 0, 0);                                       // blue blink = advertising
}
}  // namespace led
