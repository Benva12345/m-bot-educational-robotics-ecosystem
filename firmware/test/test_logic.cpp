// Host-side unit tests for the pure logic headers. Build: see Makefile (g++ -std=c++17).
#include <cstdio>
#include <cstring>
#include "../mbot/protocol.h"
#include "../mbot/battery_logic.h"
#include "../mbot/motion_logic.h"
#include "../mbot/arm_logic.h"
using namespace mbot;

static int fails = 0, checks = 0;
#define CHECK(c) do { ++checks; if (!(c)) { ++fails; printf("FAIL %s:%d  %s\n", __FILE__, __LINE__, #c); } } while (0)

static Parse P(const char* l, Command& c, char* info = nullptr) { static char tmp[16]; return parseCommand(l, c, info ? info : tmp, 16); }

static void test_parser() {
  Command c; char info[16];
  CHECK(P("P", c) == Parse::Ok && c.type == CmdType::Ping);
  CHECK(P("I", c) == Parse::Ok && c.type == CmdType::Info);
  CHECK(P("S\r", c) == Parse::Ok && c.type == CmdType::Stop);
  CHECK(P("W", c) == Parse::Ok && c.type == CmdType::Identify);
  CHECK(P("M 50 -50", c) == Parse::Ok && c.type == CmdType::Motor && c.a == 50 && c.b == -50);
  CHECK(P("M  100   -100  ", c) == Parse::Ok && c.a == 100 && c.b == -100);
  CHECK(P("M 101 0", c) == Parse::BadArgs);
  CHECK(P("M 0 -101", c) == Parse::BadArgs);
  CHECK(P("M 5", c) == Parse::BadArgs);
  CHECK(P("M 5 5 5", c) == Parse::BadArgs);
  CHECK(P("M a b", c) == Parse::BadArgs);
  CHECK(P("M 5x 5", c) == Parse::BadArgs);
  CHECK(P("M - 5", c) == Parse::BadArgs);
  CHECK(P("M 99999999999 0", c) == Parse::BadArgs);
  CHECK(P("G 60 60 1500", c) == Parse::Ok && c.type == CmdType::Go && c.c == 1500);
  CHECK(P("G 60 60 10000", c) == Parse::Ok);
  CHECK(P("G 60 60 10001", c) == Parse::BadArgs);
  CHECK(P("G 60 60 -1", c) == Parse::BadArgs);
  CHECK(P("G 60 60", c) == Parse::BadArgs);
  CHECK(P("B 100 2000", c) == Parse::Ok && c.a == 100 && c.b == 2000);
  CHECK(P("B 5000 1", c) == Parse::Ok);
  CHECK(P("B 99 100", c) == Parse::BadArgs);
  CHECK(P("B 5001 100", c) == Parse::BadArgs);
  CHECK(P("B 1000 2001", c) == Parse::BadArgs);
  CHECK(P("L 255 0 128", c) == Parse::Ok && c.a == 255 && c.c == 128);
  CHECK(P("L 256 0 0", c) == Parse::BadArgs);
  CHECK(P("L 0 0 -1", c) == Parse::BadArgs);
  CHECK(P("T 0", c) == Parse::Ok && c.a == 0);
  CHECK(P("T 50", c) == Parse::Ok);
  CHECK(P("T 2000", c) == Parse::Ok);
  CHECK(P("T 49", c) == Parse::BadArgs);
  CHECK(P("T 2001", c) == Parse::BadArgs);
  CHECK(P("T 100 1", c) == Parse::BadArgs);
  CHECK(P("C trimL -20", c) == Parse::Ok && c.key == CfgKey::TrimL && c.a == -20);
  CHECK(P("C trimR 20", c) == Parse::Ok && c.key == CfgKey::TrimR && c.a == 20);
  CHECK(P("C trimR 21", c) == Parse::BadArgs);
  CHECK(P("C maxspd 20", c) == Parse::Ok && c.key == CfgKey::MaxSpd);
  CHECK(P("C maxspd 19", c) == Parse::BadArgs);
  CHECK(P("C maxspd 101", c) == Parse::BadArgs);
  CHECK(P("C safestop 1", c) == Parse::Ok && c.key == CfgKey::SafeStop && c.a == 1);
  CHECK(P("C safestop 2", c) == Parse::BadArgs);
  CHECK(P("C chem nimh", c) == Parse::Ok && c.key == CfgKey::Chem && c.a == 0);
  CHECK(P("C chem alk", c) == Parse::Ok && c.key == CfgKey::Chem && c.a == 1);
  CHECK(P("C chem lipo", c) == Parse::BadArgs);
  CHECK(P("C chem 1", c) == Parse::BadArgs);
  CHECK(P("C name Tractor1", c) == Parse::Ok && c.key == CfgKey::Name && !strcmp(c.name, "Tractor1"));
  CHECK(P("C name 123456789012", c) == Parse::Ok);       // 12 chars
  CHECK(P("C name 1234567890123", c) == Parse::BadArgs); // 13 chars
  CHECK(P("C name", c) == Parse::BadArgs);
  CHECK(P("C bogus 1", c) == Parse::BadArgs);
  CHECK(P("X 1 2", c, info) == Parse::Unknown && !strcmp(info, "X"));
  CHECK(P("MOVE 1 2", c, info) == Parse::Unknown && !strcmp(info, "MOVE"));
  CHECK(P("m 1 2", c) == Parse::Unknown);               // case-sensitive
  CHECK(P("P extra", c) == Parse::BadArgs);
  CHECK(P("", c) == Parse::Empty);
  CHECK(P("   ", c) == Parse::Empty);
  CHECK(P("\r", c) == Parse::Empty);
  P("A B C D E F G H", c);                                // must not crash
  CHECK(P("M 1 2 3 4 5 6 7 8", c) == Parse::BadArgs);
}

