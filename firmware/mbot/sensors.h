#pragma once
#include <stdint.h>
#include "battery_logic.h"
namespace sensors {
void begin();
void update(uint32_t nowMs);          // every ~20 ms internally
int  lineL();                         // 0..4095 raw (12 bit)
int  lineR();
int  rawBatteryMv();                  // instantaneous, calibrated, x2 divider (blocking ~100 us)
int  lastBatteryMv();                 // unfiltered reading of the last update (~20 ms old)
extern mbot::BatteryMonitor battery;
}
