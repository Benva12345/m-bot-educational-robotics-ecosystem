// Motion logic: pure, host-testable (deadman, timed moves, speed scaling, ramp, obstacle gate, filters).
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace mbot {

constexpr uint32_t kDeadmanMs = 600;

// Maps a commanded power (-100..100 %) to signed PWM duty in permille (-1000..1000):
//   duty = power * maxspd/100 * (100+trim)/100.   trim > 0 speeds that side up, < 0 slows it.
inline int scaleSpeed(int power, int trimPct, int maxspdPct) {
  long v = (long)power * maxspdPct * (100 + trimPct) / 1000;
  if (v > 1000) v = 1000;
  if (v < -1000) v = -1000;
  return (int)v;
}

// Motor voltage protection: TT motors are rated 3-6 V but 4 fresh alkaline AA give ~6.4 V.
// Duty limit (permille) = min(1000, 6.0 V / VBAT). Use the filtered VBAT. Applied on top of trim/maxspd.
constexpr int kMotorMaxMv = 6000;
inline int vbatDutyLimitPermille(int vbatMv) {
  if (vbatMv <= kMotorMaxMv) return 1000;
  return (int)(1000L * kMotorMaxMv / vbatMv);
}

inline int iabs(int v) { return v < 0 ? -v : v; }

// Slew-rate limiter. Rates are permille per millisecond. Reversal first decelerates through zero.
inline int rampStep(int cur, int target, uint32_t dtMs, int upPerMs, int downPerMs) {
  int goal = target;
  if ((cur > 0 && target < 0) || (cur < 0 && target > 0)) goal = 0;
  int rate = (iabs(goal) > iabs(cur)) ? upPerMs : downPerMs;
  long step = (long)rate * (long)dtMs;
  long diff = (long)goal - cur;
  if (diff > step) return cur + (int)step;
  if (diff < -step) return cur - (int)step;
  return goal;
}

// Carrying (arm_pos > 10): a 0 -> 100 % duty change, accelerating or braking, takes >= 0.6 s, because with a
// 40 g load the caster lifts above 0.12 g. 5 permille per 3 ms = 1000 permille in 600 ms.
constexpr int kCarryArmPos = 10;             // armPos -1 (disabled) is never carrying
constexpr uint32_t kCarryTickMs = 3;
constexpr int kCarryStep = 5;                // permille per tick
// Whole ramp ticks in `dtMs`; the remainder is kept in `accMs`.
inline uint32_t carryTicks(uint32_t& accMs, uint32_t dtMs) {
  accMs += dtMs;
  uint32_t n = accMs / kCarryTickMs;
  accMs %= kCarryTickMs;
  return n;
}

// Owns "what should the motors be doing" (in -100..100 %): manual (deadman) and timed (G) modes.
class MotionSupervisor {
 public:
  enum Mode : uint8_t { Idle, Manual, Timed };
  struct Out { int l, r; bool timedDone; bool deadmanTripped; };

  void manual(int l, int r, uint32_t now) { mode_ = Manual; l_ = l; r_ = r; stamp_ = now; }
  void timed(int l, int r, uint32_t ms, uint32_t now) {
    if (ms == 0) { stop(); pendingDone_ = true; return; }
    mode_ = Timed; l_ = l; r_ = r; stamp_ = now; dur_ = ms;
  }
  void stop() { mode_ = Idle; l_ = r_ = 0; }
  Mode mode() const { return mode_; }

  Out update(uint32_t now) {
    Out o{0, 0, false, false};
    if (pendingDone_) { pendingDone_ = false; o.timedDone = true; }
    switch (mode_) {
      case Idle: break;
      case Manual:
        if ((uint32_t)(now - stamp_) >= kDeadmanMs) { o.deadmanTripped = true; stop(); }
        break;
      case Timed:
        if ((uint32_t)(now - stamp_) >= dur_) { o.timedDone = true; stop(); }
        break;
    }
    o.l = l_; o.r = r_;
    return o;
  }
 private:
  Mode mode_ = Idle; int l_ = 0, r_ = 0; uint32_t stamp_ = 0, dur_ = 0; bool pendingDone_ = false;
};

// Safestop: blocks net-forward motion when an obstacle is closer than 80 mm (release at 100 mm).
// With the servo arm enabled and down (pos <= 5) the distance is 40 mm (release 60): the claw is clear of the
// sonar cone, but the object being approached sits 30-35 mm in front of the eyes.
// A "no echo" (0) reading releases the block only after kClearHoldMs, because the HC-SR04
// returns nothing when the object is inside its ~20 mm blind zone.
class ObstacleGate {
 public:
  static constexpr int kEngageMm = 80, kArmDownEngageMm = 40, kHysteresisMm = 20;
  static constexpr int kArmDownPos = 5;
  // armPos: -1 = arm disabled.
  static int engageMm(int armPos) { return armPos >= 0 && armPos <= kArmDownPos ? kArmDownEngageMm : kEngageMm; }
  static constexpr uint32_t kClearHoldMs = 500;
  void update(int distMm, uint32_t now, int engage = kEngageMm) {
    if (distMm > 0) {
      zeroSince_ = now; zeroRun_ = false;
      if (!blocked_ && distMm < engage) blocked_ = true;
      else if (blocked_ && distMm >= engage + kHysteresisMm) blocked_ = false;
    } else if (blocked_) {
      if (!zeroRun_) { zeroRun_ = true; zeroSince_ = now; }
      else if (now - zeroSince_ >= kClearHoldMs) blocked_ = false;
    }
  }
  bool blocked() const { return blocked_; }
  // Applies the gate to a command (percent). Net-forward (l+r > 0) is stopped; reverse and
  // pure rotation (l+r <= 0) stay allowed.
  void filter(int& l, int& r) const { if (blocked_ && (l + r) > 0) { l = 0; r = 0; } }
 private:
  bool blocked_ = false, zeroRun_ = false; uint32_t zeroSince_ = 0;
};

inline int median3(int a, int b, int c) {
  if (a > b) { int t = a; a = b; b = t; }
  if (b > c) { b = c; }
  return a > b ? a : b;
}

// Single-producer / single-consumer byte ring (BLE host task -> main loop). N must be a power of 2.
template <size_t N>
class SpscRing {
 public:
  bool push(uint8_t b) {
    uint32_t h = head_, n = (h + 1) & (N - 1);
    if (n == tail_) return false;
    buf_[h] = b; __sync_synchronize(); head_ = n; return true;
  }
  bool pop(uint8_t& b) {
    uint32_t t = tail_;
    if (t == head_) return false;
    b = buf_[t]; __sync_synchronize(); tail_ = (t + 1) & (N - 1); return true;
  }
  void clear() { tail_ = head_; }
 private:
  uint8_t buf_[N];
  volatile uint32_t head_ = 0, tail_ = 0;
};

}  // namespace mbot