static void test_assembler() {
  LineAssembler a; const char* in = "P\nM 1 2\r\nS";
  int lines = 0; char got[3][16] = {};
  for (const char* p = in; *p; ++p) if (a.feed((uint8_t)*p) == LineAssembler::Line) strcpy(got[lines++], a.line());
  CHECK(lines == 2 && !strcmp(got[0], "P") && !strcmp(got[1], "M 1 2"));
  CHECK(a.feed('\n') == LineAssembler::Line && !strcmp(a.line(), "S"));   // split across chunks
  // exactly 100 bytes ok, 101 overflow, recovers afterwards
  for (int i = 0; i < 100; ++i) a.feed('A');
  CHECK(a.feed('\n') == LineAssembler::Line && strlen(a.line()) == 100);
  for (int i = 0; i < 101; ++i) a.feed('A');
  CHECK(a.feed('\n') == LineAssembler::Overflow);
  a.feed('P'); CHECK(a.feed('\n') == LineAssembler::Line && !strcmp(a.line(), "P"));
}

static void test_battery() {
  // NiMH table (4 cells): 1.0..1.35 V/cell, flat near 1.2 V/cell
  CHECK(batteryPercentFromMv(5400) == 100);
  CHECK(batteryPercentFromMv(6600) == 100);            // fresh alkaline on the NiMH table is clamped
  CHECK(batteryPercentFromMv(4000) == 0);
  CHECK(batteryPercentFromMv(3600) == 0);
  CHECK(batteryPercentFromMv(4200) == 5);
  CHECK(batteryPercentFromMv(4800) == 40);
  CHECK(batteryPercentFromMv(4860) == 47);             // interpolation: 40 + 60/80*10 = 47
  CHECK(batteryPercentFromMv(4880) - batteryPercentFromMv(4800) == 10);   // flat plateau: 10 % per 80 mV
  int prev = -1; bool mono = true;
  for (int mv = 3500; mv <= 7000; ++mv) {
    int p = batteryPercentFromMv(mv); int q = batteryPercentFromMv(mv, CHEM_ALK);
    if (p < prev || p > 100 || q > 100) mono = false;
    prev = p;
  }
  CHECK(mono);
  prev = -1; mono = true;
  for (int mv = 3500; mv <= 7000; ++mv) { int q = batteryPercentFromMv(mv, CHEM_ALK); if (q < prev) mono = false; prev = q; }
  CHECK(mono);
  // Alkaline table
  CHECK(batteryPercentFromMv(6400, CHEM_ALK) == 100);
  CHECK(batteryPercentFromMv(6600, CHEM_ALK) == 100);
  CHECK(batteryPercentFromMv(5600, CHEM_ALK) == 60);
  CHECK(batteryPercentFromMv(4000, CHEM_ALK) == 0);
  CHECK(batteryPercentFromMv(5000, CHEM_ALK) < batteryPercentFromMv(5000, CHEM_NIMH));   // same V, alkaline is emptier

  // Low-battery lock (4.20 V) with hysteresis (unlock 4.40 V); deep sleep < 4.00 V for 2 s.
  BatteryMonitor b; uint32_t t = 0;
  auto run = [&](int mv, uint32_t ms) { for (uint32_t e = t + ms; t < e; t += 20) b.update(t, mv); };
  run(5000, 2000);
  CHECK(!b.lowLock() && b.percent() == 70);
  run(4150, 300); CHECK(!b.lowLock());            // below threshold but not long enough (EMA + hold)
  run(4150, 2000); CHECK(b.lowLock() && !b.sleepRequested());
  run(4300, 2000); CHECK(b.lowLock());            // inside hysteresis band stays locked
  run(4500, 2000); CHECK(!b.lowLock());           // recovered
  run(3900, 4000); CHECK(b.sleepRequested() && b.lowLock());
  // brief sag during motor start must not lock
  BatteryMonitor c; t = 0;
  auto runc = [&](int mv, uint32_t ms) { for (uint32_t e = t + ms; t < e; t += 20) c.update(t, mv); };
  runc(5000, 2000); runc(3900, 100); runc(5000, 1000);
  CHECK(!c.lowLock() && !c.sleepRequested());
  // Fresh alkaline (6.4 V) is a normal battery state: no lock, 100 %
  BatteryMonitor d; t = 0;
  for (; t < 3000; t += 20) d.update(t, 6400);
  CHECK(!d.lowLock() && !d.sleepRequested() && d.percent() == 100);
  // chem switch re-bases the percentage
  d.setChem(CHEM_ALK); d.update(t, 5600); t += 20;
  for (; t < 6000; t += 20) d.update(t, 5600);
  CHECK(d.chem() == CHEM_ALK && d.percent() >= 59 && d.percent() <= 63);
  // percent hysteresis: +-1 does not change the shown value
  BatteryMonitor h; t = 0;
  for (; t < 2000; t += 20) h.update(t, 4880);
  int p0 = h.percent();
  for (; t < 4000; t += 20) h.update(t, 4884);
  CHECK(h.percent() == p0);
  // thresholds as specified
  CHECK(kLowLockMv == 4200 && kDeepSleepMv == 4000);
}

