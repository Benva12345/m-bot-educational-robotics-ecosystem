#include "settings.h"
#include <Preferences.h>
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
  String n = prefs.getString("name", defaultName);
  strncpy(g_cfg.name, n.c_str(), mbot::kNameMax); g_cfg.name[mbot::kNameMax] = 0;
  // Defensive clamp against a corrupted NVS.
  if (g_cfg.trimL < -20 || g_cfg.trimL > 20) g_cfg.trimL = 0;
  if (g_cfg.trimR < -20 || g_cfg.trimR > 20) g_cfg.trimR = 0;
  if (g_cfg.maxspd < 20 || g_cfg.maxspd > 100) g_cfg.maxspd = 100;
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
    case CfgKey::Name:
      strncpy(g_cfg.name, c.name, mbot::kNameMax); g_cfg.name[mbot::kNameMax] = 0;
      prefs.putString("name", g_cfg.name); break;
  }
}

}  // namespace settings
