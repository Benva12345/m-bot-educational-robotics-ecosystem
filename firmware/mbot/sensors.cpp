// Line sensors (ADC1) and battery voltage.
// ADC attenuation: ADC_11db is the widest range of the ESP32-C3 (nominal 0..~2.5 V, saturating above).
// Rev B: Vbat (3.6-6.6 V) is divided 100k/39k (<= 1.85 V at the pin, inside the linear range).
#include <Arduino.h>
#include "sensors.h"
#include "config.h"
#include "settings.h"

namespace sensors {
mbot::BatteryMonitor battery;
namespace {
int lineLv = 0, lineRv = 0;
uint32_t lastMs = 0;
int rawMv = 0;
int avgRaw(int pin, int n) { long s = 0; for (int i = 0; i < n; ++i) s += analogRead(pin); return (int)(s / n); }
}

void begin() {
  analogReadResolution(12);
  analogSetPinAttenuation(PIN_VBAT, ADC_11db);
  analogSetPinAttenuation(PIN_LINE_L, ADC_11db);
  analogSetPinAttenuation(PIN_LINE_R, ADC_11db);
}

int rawBatteryMv() {
  long s = 0;
  for (int i = 0; i < 8; ++i) s += analogReadMilliVolts(PIN_VBAT);   // eFuse-calibrated by the core
  return (int)((s / 8) * 139 / 39);   // 100k/39k divider
}

void update(uint32_t now) {
  if (lastMs && now - lastMs < 20) return;
  lastMs = now ? now : 1;
  // PCB rev A/B: 10k/33k divider (x0.767) keeps AO <= 2.53 V in the linear ADC range.
  // Rescale x43/33 so the protocol keeps reporting 0..4095 for 0..3.3 V at the sensor.
  lineLv = min(4095, avgRaw(PIN_LINE_L, 4) * 43 / 33);
  lineRv = min(4095, avgRaw(PIN_LINE_R, 4) * 43 / 33);
  battery.setChem(g_cfg.chem ? mbot::CHEM_ALK : mbot::CHEM_NIMH);
  rawMv = rawBatteryMv();
  battery.update(now, rawMv);
}

int lastBatteryMv() { return rawMv; }
int lineL() { return lineLv; }
int lineR() { return lineRv; }

}  // namespace sensors