static void test_vbat_limit() {
  CHECK(vbatDutyLimitPermille(0) == 1000);          // no valid reading: no limit
  CHECK(vbatDutyLimitPermille(4800) == 1000);
  CHECK(vbatDutyLimitPermille(6000) == 1000);
  CHECK(vbatDutyLimitPermille(6400) == 937);        // 6.0/6.4
  CHECK(vbatDutyLimitPermille(6600) == 909);
  CHECK(vbatDutyLimitPermille(7500) == 800);
  // effective motor voltage never exceeds 6 V at full command, on top of trim/maxspd
  for (int mv = 4000; mv <= 7000; mv += 50) {
    int d = scaleSpeed(100, 0, 100) * vbatDutyLimitPermille(mv) / 1000;
    CHECK(mv * d / 1000 <= 6000);
  }
  CHECK(scaleSpeed(100, 10, 80) * vbatDutyLimitPermille(6400) / 1000 == 880 * 937 / 1000);
}

static void test_motion() {
  MotionSupervisor m;
  m.manual(50, -50, 1000);
  auto o = m.update(1100); CHECK(o.l == 50 && o.r == -50 && !o.deadmanTripped);
  o = m.update(1599); CHECK(o.l == 50 && !o.deadmanTripped);
  m.manual(40, 40, 1500);                       // refresh
  o = m.update(2099); CHECK(o.l == 40);         // 599 ms since last M
  o = m.update(2100); CHECK(o.l == 0 && o.r == 0 && o.deadmanTripped);   // exactly 600 ms
  o = m.update(2200); CHECK(!o.deadmanTripped && o.l == 0);               // trips once
  // wrap-around of millis()
  m.manual(30, 30, 0xFFFFFF00u);
  o = m.update(0xFFFFFF00u + 599); CHECK(o.l == 30);
  o = m.update(0xFFFFFF00u + 600); CHECK(o.deadmanTripped);
  // timed move: no deadman during G, completes once
  m.timed(60, 60, 2000, 10000);
  o = m.update(11500); CHECK(o.l == 60 && !o.timedDone && !o.deadmanTripped);
  o = m.update(12000); CHECK(o.timedDone && o.l == 0);
  o = m.update(12001); CHECK(!o.timedDone);
  // S cancels a G without completion
  m.timed(60, 60, 2000, 20000); m.stop(); o = m.update(20100); CHECK(!o.timedDone && o.l == 0);
  // M cancels G
  m.timed(60, 60, 2000, 30000); m.manual(10, 10, 30100); o = m.update(30200); CHECK(o.l == 10 && !o.timedDone);
  // G 0 completes immediately
  m.timed(60, 60, 0, 40000); o = m.update(40000); CHECK(o.timedDone && o.l == 0);
}

