#include <Arduino.h>
#include "button.h"
#include "config.h"

namespace {
constexpr uint32_t kDebounceMs = 25;
bool stable = false, raw = false;
uint32_t rawSince = 0, pressedAt = 0;
}
namespace button {
void begin() { pinMode(PIN_BUTTON, INPUT); /* external 10k pull-up */ stable = raw = (digitalRead(PIN_BUTTON) == LOW); rawSince = pressedAt = millis(); }
bool update(uint32_t now) {
  bool r = (digitalRead(PIN_BUTTON) == LOW);
  if (r != raw) { raw = r; rawSince = now; return false; }
  if (raw != stable && now - rawSince >= kDebounceMs) {
    stable = raw; if (stable) pressedAt = now;
    return true;
  }
  return false;
}
bool pressed() { return stable; }
uint32_t heldMs(uint32_t now) { return stable ? now - pressedAt : 0; }
}
