#pragma once
#include <stdint.h>
namespace motors {
void begin();                      // attach PWM, outputs low (coast)
void setTarget(int l, int r);      // -100..100 % each, before trim/maxspd scaling
void update(uint32_t nowMs);       // slew-limited output; call every loop
void setCarrying(bool carrying);   // limits acceleration and braking (load in the claw)
void stop();                       // normal stop: ramped while carrying, else like stopNow()
void stopNow();                    // immediate brake, ramp state zeroed (S, lock, sleep)
void coast();                      // immediate coast (locked / sleep)
void setLocked(bool locked);       // while locked: output coast, targets ignored
bool moving();
}
