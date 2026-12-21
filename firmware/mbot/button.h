#pragma once
#include <stdint.h>
namespace button {
void begin();
bool update(uint32_t nowMs);        // returns true when the debounced state changed
bool pressed();
uint32_t heldMs(uint32_t nowMs);    // how long it has been continuously pressed (0 if not)
}
