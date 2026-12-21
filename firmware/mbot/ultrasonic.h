#pragma once
#include <stdint.h>
namespace ultra {
void begin();
void update();          // non-blocking state machine (only blocking part: 10 us trigger pulse)
int  distanceMm();      // median of last 3; 0 = no echo / out of range (> 2000 mm)
}
