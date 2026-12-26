// Servo-arm logic (SG90/MG90S grab-and-lift claw): pure, host-testable.
// pos 0 = arm down, claw held open by the cam; pos 100 = arm up, claw spring-closed.
#pragma once
#include <stdint.h>
#include "protocol.h"

namespace mbot {

// Mechanical (arm rev 2): 75 deg travel = 1100..1890 us. Direction unverified: if it moves the wrong way, swap armmin/armmax.
constexpr int kArmMinUsDefault = 1100, kArmMaxUsDefault = 1890;
constexpr int kArmSpdDefault = 100;          // %/s  (= 75 deg/s with the default range)
constexpr int kArmSpdMax = 160;              // %/s  (= 120 deg/s with the default range)
constexpr int kArmMaxUsPerS = 1264;          // 120 deg/s at 10.53 us/deg; also limits a widened pulse range
// Brownout rules (electronics AUDIT section 8)
constexpr int kArmMotorMaxPct = 30;          // arm moves only while both |motor command| <= this
constexpr int kArmBrownoutMv = 4300;         // VBAT below this during a move: pulses off, latched
constexpr uint32_t kArmOffDelayMs = 1000;    // pulses stop this long after reaching pos 0
constexpr uint32_t kServoPeriodUs = 20000;   // 50 Hz

// 0 = accept, otherwise the `E` code for an `A` command.
inline int armCommandError(bool enabled, bool lowBatt, bool brownout, bool usb) {
  if (!enabled) return ERR_ARM;
  if (lowBatt || brownout) return ERR_LOW_BATT;
  if (usb) return ERR_LOCKED;
  return 0;
}

// LEDC duty for a pulse width at 50 Hz with `bits` resolution (rounded).
inline uint32_t servoDuty(int us, int bits) {
  return (uint32_t)(((uint64_t)us * (1u << bits) + kServoPeriodUs / 2) / kServoPeriodUs);
}

// Slew-limited arm position. Internally in milli-percent so that pct/s == milli-percent/ms.
class ArmSlew {
 public:
  struct In {
    int spdPctS = kArmSpdDefault;
    int motorL = 0, motorR = 0;   // motor commands, percent
    bool locked = false;          // motors locked (USB / low battery): no pulses
    int vbatMv = 5000;            // unfiltered; < 1000 = not measurable (switch off), ignored
    int rangeUs = kArmMaxUsDefault - kArmMinUsDefault;
  };
  void reset() { cur_ = tgt_ = 0; pending_ = active_ = locked_ = brownout_ = false; }
  // New `A <pos>` target (clamped to 0..100). Also (re)starts the pulses for `A 0`, as soon as allowed.
  void command(int pos) {
    if (pos < 0) pos = 0;
    if (pos > 100) pos = 100;
    tgt_ = (int32_t)pos * 1000;
    pending_ = true;
  }
  // Stop where we are (BLE disconnect). The position is kept and held.
  void hold() { tgt_ = cur_; pending_ = false; }
  void update(uint32_t now, const In& in) {
    uint32_t dt = now - last_; last_ = now;
    if (dt > 100) dt = 100;
    locked_ = in.locked;
    if (locked_) { hold(); return; }
    if (brownout_) return;
    bool busy = in.motorL > kArmMotorMaxPct || in.motorL < -kArmMotorMaxPct ||
                in.motorR > kArmMotorMaxPct || in.motorR < -kArmMotorMaxPct;
    if (busy) { zeroAt_ = now; return; }        // pause: keep target, keep holding if already pulsing
    if (pending_) {                             // start pulses at the current (park) position, move next tick
      pending_ = false; active_ = true; zeroAt_ = now; dt = 0;
    }
    if (!active_) return;
    if (cur_ != tgt_ && in.vbatMv >= 1000 && in.vbatMv < kArmBrownoutMv) {
      brownout_ = true; active_ = false; tgt_ = cur_; return;
    }
    int spd = in.spdPctS;
    int range = in.rangeUs < 0 ? -in.rangeUs : in.rangeUs;
    if (range > 0 && spd > kArmMaxUsPerS * 100 / range) spd = kArmMaxUsPerS * 100 / range;
    int32_t step = (int32_t)spd * (int32_t)dt;
    int32_t diff = tgt_ - cur_;
    cur_ += diff > step ? step : (diff < -step ? -step : diff);
    if (cur_ > 0 || tgt_ > 0) zeroAt_ = now;
    else if (now - zeroAt_ >= kArmOffDelayMs) active_ = false;
  }
  int position() const { return (int)((cur_ + 500) / 1000); }   // 0..100
  bool pulsesOn() const { return active_ && !locked_ && !brownout_; }
  bool brownout() const { return brownout_; }                   // latched until reset()
  // Pulse width for the current position. minUs > maxUs is allowed and reverses the direction.
  int pulseUs(int minUs, int maxUs) const { return minUs + (int)((int64_t)(maxUs - minUs) * cur_ / 100000); }
 private:
  int32_t cur_ = 0, tgt_ = 0;
  uint32_t last_ = 0, zeroAt_ = 0;
  bool pending_ = false, active_ = false, locked_ = false, brownout_ = false;
};

}  // namespace mbot
