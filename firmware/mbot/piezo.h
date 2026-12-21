#pragma once
#include <stdint.h>
namespace piezo {
struct Note { uint16_t hz; uint16_t ms; };     // hz 0 = rest
void begin();
void beep(uint16_t hz, uint16_t ms);           // replaces anything playing
void play(const Note* notes, uint8_t n);       // up to 8 notes, non-blocking
void stop();
void update(uint32_t nowMs);
bool busy();
}
