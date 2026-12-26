#pragma once
#include <stdint.h>
namespace arm {
void setEnabled(bool on);                 // takes over / releases GPIO20 (call after led::begin())
bool enabled();
void command(int pos);                    // 0..100
bool brownout();                          // VBAT dipped during a move (latched until reboot / re-enable)
void hold();                              // stop moving, keep holding the current position
void update(uint32_t nowMs, int motorL, int motorR, bool locked);  // every loop; motor commands in percent
int  position();                          // 0..100, -1 when disabled
void off();                               // no pulses (deep sleep)
}
