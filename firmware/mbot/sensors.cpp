// Line sensors (ADC1) and battery voltage.
// ADC attenuation: ADC_11db is the widest range of the ESP32-C3 (nominal 0..~2.5 V, saturating above).
// Vbat is divided by 2 (<= ~2.1 V) so it is linear. The TCRT5000 AO output can swing to 3.3 V:
// raw readings saturate at 4095 above ~2.5 V; contrast is still usable (see README, open issue).
#include <Arduino.h>
#include "sensors.h"
#include "config.h"

namespace sensors {
mbot::BatteryMonitor battery;
namespace {
int lineLv = 0, lineRv = 0;
uint32_t lastMs = 0;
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
  return (int)(s / 8) * 2;
}

void update(uint32_t now) {
  if (lastMs && now - lastMs < 20) return;
  lastMs = now ? now : 1;
  // PCB rev A: 10k/33k divider (x0.767) keeps AO <= 2.53 V in the linear ADC range.
  // Rescale x43/33 so the protocol keeps reporting 0..4095 for 0..3.3 V at the sensor.
  lineLv = min(4095, avgRaw(PIN_LINE_L, 4) * 43 / 33);
  lineRv = min(4095, avgRaw(PIN_LINE_R, 4) * 43 / 33);
  battery.update(now, rawBatteryMv());
}

int lineL() { return lineLv; }
int lineR() { return lineRv; }

}  // namespace sensors
