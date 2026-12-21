#include <Arduino.h>
#include "ultrasonic.h"
#include "config.h"
#include "motion_logic.h"
#include "esp_timer.h"

namespace {
constexpr uint32_t kPeriodUs  = 60000;   // >= 60 ms between pings (datasheet advice)
constexpr uint32_t kTimeoutUs = 25000;   // 25 ms ~ 4.3 m round trip
constexpr uint32_t kMaxEchoUs = 11660;   // 2000 mm
constexpr uint32_t kMinEchoUs = 117;     // 20 mm blind zone

volatile int64_t tRise = 0, tFall = 0;
volatile bool gotRise = false, gotFall = false;
enum { IDLE, WAIT } state = IDLE;
int64_t trigAt = 0, lastTrig = 0;
int hist[3] = {0, 0, 0};
int histN = 0;
int filtered = 0;

void IRAM_ATTR onEcho() {
  int64_t t = esp_timer_get_time();
  if (gpio_get_level((gpio_num_t)PIN_US_ECHO)) { tRise = t; gotRise = true; }
  else if (gotRise) { tFall = t; gotFall = true; }
}

void push(int mm) {
  hist[histN++ % 3] = mm;
  if (histN < 3) { filtered = mm; return; }
  filtered = mbot::median3(hist[0], hist[1], hist[2]);
}
}  // namespace

namespace ultra {

void begin() {
  pinMode(PIN_US_TRIG, OUTPUT);
  digitalWrite(PIN_US_TRIG, LOW);
  pinMode(PIN_US_ECHO, INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_US_ECHO), onEcho, CHANGE);
}

void update() {
  int64_t now = esp_timer_get_time();
  if (state == IDLE) {
    if (now - lastTrig < kPeriodUs) return;
    gotRise = gotFall = false;
    digitalWrite(PIN_US_TRIG, HIGH);
    delayMicroseconds(10);                 // datasheet minimum trigger pulse; the only busy-wait
    digitalWrite(PIN_US_TRIG, LOW);
    trigAt = lastTrig = now;
    state = WAIT;
    return;
  }
  if (gotFall) {
    uint32_t w = (uint32_t)(tFall - tRise);
    int mm = 0;
    if (w >= kMinEchoUs && w <= kMaxEchoUs) mm = (int)((w * 1715UL) / 10000UL);   // 343 m/s @ 20 C
    push(mm);
    state = IDLE;
  } else if (now - trigAt > (int64_t)kTimeoutUs) {
    push(0);
    state = IDLE;
  }
}

int distanceMm() { return filtered; }

}  // namespace ultra