static void test_scale_ramp() {
  CHECK(scaleSpeed(100, 0, 100) == 1000);
  CHECK(scaleSpeed(50, 0, 100) == 500);
  CHECK(scaleSpeed(100, 0, 50) == 500);
  CHECK(scaleSpeed(100, 10, 100) == 1000);   // clamps
  CHECK(scaleSpeed(50, 10, 100) == 550);
  CHECK(scaleSpeed(50, -20, 100) == 400);
  CHECK(scaleSpeed(-50, -20, 50) == -200);
  CHECK(scaleSpeed(0, 20, 100) == 0);
  // ramp: 0 -> 1000 at 3/ms
  int cur = 0; uint32_t t = 0;
  while (cur != 1000) { cur = rampStep(cur, 1000, 1, 3, 10); ++t; }
  CHECK(t == 334);
  cur = 1000; t = 0; while (cur != 0) { cur = rampStep(cur, 0, 1, 3, 10); ++t; }
  CHECK(t == 100);
  // reversal passes through zero decelerating first
  cur = 500; cur = rampStep(cur, -500, 10, 3, 10); CHECK(cur == 400);
  cur = rampStep(5, -500, 10, 3, 10); CHECK(cur == 0);
  cur = rampStep(0, -500, 10, 3, 10); CHECK(cur == -30);
  CHECK(rampStep(100, 100, 5, 3, 10) == 100);
  CHECK(rampStep(100, 90, 5, 3, 10) == 90);       // no overshoot
}

static void test_gate() {
  ObstacleGate g; int l = 50, r = 50;
  g.update(500, 0); g.filter(l, r); CHECK(!g.blocked() && l == 50);
  g.update(79, 10); CHECK(g.blocked());
  l = 50; r = 50; g.filter(l, r); CHECK(l == 0 && r == 0);
  l = -50; r = -50; g.filter(l, r); CHECK(l == -50);                 // reverse allowed
  l = 50; r = -50; g.filter(l, r); CHECK(l == 50 && r == -50);       // spin allowed
  g.update(90, 20); CHECK(g.blocked());                              // hysteresis
  g.update(100, 30); CHECK(!g.blocked());
  g.update(79, 40); g.update(0, 50); CHECK(g.blocked());             // no echo (blind zone): stays blocked
  g.update(0, 300); CHECK(g.blocked());
  g.update(0, 560); CHECK(!g.blocked());                             // released after 500 ms of nothing
  // arm down: 4 cm instead of 8
  CHECK(ObstacleGate::engageMm(-1) == 80 && ObstacleGate::engageMm(0) == 40);
  CHECK(ObstacleGate::engageMm(5) == 40 && ObstacleGate::engageMm(6) == 80);
  ObstacleGate q;
  q.update(50, 0, 40); CHECK(!q.blocked());
  q.update(39, 10, 40); CHECK(q.blocked());
  q.update(59, 20, 40); CHECK(q.blocked());
  q.update(60, 30, 40); CHECK(!q.blocked());
  CHECK(median3(5, 1, 3) == 3); CHECK(median3(0, 0, 300) == 0); CHECK(median3(300, 0, 310) == 300);
  CHECK(median3(1, 2, 3) == 2); CHECK(median3(3, 2, 1) == 2); CHECK(median3(2, 2, 9) == 2);
}

