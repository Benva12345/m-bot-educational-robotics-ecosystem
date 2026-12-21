// Piezo through LEDC (own timer: different frequency/resolution from the motor PWM).
#include <Arduino.h>
#include "piezo.h"
#include "config.h"

namespace {
piezo::Note q[8];
uint8_t qn = 0, qi = 0;
bool playing = false;
uint32_t noteEnd = 0;

void startNote(uint32_t now) {
  const piezo::Note& n = q[qi];
  ledcWriteTone(PIN_PIEZO, n.hz);            // 0 => silent, duty 0
  noteEnd = now + n.ms;
}
}  // namespace

namespace piezo {
void begin() {
  ledcAttachChannel(PIN_PIEZO, 2000, 10, CH_PIEZO);
  ledcWriteTone(PIN_PIEZO, 0);
}
void stop() { playing = false; qn = qi = 0; ledcWriteTone(PIN_PIEZO, 0); }
void play(const Note* notes, uint8_t n) {
  if (n > 8) n = 8;
  if (!n) { stop(); return; }
  for (uint8_t i = 0; i < n; ++i) q[i] = notes[i];
  qn = n; qi = 0; playing = true;
  startNote(millis());
}
void beep(uint16_t hz, uint16_t ms) { Note n{hz, ms}; play(&n, 1); }
bool busy() { return playing; }
void update(uint32_t now) {
  if (!playing || (int32_t)(now - noteEnd) < 0) return;
  if (++qi >= qn) { stop(); return; }
  startNote(now);
}
}  // namespace piezo
