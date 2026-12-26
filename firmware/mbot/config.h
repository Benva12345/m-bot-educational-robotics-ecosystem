// M-Bot firmware configuration. Pin map is binding (SPEC.md section 3 / electronics/INTERFACE.md).
#pragma once
#include <stdint.h>

#define MBOT_FW_VERSION "0.3.0"
#define MBOT_HW_REV     "B"      // PCB rev B: 4xAA, no charger, two discrete LEDs

#if !defined(ARDUINO_USB_CDC_ON_BOOT) || !ARDUINO_USB_CDC_ON_BOOT
#error "Build with USB CDC On Boot = Enabled: GPIO20/21 (UART0) are the red LED / ultrasonic TRIG, Serial must be the native USB port."
#endif

// ---- Pins (ESP32-C3-MINI-1) -------------------------------------------------
constexpr int PIN_VBAT   = 0;   // ADC1_CH0, 100k/39k divider from VBAT (4xAA): Vbat = Vadc x 139/39
constexpr int PIN_LINE_L = 1;   // ADC1_CH1
constexpr int PIN_LINE_R = 3;   // ADC1_CH3
constexpr int PIN_US_ECHO = 4;
constexpr int PIN_US_TRIG = 21; // U0TXD: boot ROM log fires harmless pings
constexpr int PIN_AIN1 = 5, PIN_AIN2 = 6;    // motor L
constexpr int PIN_BIN1 = 7, PIN_BIN2 = 10;   // motor R
constexpr int PIN_PIEZO = 2;    // strapping, external pull-up
constexpr int PIN_LED_G = 8;    // GREEN LED, ACTIVE LOW (strapping pin, external pull-up keeps it off at boot)
constexpr int PIN_BUTTON = 9;   // strapping (low at reset = ROM download mode), active low
constexpr int PIN_LED_R = 20;   // RED LED, ACTIVE HIGH (U0RXD, unused as UART)
constexpr int PIN_SERVO = PIN_LED_R;  // arm servo signal shares the pin when `C arm 1` (rev B2: R28 -> J8 pin 3)

// ---- Motors -------------------------------------------------------------------
constexpr uint32_t kPwmHz = 20000;       // above hearing range
constexpr uint8_t  kPwmBits = 10;        // 20 kHz x 1024 steps = 20.5 MHz timer clock, fits 80 MHz APB
constexpr int      kPwmFull = 1 << kPwmBits;   // duty == 2^bits => constant level (IDF LEDC)
constexpr bool     kInvertL = false;     // flip if a motor is wired the other way round
constexpr bool     kInvertR = false;
// DRV8833 decay: 1 = slow decay (IN1 held high, IN2 PWM'd inverted): torque is linear in duty and
// low-speed control is good; the motor is shorted (braked) during PWM-off. 0 = fast decay (coast).
#define MBOT_SLOW_DECAY 1
constexpr int kRampUpPerMs   = 3;        // permille/ms: 0 -> 100 % in ~330 ms (inrush limit)
constexpr int kRampDownPerMs = 10;       // 100 % -> 0 in 100 ms

// ---- LEDC channel allocation (C3 has 6 channels, 4 timers) ------------------
// Only ONE PWM pin per motor is driven at a time (the other input is static), so a motor needs one LEDC channel;
// the PWM function is moved between IN1/IN2 on direction change (always passes through zero). all 6 channels used with the arm.
constexpr uint8_t CH_MOTL = 0, CH_MOTR = 1, CH_PIEZO = 2, CH_LED_G = 3, CH_LED_R = 4, CH_SERVO = 5;
// 4 timers: motors, piezo, LEDs, servo (distinct frequency/resolution, assigned by the core).
constexpr uint32_t kServoHz = 50; constexpr uint8_t kServoBits = 14;
constexpr uint32_t kLedPwmHz = 1000; constexpr uint8_t kLedPwmBits = 8;

// ---- Misc ---------------------------------------------------------------------
constexpr uint8_t  kLedMaxPercent = 40;       // LED brightness cap (SPEC)
constexpr uint32_t kWdtTimeoutMs = 3000;
constexpr uint32_t kDefaultTelemetryMs = 200;
constexpr uint32_t kServiceWindowMs = 5000;   // hold button this long after boot -> factory test
constexpr uint32_t kServiceHoldMs = 2000;
constexpr uint64_t kSleepWakeUs = 30ULL * 1000000ULL;  // deep-sleep timer wake to re-check battery/USB

#define NUS_SERVICE_UUID "6E400001-B5A3-F393-E0A9-E50E24DCCA9E"
#define NUS_RX_UUID      "6E400002-B5A3-F393-E0A9-E50E24DCCA9E"
#define NUS_TX_UUID      "6E400003-B5A3-F393-E0A9-E50E24DCCA9E"
