// Main application: wires modules together, executes protocol commands. Single cooperative loop.
#include <Arduino.h>
#include <esp_mac.h>
#include "app.h"
#include "config.h"
#include "protocol.h"
#include "motion_logic.h"
#include "settings.h"
#include "motors.h"
#include "ultrasonic.h"
#include "sensors.h"
#include "led.h"
#include "piezo.h"
#include "button.h"
#include "power.h"
#include "ble_link.h"
#include "factory_test.h"
#include "arm.h"
#include "arm_logic.h"

namespace {
using namespace mbot;

char hwId[13];            // 12 hex upper, = BLE public address
char advName[16];         // M-Bot-XXXX
MotionSupervisor motion;
ObstacleGate gate;
LineAssembler assembler;
uint32_t telemetryMs = kDefaultTelemetryMs, lastTelemetry = 0;
uint32_t lastLockErr = 0;
bool lockedNow = false;
uint32_t bootMs = 0;

void reply(const char* fmt, ...) __attribute__((format(printf, 1, 2)));
void reply(const char* fmt, ...) {
  char b[mbot::kMaxLine + 1];
  va_list ap; va_start(ap, fmt); vsnprintf(b, sizeof b, fmt, ap); va_end(ap);
  ble::send(b);
}

bool locked(int* errCode = nullptr) {
  if (isUsbPowerPresent()) { if (errCode) *errCode = ERR_LOCKED; return true; }
  if (sensors::battery.lowLock()) { if (errCode) *errCode = ERR_LOW_BATT; return true; }
  return false;
}
void replyLocked(int code, bool rateLimit) {
  uint32_t now = millis();
  if (rateLimit && now - lastLockErr < 1000) return;
  lastLockErr = now;
  reply("E %d %s", code, code == ERR_LOCKED ? "usb" : "battery");
}

uint8_t flags() {
  uint8_t f = 0;
  if (isUsbPowerPresent()) f |= 1;
  if (sensors::battery.lowLock()) f |= 2;
  if (lockedNow) f |= 4;
  if (g_cfg.safestop && gate.blocked()) f |= 8;
  if (button::pressed()) f |= 16;
  if (arm::enabled()) f |= 32;
  return f;
}

void chirp() { static const piezo::Note n[] = {{1500, 70}, {0, 40}, {2200, 90}}; piezo::play(n, 3); }

void execute(const Command& c, uint32_t now) {
  int code = 0;
  switch (c.type) {
    case CmdType::Ping: reply("OK P"); break;
    case CmdType::Info: reply("I %s %s %s %s", hwId, MBOT_FW_VERSION, MBOT_HW_REV, g_cfg.name); break;
    case CmdType::Motor:
      if (locked(&code)) { replyLocked(code, true); motion.stop(); break; }
      motion.manual((int)c.a, (int)c.b, now);       // no ack: streamed at ~10 Hz
      break;
    case CmdType::Go:
      if (locked(&code)) { replyLocked(code, false); break; }
      motion.timed((int)c.a, (int)c.b, (uint32_t)c.c, now);   // "OK G" is sent on completion
      break;
    case CmdType::Stop: motion.stop(); motors::stopNow(); reply("OK S"); break;
    case CmdType::Beep: piezo::beep((uint16_t)c.a, (uint16_t)c.b); reply("OK B"); break;
    case CmdType::Led:  led::setUser((uint8_t)c.a, (uint8_t)c.b, (uint8_t)c.c); reply("OK L"); break;
    case CmdType::Telemetry: telemetryMs = (uint32_t)c.a; reply("OK T"); break;
    case CmdType::Config: settings::apply(c); arm::setEnabled(g_cfg.arm); reply("OK C"); break;
    case CmdType::Arm:
      code = armCommandError(arm::enabled(), sensors::battery.lowLock(), arm::brownout(), isUsbPowerPresent());
      if (code) { reply("E %d %s", code, code == ERR_ARM ? "arm" : code == ERR_LOCKED ? "usb" : "battery"); break; }
      arm::command((int)c.a); reply("OK A");     // moves once both motor commands are <= 30 %
      break;
    case CmdType::Identify: led::identify(now); { static const piezo::Note n[] = {{1800, 80}, {0, 60}, {1800, 80}, {0, 60}, {2400, 120}}; piezo::play(n, 5); } reply("OK W"); break;
  }
}

void handleLine(const char* line, uint32_t now) {
  Command c; char info[16] = {0};
  Parse p = parseCommand(line, c, info, sizeof info);
  switch (p) {
    case Parse::Empty: break;
    case Parse::Ok: execute(c, now); break;
    case Parse::Unknown: reply("E 1 %s", info); break;
    case Parse::BadArgs: reply("E 2 %s", info); break;
  }
}

void sendTelemetry() {
  char b[mbot::kMaxLine + 1];
  formatTelemetry(b, sizeof b, ultra::distanceMm(), sensors::lineL(), sensors::lineR(),
                  sensors::battery.mv(), sensors::battery.percent(), flags(), arm::position());
  ble::sendTelemetry(b);
}
}  // namespace

