#pragma once
#include <stdint.h>

// True while USB / charger power is present. Motors are locked while true (SPEC §1, §4 flag 1).
bool isUsbPowerPresent();

namespace power {
void begin();                       // call after sensors::begin()
void bootBatteryGate();             // deep-sleep immediately if the cell is empty and no USB (call early in setup)
[[noreturn]] void deepSleep();      // motors coast, LED off, timer wake every 30 s
void feedWatchdog();
void startWatchdog();
}
