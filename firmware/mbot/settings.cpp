#include "settings.h"
#include <Preferences.h>
#include "arm_logic.h"
#include <string.h>

Settings g_cfg;
static Preferences prefs;

namespace settings {

void begin(const char* defaultName) {
  prefs.begin("mbot", false);
  g_cfg.trimL = prefs.getChar("trimL", 0);
  g_cfg.trimR = prefs.getChar("trimR", 0);
  g_cfg.maxspd = prefs.getUChar("maxspd", 100);
  g_cfg.safestop = prefs.getBool("safestop", false);
  g_cfg.chem = prefs.getUChar("chem", 0) ? 1 : 0;
  g_cfg.arm = prefs.getBool("arm", false);
  g_cfg.armmin = prefs.getUShort("armmin", mbot::kArmMinUsDefault);
  g_cfg.armmax = prefs.getUShort("armmax", mbot::kArmMaxUsDefault);
  g_cfg.armspd = prefs.getUShort("armspd", mbot::kArmSpdDefault);
  String n = prefs.getString("name", defaultName);
  strncpy(g_cfg.name, n.c_str(), mbot::kNameMax); g_cfg.name[mbot::kNameMax] = 0;
  // Defensive clamp against a corrupted NVS.
  if (g_cfg.trimL < -20 || g_cfg.trimL > 20) g_cfg.trimL = 0;
  if (g_cfg.trimR < -20 || g_cfg.trimR > 20) g_cfg.trimR = 0;
  if (g_cfg.maxspd < 20 || g_cfg.maxspd > 100) g_cfg.maxspd = 100;
  if (g_cfg.armmin < 500 || g_cfg.armmin > 2500) g_cfg.armmin = mbot::kArmMinUsDefault;
  if (g_cfg.armmax < 500 || g_cfg.armmax > 2500) g_cfg.armmax = mbot::kArmMaxUsDefault;
  if (g_cfg.armspd < 10 || g_cfg.armspd > mbot::kArmSpdMax) g_cfg.armspd = mbot::kArmSpdDefault;
  if (!g_cfg.name[0]) { strncpy(g_cfg.name, defaultName, mbot::kNameMax); g_cfg.name[mbot::kNameMax] = 0; }
}

void apply(const mbot::Command& c) {
  using mbot::CfgKey;
  switch (c.key) {
    case CfgKey::TrimL:    g_cfg.trimL = (int8_t)c.a;    prefs.putChar("trimL", g_cfg.trimL); break;
    case CfgKey::TrimR:    g_cfg.trimR = (int8_t)c.a;    prefs.putChar("trimR", g_cfg.trimR); break;
    case CfgKey::MaxSpd:   g_cfg.maxspd = (uint8_t)c.a;  prefs.putUChar("maxspd", g_cfg.maxspd); break;
    case CfgKey::SafeStop: g_cfg.safestop = c.a != 0;    prefs.putBool("safestop", g_cfg.safestop); break;
    case CfgKey::Chem:     g_cfg.chem = c.a ? 1 : 0;     prefs.putUChar("chem", g_cfg.chem); break;
    case CfgKey::Arm:      g_cfg.arm = c.a != 0;         prefs.putBool("arm", g_cfg.arm); break;
    case CfgKey::ArmMin:   g_cfg.armmin = (uint16_t)c.a; prefs.putUShort("armmin", g_cfg.armmin); break;
    case CfgKey::ArmMax:   g_cfg.armmax = (uint16_t)c.a; prefs.putUShort("armmax", g_cfg.armmax); break;
    case CfgKey::ArmSpd:   g_cfg.armspd = (uint16_t)c.a; prefs.putUShort("armspd", g_cfg.armspd); break;
    case CfgKey::Name:
      strncpy(g_cfg.name, c.name, mbot::kNameMax); g_cfg.name[mbot::kNameMax] = 0;
      prefs.putString("name", g_cfg.name); break;
  }
}

}  // namespace settings
