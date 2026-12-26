// M-Bot command protocol: pure logic (no Arduino/ESP headers) so it can be unit-tested on the host.
// Binding spec: SPEC.md section 4.
#pragma once
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

namespace mbot {

constexpr size_t kMaxLine = 100;      // bytes of a message, excluding the '\n'
constexpr size_t kNameMax = 12;       // `C name` limit

enum class CmdType : uint8_t { Ping, Info, Motor, Go, Stop, Beep, Led, Telemetry, Config, Identify, Arm };
enum class CfgKey : uint8_t { TrimL, TrimR, MaxSpd, SafeStop, Name, Chem, Arm, ArmMin, ArmMax, ArmSpd };

struct Command {
  CmdType type = CmdType::Ping;
  int32_t a = 0, b = 0, c = 0;   // M: l r | G: l r ms | B: hz ms | L: r g b | T: ms | A: pos | C: value
  CfgKey key = CfgKey::TrimL;    // C only
  char name[kNameMax + 1] = {0}; // C name only
};

// Error codes sent as `E <code> <info>`
enum ErrCode : int { ERR_UNKNOWN = 1, ERR_BAD_ARGS = 2, ERR_LOCKED = 3, ERR_LOW_BATT = 4, ERR_ARM = 5 };

enum class Parse : int8_t { Empty = -1, Ok = 0, Unknown = ERR_UNKNOWN, BadArgs = ERR_BAD_ARGS };

namespace detail {
inline bool parseInt(const char* s, int32_t& out) {
  if (!s || !*s) return false;
  bool neg = false;
  if (*s == '-' || *s == '+') { neg = (*s == '-'); ++s; }
  if (!*s) return false;
  int32_t v = 0; int digits = 0;
  for (; *s; ++s) {
    if (*s < '0' || *s > '9') return false;
    if (++digits > 9) return false;
    v = v * 10 + (*s - '0');
  }
  out = neg ? -v : v;
  return true;
}
inline bool inRange(int32_t v, int32_t lo, int32_t hi) { return v >= lo && v <= hi; }
}  // namespace detail

// Parses one line (without '\n'; a trailing '\r' is tolerated).
// On Unknown/BadArgs, `info` receives the offending command token (<= 12 chars) for the `E` reply.
inline Parse parseCommand(const char* line, Command& out, char* info, size_t infoLen) {
  char buf[kMaxLine + 1];
  size_t n = strnlen(line, kMaxLine + 1);
  if (n > kMaxLine) n = kMaxLine;
  memcpy(buf, line, n); buf[n] = 0;
  while (n && (buf[n - 1] == '\r' || buf[n - 1] == ' ')) buf[--n] = 0;

  char* tok[6]; int nt = 0;
  for (char* p = buf; *p;) {
    while (*p == ' ') *p++ = 0;
    if (!*p) break;
    if (nt == 6) { nt = 7; break; }          // too many tokens
    tok[nt++] = p;
    while (*p && *p != ' ') ++p;
  }
  if (nt == 0) return Parse::Empty;

  if (info && infoLen) {
    size_t i = 0;
    for (; tok[0][i] && i < 12 && i + 1 < infoLen; ++i) {
      char ch = tok[0][i];
      info[i] = (ch >= 0x21 && ch <= 0x7E) ? ch : '?';
    }
    info[i] = 0;
  }
  if (nt > 6) return Parse::BadArgs;

  const char* c = tok[0];
  if (c[1] != 0) return Parse::Unknown;       // all commands are one character
  using namespace detail;
  out = Command();
  switch (c[0]) {
    case 'P': out.type = CmdType::Ping;     return nt == 1 ? Parse::Ok : Parse::BadArgs;
    case 'I': out.type = CmdType::Info;     return nt == 1 ? Parse::Ok : Parse::BadArgs;
    case 'S': out.type = CmdType::Stop;     return nt == 1 ? Parse::Ok : Parse::BadArgs;
    case 'W': out.type = CmdType::Identify; return nt == 1 ? Parse::Ok : Parse::BadArgs;
    case 'M':
      out.type = CmdType::Motor;
      if (nt != 3 || !parseInt(tok[1], out.a) || !parseInt(tok[2], out.b)) return Parse::BadArgs;
      return (inRange(out.a, -100, 100) && inRange(out.b, -100, 100)) ? Parse::Ok : Parse::BadArgs;
    case 'G':
      out.type = CmdType::Go;
      if (nt != 4 || !parseInt(tok[1], out.a) || !parseInt(tok[2], out.b) || !parseInt(tok[3], out.c)) return Parse::BadArgs;
      return (inRange(out.a, -100, 100) && inRange(out.b, -100, 100) && inRange(out.c, 0, 10000)) ? Parse::Ok : Parse::BadArgs;
    case 'B':
      out.type = CmdType::Beep;
      if (nt != 3 || !parseInt(tok[1], out.a) || !parseInt(tok[2], out.b)) return Parse::BadArgs;
      return (inRange(out.a, 100, 5000) && inRange(out.b, 0, 2000)) ? Parse::Ok : Parse::BadArgs;
    case 'L':
      out.type = CmdType::Led;
      if (nt != 4 || !parseInt(tok[1], out.a) || !parseInt(tok[2], out.b) || !parseInt(tok[3], out.c)) return Parse::BadArgs;
      return (inRange(out.a, 0, 255) && inRange(out.b, 0, 255) && inRange(out.c, 0, 255)) ? Parse::Ok : Parse::BadArgs;
    case 'A':
      out.type = CmdType::Arm;
      if (nt != 2 || !parseInt(tok[1], out.a)) return Parse::BadArgs;
      return inRange(out.a, 0, 100) ? Parse::Ok : Parse::BadArgs;
    case 'T':
      out.type = CmdType::Telemetry;
      if (nt != 2 || !parseInt(tok[1], out.a)) return Parse::BadArgs;
      return (out.a == 0 || inRange(out.a, 50, 2000)) ? Parse::Ok : Parse::BadArgs;
    case 'C': {
      out.type = CmdType::Config;
      if (nt != 3) return Parse::BadArgs;
      const char* k = tok[1]; const char* v = tok[2];
      if (!strcmp(k, "name")) {
        out.key = CfgKey::Name;
        size_t l = strlen(v);
        if (l < 1 || l > kNameMax) return Parse::BadArgs;
        for (size_t i = 0; i < l; ++i) if (v[i] < 0x21 || v[i] > 0x7E) return Parse::BadArgs;
        memcpy(out.name, v, l + 1);
        return Parse::Ok;
      }
      if (!strcmp(k, "chem")) {
        out.key = CfgKey::Chem;
        if (!strcmp(v, "nimh")) { out.a = 0; return Parse::Ok; }
        if (!strcmp(v, "alk"))  { out.a = 1; return Parse::Ok; }
        return Parse::BadArgs;
      }
      if (!parseInt(v, out.a)) return Parse::BadArgs;
      if (!strcmp(k, "trimL"))        { out.key = CfgKey::TrimL;    return inRange(out.a, -20, 20) ? Parse::Ok : Parse::BadArgs; }
      if (!strcmp(k, "trimR"))        { out.key = CfgKey::TrimR;    return inRange(out.a, -20, 20) ? Parse::Ok : Parse::BadArgs; }
      if (!strcmp(k, "maxspd"))       { out.key = CfgKey::MaxSpd;   return inRange(out.a, 20, 100) ? Parse::Ok : Parse::BadArgs; }
      if (!strcmp(k, "safestop"))     { out.key = CfgKey::SafeStop; return inRange(out.a, 0, 1) ? Parse::Ok : Parse::BadArgs; }
      if (!strcmp(k, "arm"))          { out.key = CfgKey::Arm;      return inRange(out.a, 0, 1) ? Parse::Ok : Parse::BadArgs; }
      if (!strcmp(k, "armmin"))       { out.key = CfgKey::ArmMin;   return inRange(out.a, 500, 2500) ? Parse::Ok : Parse::BadArgs; }
      if (!strcmp(k, "armmax"))       { out.key = CfgKey::ArmMax;   return inRange(out.a, 500, 2500) ? Parse::Ok : Parse::BadArgs; }
      if (!strcmp(k, "armspd"))       { out.key = CfgKey::ArmSpd;   return inRange(out.a, 10, 300) ? Parse::Ok : Parse::BadArgs; }
      return Parse::BadArgs;
    }
    default: return Parse::Unknown;
  }
}

// Telemetry line: T dist_mm lineL lineR batt_mV batt_pct flags arm_pos   (arm_pos -1 = arm disabled)
inline int formatTelemetry(char* buf, size_t len, int distMm, int lineL, int lineR, int mv, int pct,
                           unsigned flags, int armPos) {
  return snprintf(buf, len, "T %d %d %d %d %d %u %d", distMm, lineL, lineR, mv, pct, flags, armPos);
}

// Assembles '\n'-terminated lines from arbitrary BLE write chunks.
class LineAssembler {
 public:
  enum Result { None, Line, Overflow };
  Result feed(uint8_t b) {
    if (b == '\n') {
      Result r = overflow_ ? Overflow : Line;
      buf_[len_] = 0;
      len_ = 0; overflow_ = false;
      return r;
    }
    if (b == '\r') return None;
    if (len_ >= kMaxLine) { overflow_ = true; return None; }
    buf_[len_++] = (char)b;
    return None;
  }
  // Valid right after feed() returned Line.
  const char* line() const { return buf_; }
  void reset() { len_ = 0; overflow_ = false; }
 private:
  char buf_[kMaxLine + 1] = {0};
  size_t len_ = 0;
  bool overflow_ = false;
};

}  // namespace mbot
