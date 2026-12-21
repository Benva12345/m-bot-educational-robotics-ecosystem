// M-Bot firmware configuration. Pin map is binding (SPEC.md section 3 / electronics/INTERFACE.md).
#pragma once
#include <stdint.h>

#define MBOT_FW_VERSION "0.1.0"
#define MBOT_HW_REV     "A"      // TODO(electronics): set to the real PCB revision string

#if !defined(ARDUINO_USB_CDC_ON_BOOT) || !ARDUINO_USB_CDC_ON_BOOT
#error "Build with USB CDC On Boot = Enabled: GPIO20/21 (UART0) are charger PGOOD / ultrasonic TRIG, Serial must be the native USB port."
#endif

// ---- Pins (ESP32-C3-MINI-1) -------------------------------------------------
constexpr int PIN_VBAT   = 0;   // ADC1_CH0, 100k/100k divider from VSYS
constexpr int PIN_LINE_L = 1;   // ADC1_CH1
constexpr int PIN_LINE_R = 3;   // ADC1_CH3
constexpr int PIN_US_ECHO = 4;
constexpr int PIN_US_TRIG = 21; // U0TXD: boot ROM log fires harmless pings
constexpr int PIN_AIN1 = 5, PIN_AIN2 = 6;    // motor L
constexpr int PIN_BIN1 = 7, PIN_BIN2 = 10;   // motor R
constexpr int PIN_PIEZO = 2;    // strapping, external pull-up
constexpr int PIN_RGB   = 8;    // strapping, external pull-up (WS2812B-2020)
constexpr int PIN_BUTTON = 9;   // strapping (low at reset = ROM download mode), active low
constexpr int PIN_PGOOD_N = 20; // BQ24075 PGOOD, open-drain, 10k pull-up: LOW = USB input power good (PCB rev A, DECISIONS E3)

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
constexpr uint8_t CH_AIN1 = 0, CH_AIN2 = 1, CH_BIN1 = 2, CH_BIN2 = 3, CH_PIEZO = 4;

// ---- Misc ---------------------------------------------------------------------
constexpr uint8_t  kLedMaxPercent = 40;       // WS2812 brightness cap (SPEC)
constexpr uint32_t kWdtTimeoutMs = 3000;
constexpr uint32_t kDefaultTelemetryMs = 200;
constexpr uint32_t kServiceWindowMs = 5000;   // hold button this long after boot -> factory test
constexpr uint32_t kServiceHoldMs = 2000;
constexpr uint64_t kSleepWakeUs = 30ULL * 1000000ULL;  // deep-sleep timer wake to re-check battery/USB

#define NUS_SERVICE_UUID "6E400001-B5A3-F393-E0A9-E50E24DCCA9E"
#define NUS_RX_UUID      "6E400002-B5A3-F393-E0A9-E50E24DCCA9E"
#define NUS_TX_UUID      "6E400003-B5A3-F393-E0A9-E50E24DCCA9E"
