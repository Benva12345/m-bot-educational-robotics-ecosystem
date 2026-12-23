// Battery logic (4xAA): pure, host-testable.
#pragma once
#include <stdint.h>

namespace mbot {

// PCB rev B: 4 x AA (NiMH or alkaline) in series, VBAT 3.6-6.6 V, no charger, no external-power detection here.
constexpr int kLowLockMv     = 4200;  // below (under load): motors locked = 1.05 V/cell
constexpr int kLowUnlockMv   = 4400;  // hysteresis: unlock above this (cells recover when unloaded)
constexpr int kDeepSleepMv   = 4000;  // below (for kSleepHoldMs): deep sleep = 1.00 V/cell
constexpr uint32_t kLowHoldMs   = 500;
constexpr uint32_t kSleepHoldMs = 2000;

enum Chem : uint8_t { CHEM_NIMH = 0, CHEM_ALK = 1 };

// 4-cell pack voltage -> percent. Generic discharge curves (ESTIMATE, loaded ~0.2C; replace with a measured
// curve of the cells actually shipped). mV ascending, monotonic.
struct OcvPoint { int16_t mv; uint8_t pct; };
// NiMH: 1.00..1.35 V/cell, flat around 1.2 V/cell.
constexpr OcvPoint kNimh[] = {
  {4000, 0},  {4200, 5},  {4400, 10}, {4600, 20}, {4720, 30}, {4800, 40},
  {4880, 50}, {4920, 60}, {5000, 70}, {5080, 80}, {5200, 90}, {5400, 100},
};
// Alkaline: ~1.6 V/cell fresh down to 1.0 V/cell.
constexpr OcvPoint kAlk[] = {
  {4000, 0},  {4200, 5},  {4400, 12}, {4800, 25}, {5200, 40}, {5600, 60}, {6000, 80}, {6400, 100},
};

inline int batteryPercentFromTable(const OcvPoint* t, int n, int mv) {
  if (mv <= t[0].mv) return 0;
  if (mv >= t[n - 1].mv) return 100;
  for (int i = 1; i < n; ++i) {
    if (mv <= t[i].mv) {
      int dm = t[i].mv - t[i - 1].mv;
      int dp = t[i].pct - t[i - 1].pct;
      return t[i - 1].pct + (mv - t[i - 1].mv) * dp / dm;
    }
  }
  return 100;
}
// Never above 100 (fresh alkaline reads above the NiMH full point and is clamped).
inline int batteryPercentFromMv(int mv, Chem chem = CHEM_NIMH) {
  return chem == CHEM_ALK ? batteryPercentFromTable(kAlk, sizeof(kAlk) / sizeof(kAlk[0]), mv)
                          : batteryPercentFromTable(kNimh, sizeof(kNimh) / sizeof(kNimh[0]), mv);
}

class BatteryMonitor {
 public:
  // Call regularly (every ~20 ms) with a calibrated Vbat reading in mV (already scaled by the 139/39 divider).
  void update(uint32_t nowMs, int rawMv) {
    if (!init_) { init_ = true; filt_ = rawMv; lastMs_ = nowMs; lowSince_ = sleepSince_ = nowMs; }
    uint32_t dt = nowMs - lastMs_; lastMs_ = nowMs;
    if (dt > 500) dt = 500;
    // EMA, tau = 300 ms (time-based so the rate of calls does not matter)
    filt_ += (int32_t)(rawMv - filt_) * (int32_t)dt / (int32_t)(300 + dt);

    if (low_) { if (filt_ > kLowUnlockMv) { low_ = false; lowSince_ = nowMs; } }
    else if (filt_ < kLowLockMv) { if (nowMs - lowSince_ >= kLowHoldMs) low_ = true; }
    else lowSince_ = nowMs;
    if (filt_ < kDeepSleepMv) { if (nowMs - sleepSince_ >= kSleepHoldMs) sleepReq_ = true; }
    else sleepSince_ = nowMs;
    // Reported percentage with 2 % hysteresis (extremes pass immediately).
    int p = batteryPercentFromMv(filt_, chem_);
    if (pct_ < 0 || p == 0 || p == 100 || p - pct_ >= 2 || pct_ - p >= 2) pct_ = p;
  }
  int  mv() const { return filt_; }
  int  percent() const { return pct_ < 0 ? 0 : pct_; }
  bool lowLock() const { return low_; }
  bool sleepRequested() const { return sleepReq_; }
  void setChem(Chem c) { if (c != chem_) { chem_ = c; pct_ = -1; } }
  Chem chem() const { return chem_; }
 private:
  bool init_ = false, low_ = false, sleepReq_ = false; Chem chem_ = CHEM_NIMH;
  int32_t filt_ = 0; int pct_ = -1;
  uint32_t lastMs_ = 0, lowSince_ = 0, sleepSince_ = 0;
};

}  // namespace mbot
