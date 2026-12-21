// Battery / external-power logic: pure, host-testable.
#pragma once
#include <stdint.h>

namespace mbot {

constexpr int kLowLockMv     = 3450;  // below: motors locked (SPEC §4)
constexpr int kLowUnlockMv   = 3600;  // hysteresis: unlock above this (cell recovers when unloaded)
constexpr int kDeepSleepMv   = 3300;  // below (for kSleepHoldMs): deep sleep
constexpr uint32_t kLowHoldMs   = 500;
constexpr uint32_t kSleepHoldMs = 2000;
// VSYS above a Li-ion cell's maximum (4.2 V) can only come from the charger / USB (see power.cpp).
constexpr int kExtPowerOnMv  = 4300;
constexpr int kExtPowerOffMv = 4250;
constexpr uint32_t kExtHoldMs = 300;

// Li-ion (NMC/NCA 18650) open-circuit-voltage table, rested cell, 25 C. Generic curve; ESTIMATE until
// the chosen cell's datasheet / a discharge test is used. Monotonic, mV ascending.
struct OcvPoint { int16_t mv; uint8_t pct; };
constexpr OcvPoint kOcv[] = {
  {3300, 0},  {3450, 3},  {3600, 8},  {3680, 15}, {3720, 25}, {3760, 35},
  {3800, 45}, {3840, 55}, {3900, 65}, {3980, 75}, {4060, 85}, {4130, 93}, {4200, 100},
};
constexpr int kOcvN = sizeof(kOcv) / sizeof(kOcv[0]);

inline int batteryPercentFromMv(int mv) {
  if (mv <= kOcv[0].mv) return 0;
  if (mv >= kOcv[kOcvN - 1].mv) return 100;
  for (int i = 1; i < kOcvN; ++i) {
    if (mv <= kOcv[i].mv) {
      int dm = kOcv[i].mv - kOcv[i - 1].mv;
      int dp = kOcv[i].pct - kOcv[i - 1].pct;
      return kOcv[i - 1].pct + (mv - kOcv[i - 1].mv) * dp / dm;
    }
  }
  return 100;
}

class BatteryMonitor {
 public:
  // Call regularly (every ~20 ms) with a calibrated Vbat reading in mV (already x2 for the divider).
  void update(uint32_t nowMs, int rawMv) {
    if (!init_) { init_ = true; filt_ = rawMv; lastMs_ = nowMs; extSince_ = lowSince_ = sleepSince_ = nowMs; }
    uint32_t dt = nowMs - lastMs_; lastMs_ = nowMs;
    if (dt > 500) dt = 500;
    // EMA, tau = 300 ms (time-based so the rate of calls does not matter)
    filt_ += (int32_t)(rawMv - filt_) * (int32_t)dt / (int32_t)(300 + dt);

    // External power (USB/charger) from VSYS level, with hysteresis + hold time.
    bool wantExt = ext_ ? (filt_ > kExtPowerOffMv) : (filt_ > kExtPowerOnMv);
    if (wantExt == ext_) extSince_ = nowMs;
    else if (nowMs - extSince_ >= kExtHoldMs) { ext_ = wantExt; extSince_ = nowMs; }

    if (ext_) {                 // VSYS is not the battery any more: no battery decisions
      low_ = false; sleepReq_ = false; lowSince_ = sleepSince_ = nowMs;
    } else {
      if (low_) { if (filt_ > kLowUnlockMv) { low_ = false; lowSince_ = nowMs; } }
      else if (filt_ < kLowLockMv) { if (nowMs - lowSince_ >= kLowHoldMs) low_ = true; }
      else lowSince_ = nowMs;
      if (filt_ < kDeepSleepMv) { if (nowMs - sleepSince_ >= kSleepHoldMs) sleepReq_ = true; }
      else sleepSince_ = nowMs;
    }
    // Reported percentage with 2 % hysteresis (extremes pass immediately).
    int mvForPct = filt_ > 4200 ? 4200 : filt_;
    int p = batteryPercentFromMv(mvForPct);
    if (pct_ < 0 || p == 0 || p == 100 || p - pct_ >= 2 || pct_ - p >= 2) pct_ = p;
  }
  int  mv() const { return filt_; }
  int  percent() const { return pct_ < 0 ? 0 : pct_; }
  bool lowLock() const { return low_; }
  bool sleepRequested() const { return sleepReq_; }
  bool externalPowerByVsys() const { return ext_; }
 private:
  bool init_ = false, ext_ = false, low_ = false, sleepReq_ = false;
  int32_t filt_ = 0; int pct_ = -1;
  uint32_t lastMs_ = 0, extSince_ = 0, lowSince_ = 0, sleepSince_ = 0;
};

}  // namespace mbot
