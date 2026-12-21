#include <Arduino.h>
#include "power.h"
#include "config.h"
#include "sensors.h"
#include "motors.h"
#include "led.h"
#include "esp_sleep.h"
#include "esp_task_wdt.h"
#include "driver/usb_serial_jtag.h"

// ---------------------------------------------------------------------------------------------
// isUsbPowerPresent(): HEURISTIC, because the charger's PGOOD/CHG pins only drive LEDs (no GPIO).
//
//  (1) VSYS level. The battery divider sits on VSYS (after the power switch). With the slide switch
//      ON and USB connected, the power-path charger regulates VSYS to ~4.4 V or more, while a
//      Li-ion cell alone can never exceed 4.2 V. BatteryMonitor::externalPowerByVsys() = VSYS
//      > 4.30 V for 300 ms (released < 4.25 V). Works with a dumb wall charger.
//  (2) USB-Serial-JTAG SOF frames seen (a PC/host is connected) -> true as well, so a unit
//      plugged into a computer is also treated as "USB present".
//  Not detected: USB connected while the slide switch is OFF (the MCU is not powered then
//  anyway, so nothing can drive the motors).
//
// TODO(electronics): if a GPIO can be freed, route the charger's PGOOD there and replace this
//  function body with a digitalRead (keep the signature). Record the pin in SPEC.md section 3.
// ---------------------------------------------------------------------------------------------
bool isUsbPowerPresent() {
  return sensors::battery.externalPowerByVsys() || usb_serial_jtag_is_connected();
}

namespace power {

void startWatchdog() {
  esp_task_wdt_config_t cfg = {};
  cfg.timeout_ms = kWdtTimeoutMs;
  cfg.idle_core_mask = 0;          // only watch our loop task
  cfg.trigger_panic = true;        // reset the MCU (motor pins return to DRV8833 pull-downs = coast)
  if (esp_task_wdt_reconfigure(&cfg) != ESP_OK) esp_task_wdt_init(&cfg);
  esp_task_wdt_add(NULL);          // subscribe the Arduino loopTask
}
void feedWatchdog() { esp_task_wdt_reset(); }

void begin() {}

void deepSleep() {
  motors::coast();
  led::off();
  pinMode(PIN_PIEZO, OUTPUT); digitalWrite(PIN_PIEZO, LOW);
  esp_sleep_enable_timer_wakeup(kSleepWakeUs);
  esp_deep_sleep_start();
}

void bootBatteryGate() {
  // Single-shot, called before BLE starts. If the cell is empty and nothing is charging, go back to sleep.
  int mv = sensors::rawBatteryMv();
  if (mv > 1000 && mv < 3300) {
    if (esp_sleep_get_wakeup_cause() != ESP_SLEEP_WAKEUP_TIMER) {   // cold boot: short red warning
      led::setRaw(255, 0, 0); delay(250); led::off();
    }
    deepSleep();
  }
}

}  // namespace power