static void test_arm() {
  Command c;
  // parsing and limits
  CHECK(P("A 0", c) == Parse::Ok && c.type == CmdType::Arm && c.a == 0);
  CHECK(P("A 100", c) == Parse::Ok && c.a == 100);
  CHECK(P("A 101", c) == Parse::BadArgs);
  CHECK(P("A -1", c) == Parse::BadArgs);
  CHECK(P("A", c) == Parse::BadArgs);
  CHECK(P("A 5 5", c) == Parse::BadArgs);
  CHECK(P("A x", c) == Parse::BadArgs);
  CHECK(P("C arm 1", c) == Parse::Ok && c.key == CfgKey::Arm && c.a == 1);
  CHECK(P("C arm 2", c) == Parse::BadArgs);
  CHECK(P("C armmin 500", c) == Parse::Ok && c.key == CfgKey::ArmMin);
  CHECK(P("C armmax 2500", c) == Parse::Ok && c.key == CfgKey::ArmMax);
  CHECK(P("C armmin 499", c) == Parse::BadArgs);
  CHECK(P("C armmax 2501", c) == Parse::BadArgs);
  CHECK(P("C armspd 10", c) == Parse::Ok && c.key == CfgKey::ArmSpd);
  CHECK(P("C armspd 160", c) == Parse::Ok);
  CHECK(P("C armspd 9", c) == Parse::BadArgs);
  CHECK(P("C armspd 161", c) == Parse::BadArgs);
  // defaults
  CHECK(kArmMinUsDefault == 1100 && kArmMaxUsDefault == 1890 && kArmSpdDefault == 100);
  // errors
  CHECK(armCommandError(false, false, false, false) == 5);
  CHECK(armCommandError(false, true, true, true) == 5);
  CHECK(armCommandError(true, true, false, false) == 4);
  CHECK(armCommandError(true, false, true, false) == 4);
  CHECK(armCommandError(true, false, false, true) == 3);
  CHECK(armCommandError(true, false, false, false) == 0);
  // telemetry format
  char b[101];
  formatTelemetry(b, sizeof b, 123, 10, 4095, 5000, 70, 32, 45);
  CHECK(!strcmp(b, "T 123 10 4095 5000 70 32 45"));
  formatTelemetry(b, sizeof b, 0, 0, 0, 4800, 40, 0, -1);
  CHECK(!strcmp(b, "T 0 0 0 4800 40 0 -1"));
  // servo duty, 14 bit at 50 Hz
  CHECK(servoDuty(1000, 14) == 819 && servoDuty(1500, 14) == 1229 && servoDuty(2000, 14) == 1638);
  // slew at 100 %/s
  ArmSlew a; ArmSlew::In in; uint32_t t = 0;
  auto run = [&](uint32_t ms) { for (uint32_t e = t + ms; t < e; ) { t += 1; a.update(t, in); } };
  run(100);
  CHECK(!a.pulsesOn() && a.position() == 0);          // no pulses before the first command
  a.command(100); run(1);
  CHECK(a.pulsesOn() && a.position() == 0 && a.pulseUs(1100, 1890) == 1100);   // starts at park
  run(500); CHECK(a.position() == 50 && a.pulseUs(1100, 1890) == 1495);
  run(600); CHECK(a.position() == 100 && a.pulseUs(1100, 1890) == 1890);
  run(5000); CHECK(a.pulsesOn());                     // keeps holding the load
  CHECK(a.pulseUs(1890, 1100) == 1100);               // swapped limits reverse the direction
  // motors above 30 % on either side pause the move; exactly 30 % does not
  a.command(0); in.motorL = 30; in.motorR = -30; run(300); CHECK(a.position() == 70);
  in.motorL = 31; in.motorR = 0; run(1000); CHECK(a.position() == 70 && a.pulsesOn());
  in.motorL = 0; in.motorR = -100; a.command(20); run(500); CHECK(a.position() == 70);  // new target waits
  in.motorR = 0; run(600); CHECK(a.position() == 20);
  // 120 deg/s limit: 160 %/s on the 75 deg range, less on a wider one
  in.spdPctS = 300; a.command(50); run(188); CHECK(a.position() == 50);   // 30 % in 188 ms
  in.rangeUs = 1580; a.command(100); run(101); CHECK(a.position() == 58);   // 80 %/s
  in.rangeUs = -790; run(300); CHECK(a.position() == 100);
  // reach 0, pulses stop 1 s later; a new A 0 drives to the end stop again
  in.spdPctS = 100; in.rangeUs = 790; a.command(0); run(1001); CHECK(a.position() == 0 && a.pulsesOn());
  run(990); CHECK(a.pulsesOn());
  run(20); CHECK(!a.pulsesOn());
  a.command(0); run(1); CHECK(a.pulsesOn());
  run(1001); CHECK(!a.pulsesOn());
  // no pulses may start while the motors are busy
  in.motorL = 80; a.command(40); run(500); CHECK(!a.pulsesOn() && a.position() == 0);
  in.motorL = 0; run(401); CHECK(a.pulsesOn() && a.position() == 40);
  // locked: no pulses, move cancelled, position held on unlock
  a.command(100); run(101); in.locked = true; run(1); CHECK(!a.pulsesOn());
  run(1000); in.locked = false; run(1000); CHECK(a.pulsesOn() && a.position() == 50);
  // hold (disconnect) freezes the position
  a.command(100); run(101); a.hold(); run(2000); CHECK(a.position() == 60 && a.pulsesOn());
  // VBAT dip only matters during a move
  in.vbatMv = 4200; run(100); CHECK(!a.brownout() && a.pulsesOn());
  in.vbatMv = 0; a.command(70); run(101); CHECK(!a.brownout() && a.position() == 70);   // switch off: ignored
  in.vbatMv = 4299; a.command(100); run(10); CHECK(a.brownout() && !a.pulsesOn() && a.position() == 70);
  in.vbatMv = 5000; run(1000); CHECK(a.brownout() && !a.pulsesOn());                   // latched
  a.reset(); CHECK(!a.brownout() && a.position() == 0 && !a.pulsesOn());
  in.vbatMv = 4300; a.command(500); run(2000); CHECK(!a.brownout() && a.position() == 100);  // clamped, 4300 ok
}

