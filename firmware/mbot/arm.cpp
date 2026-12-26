// Servo on GPIO20 (shared with the red LED, PCB rev B2: R28 -> J8 pin 3; servo power from J8 pin 4).
#include <Arduino.h>
#include "arm.h"
#include "arm_logic.h"
#include "config.h"
#include "led.h"
#include "settings.h"
#include "sensors.h"

namespace {
mbot::ArmSlew slew;
bool on = false;
uint32_t lastDuty = 0;

void writeDuty(uint32_t d) {
  if (d == lastDuty) return;
  lastDuty = d;
  ledcWrite(PIN_SERVO, d);      // duty 0 = no pulses
}
}  // namespace

namespace arm {

void setEnabled(bool e) {
  if (e == on) return;
  slew.reset();
  if (e) {
    led::setRedAvailable(false);                  // releases GPIO20
    ledcAttachChannel(PIN_SERVO, kServoHz, kServoBits, CH_SERVO);
    ledcWrite(PIN_SERVO, 0);                      // the channel may retain an old duty
    lastDuty = 0; on = true;
  } else {
    on = false;
    ledcDetach(PIN_SERVO);
    pinMode(PIN_SERVO, OUTPUT); digitalWrite(PIN_SERVO, LOW);
    led::setRedAvailable(true);
  }
}
bool enabled() { return on; }
void command(int pos) { if (on) slew.command(pos); }
void hold() { slew.hold(); }
bool brownout() { return slew.brownout(); }

void update(uint32_t now, int motorL, int motorR, bool locked) {
  if (!on) return;
  mbot::ArmSlew::In in;
  in.spdPctS = g_cfg.armspd; in.motorL = motorL; in.motorR = motorR; in.locked = locked;
  in.vbatMv = sensors::lastBatteryMv();
  in.rangeUs = (int)g_cfg.armmax - (int)g_cfg.armmin;
  slew.update(now, in);
  writeDuty(slew.pulsesOn() ? mbot::servoDuty(slew.pulseUs(g_cfg.armmin, g_cfg.armmax), kServoBits) : 0);
}
int position() { return on ? slew.position() : -1; }
void off() { if (on) writeDuty(0); }

}  // namespace arm