namespace app {

void setup() {
  pinMode(PIN_SERVO, OUTPUT); digitalWrite(PIN_SERVO, LOW);   // very first: no garbage pulses to the arm servo
  Serial.begin(115200);
  Serial.setTxTimeoutMs(0);                 // never block the control loop on a missing USB host
  bootMs = millis();

  motors::begin();                          // outputs low first: motors off
  sensors::begin();
  power::begin();

  uint8_t mac[6];
  esp_read_mac(mac, ESP_MAC_BT);            // = BLE public address (what Android shows)
  snprintf(hwId, sizeof hwId, "%02X%02X%02X%02X%02X%02X", mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);
  snprintf(advName, sizeof advName, "M-Bot-%02X%02X", mac[4], mac[5]);
  settings::begin(advName);
  led::begin(!g_cfg.arm);                   // before the battery gate, which blinks a warning
  arm::setEnabled(g_cfg.arm);

  power::bootBatteryGate();                 // flat batteries -> straight back to deep sleep
  piezo::begin();
  button::begin();
  ultra::begin();

  ble::begin(advName);
  chirp();
  power::startWatchdog();
  Serial.printf("M-Bot fw %s hw %s id %s\n", MBOT_FW_VERSION, MBOT_HW_REV, hwId);
}

void loop() {
  uint32_t now = millis();
  power::feedWatchdog();

  sensors::update(now);
  ultra::update();
  if (button::update(now) && ble::connected()) reply("K %d", button::pressed() ? 1 : 0);

  // Service window: hold button 2 s within 5 s of boot -> factory test (never returns).
  if (now - bootMs < kServiceWindowMs && button::heldMs(now) >= kServiceHoldMs) {
    motion.stop(); motors::stopNow();
    factory::run();
  }

  motors::setCarrying(arm::position() > kCarryArmPos);   // load in the claw: gentle accel/brake

  // Connection events
  if (ble::takeDisconnectEvent()) { motion.stop(); motors::stop(); arm::hold(); assembler.reset(); }
  ble::takeConnectEvent();

  // Incoming bytes -> lines -> commands
  uint8_t b; int budget = 256;
  while (budget-- > 0 && ble::readByte(b)) {
    switch (assembler.feed(b)) {
      case LineAssembler::Line: handleLine(assembler.line(), now); break;
      case LineAssembler::Overflow: reply("E 2 line"); break;
      default: break;
    }
  }

  // Lockout (USB power or low battery)
  bool wasLocked = lockedNow;
  lockedNow = locked();
  if (lockedNow && !wasLocked) { motion.stop(); motors::stopNow(); }
  motors::setLocked(lockedNow);

  // Motion supervision: deadman + timed moves + safestop, then ramped PWM
  MotionSupervisor::Out o = motion.update(now);
  if (o.deadmanTripped) motors::stop();
  if (o.timedDone) { motors::stop(); reply("OK G"); }
  gate.update(ultra::distanceMm(), now, ObstacleGate::engageMm(arm::position()));
  int l = o.l, r = o.r;
  if (g_cfg.safestop) gate.filter(l, r);
  motors::setTarget(l, r);
  motors::update(now);
  arm::update(now, l, r, lockedNow);             // pauses while |l| or |r| > 30 %, no pulses while locked

  // Feedback
  led::Status st{ble::connected(), isUsbPowerPresent(), sensors::battery.lowLock()};
  led::update(now, st);
  piezo::update(now);

  // Telemetry
  if (telemetryMs && ble::connected() && now - lastTelemetry >= telemetryMs) { lastTelemetry = now; sendTelemetry(); }
  ble::pump();

  // Battery protection: deep sleep when the cell is nearly empty (the cell's PCM is the last resort)
  // Rev B: switch OFF + USB = logic powered from VBUS via the diode-OR, VBAT_SENSE ~0 V. That is not a
  // flat battery: never sleep while a USB host is connected or while no battery voltage is seen (< 1 V).
  if (sensors::battery.sleepRequested() && !isUsbPowerPresent() && sensors::rawBatteryMv() > 1000) {
    motors::stopNow(); power::deepSleep();
  }

  vTaskDelay(1);    // yield 1 tick (1 ms) to the idle task / BLE host; not a blocking delay of the control path
}

}  // namespace app
