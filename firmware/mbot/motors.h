#pragma once
#include <stdint.h>
namespace motors {
void begin();                      // attach PWM, outputs low (coast)
void setTarget(int l, int r);      // -100..100 % each, before trim/maxspd scaling
void update(uint32_t nowMs);       // slew-limited output; call every loop
void stopNow();                    // immediate brake, ramp state zeroed (S, deadman, disconnect)
void coast();                      // immediate coast (locked / sleep)
void setLocked(bool locked);       // while locked: output coast, targets ignored
bool moving();
}