static void test_carry_ramp() {
  CHECK(kCarryArmPos == 10);
  auto ramp = [](int cur, int target) {       // ms needed with 1 ms loop steps
    uint32_t acc = 0, ms = 0;
    while (cur != target && ms < 5000) { cur = rampStep(cur, target, carryTicks(acc, 1), kCarryStep, kCarryStep); ++ms; }
    return ms;
  };
  CHECK(ramp(0, 1000) == 600);                 // accelerate
  CHECK(ramp(1000, 0) == 600);                 // brake
  CHECK(ramp(1000, -1000) == 1200);            // reversal
  uint32_t acc = 0, total = 0;
  for (int i = 0; i < 100; ++i) total += carryTicks(acc, 7);   // irregular steps do not lose time
  CHECK(total == 700 / 3);
}

static void test_ring() {
  SpscRing<8> r; uint8_t b;
  CHECK(!r.pop(b));
  for (int i = 0; i < 7; ++i) CHECK(r.push((uint8_t)i));
  CHECK(!r.push(99));                                  // full (N-1 usable)
  for (int i = 0; i < 7; ++i) { CHECK(r.pop(b) && b == i); }
  CHECK(!r.pop(b));
}

int main() {
  test_parser(); test_assembler(); test_battery(); test_motion(); test_scale_ramp(); test_vbat_limit(); test_gate(); test_arm(); test_carry_ramp(); test_ring();
  printf("%d checks, %d failed\n", checks, fails);
  return fails ? 1 : 0;
}
