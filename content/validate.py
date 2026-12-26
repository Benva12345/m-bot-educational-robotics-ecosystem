#!/usr/bin/env python3
"""Validate curriculum.json against SPEC section 6. Usage: python3 validate.py [path]"""
import json, sys, os
p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "curriculum.json")
d = json.load(open(p, encoding="utf-8"))
err = []
def e(m): err.append(m)
ATYPES = {"lesson", "challenge", "quiz", "program"}
STEPS = {"text", "image", "quiz", "drive", "program", "sensor"}
COMPS = {"manual", "quiz", "drive", "program", "sensor"}
RULES = {"activity", "xp", "count", "level"}
BLOCKS = {"mbot_move","mbot_motors","mbot_stop","mbot_led","mbot_beep","mbot_wait","mbot_distance","mbot_line_left","mbot_line_right","mbot_button","mbot_arm_set","mbot_arm_grab","mbot_arm_drop","mbot_arm_position","controls_repeat_ext","controls_whileUntil","controls_if","logic_compare","math_number","logic_boolean"}
if d.get("version") != 1: e("version must be 1")
lv = d.get("levels", []); ac = d.get("activities", []); ach = d.get("achievements", [])
lids = [l["id"] for l in lv]
opt = {l["id"] for l in lv if l.get("optional")}
core = [l["id"] for l in lv if l["id"] not in opt]
if lids[:len(core)] != core: e("optional levels must come after all core levels")
if len(set(lids)) != len(lids): e("duplicate level ids")
if [l["order"] for l in lv] != list(range(1, len(lv) + 1)): e("level order must be 1..n")
for l in lv:
    for k in ("id","order","title","description","xpToUnlock","color","icon"):
        if k not in l: e(f"level {l.get('id')} missing {k}")
aids = [a["id"] for a in ac]
if len(set(aids)) != len(aids): e("duplicate activity ids")
byid = {a["id"]: a for a in ac}
for a in ac:
    i = a["id"]
    for k in ("id","level","order","type","title","summary","xp","requires","steps","completion"):
        if k not in a: e(f"{i} missing {k}")
    if a.get("level") not in lids: e(f"{i} bad level")
    if a.get("type") not in ATYPES: e(f"{i} bad type {a.get('type')}")
    if not isinstance(a.get("xp"), int) or a["xp"] <= 0: e(f"{i} bad xp")
    for r in a.get("requires", []):
        if r not in byid: e(f"{i} requires unknown {r}")
    for s in a.get("steps", []):
        if s.get("kind") not in STEPS: e(f"{i} bad step kind {s.get('kind')}"); continue
        k = s["kind"]
        if k == "text" and not s.get("md"): e(f"{i} text without md")
        if k == "quiz":
            if not (isinstance(s.get("options"), list) and len(s["options"]) >= 2 and isinstance(s.get("answer"), int) and 0 <= s["answer"] < len(s["options"])): e(f"{i} bad quiz step")
        if k == "program":
            tb = s.get("toolbox", [])
            if not tb or set(tb) - BLOCKS: e(f"{i} bad toolbox {set(tb)-BLOCKS}")
            ub = set(s.get("goal", {}).get("usesBlocks", []))
            if ub - set(tb): e(f"{i} goal uses blocks not in toolbox: {ub-set(tb)}")
        if k == "sensor" and s.get("show") not in ("distance","line","battery"): e(f"{i} bad sensor show")
    c = a.get("completion", {})
    if c.get("kind") not in COMPS: e(f"{i} bad completion kind")
    kinds = {s.get("kind") for s in a.get("steps", [])}
    ck = c.get("kind")
    if ck == "quiz":
        nq = sum(1 for s in a["steps"] if s["kind"] == "quiz")
        if not 1 <= c.get("minCorrect", 0) <= nq: e(f"{i} minCorrect out of range")
    if ck in ("drive","program","sensor") and ck not in kinds: e(f"{i} completion {ck} has no matching step")
    if ck == "drive" and not c.get("check"): e(f"{i} drive needs check")
    if ck in ("program","sensor") and not c.get("goal"): e(f"{i} needs goal")
# cycles via DFS
state = {}
def dfs(n, path):
    if state.get(n) == 1: e("prerequisite cycle: " + " -> ".join(path + [n])); return
    if state.get(n) == 2: return
    state[n] = 1
    for r in byid[n].get("requires", []):
        if r in byid: dfs(r, path + [n])
    state[n] = 2
for n in aids: dfs(n, [])
# prerequisites must not point to later levels
order = {l: i for i, l in enumerate(lids)}
for a in ac:
    for r in a.get("requires", []):
        if r in byid and order[byid[r]["level"]] > order[a["level"]]: e(f"{a['id']} requires later level {r}")
# core activities must never depend on an optional track
for a in ac:
    if a["level"] not in opt and any(r in byid and byid[r]["level"] in opt for r in a.get("requires", [])): e(f"{a['id']} requires an optional activity")
# per level checks
cum = 0
cum_after = {}
for l in lv:
    acts = [a for a in ac if a["level"] == l["id"]]
    if not 4 <= len(acts) <= 6: e(f"{l['id']} has {len(acts)} activities (want 4-6)")
    if sorted(a["order"] for a in acts) != list(range(1, len(acts) + 1)): e(f"{l['id']} activity order not 1..n")
    fin = [a for a in acts if a.get("final")]
    if len(fin) != 1 or fin[0]["type"] != "challenge": e(f"{l['id']} needs exactly one final challenge")
    elif fin[0]["order"] != len(acts): e(f"{l['id']} final challenge must be last")
    elif not all(a["id"] in fin[0]["requires"] or a is fin[0] or any(a["id"] in x["requires"] for x in acts) for a in acts): e(f"{l['id']} has activity not leading to final challenge")
    # first activity of level N>1 must require previous level's final
    if order[l["id"]] > 0 and l["id"] not in opt:
        prevfin = [a["id"] for a in ac if a["level"] == lids[order[l["id"]] - 1] and a.get("final")]
        if not acts or not set(prevfin) <= set(acts[0]["requires"]): e(f"{l['id']} first activity must require previous final challenge")
        if l["xpToUnlock"] > cum: e(f"{l['id']} xpToUnlock {l['xpToUnlock']} > cumulative XP of earlier levels {cum}: unreachable")
        if l["xpToUnlock"] < 0.5 * cum: e(f"{l['id']} xpToUnlock {l['xpToUnlock']} too low vs cumulative {cum} (<50%)")
    lxp = sum(a["xp"] for a in acts)
    if l["id"] in opt:
        # optional track: opens from a core final challenge; XP threshold must be reachable by then
        gate = [byid[r]["level"] for r in (acts[0]["requires"] if acts else []) if r in byid and byid[r].get("final") and byid[r]["level"] in cum_after]
        if not gate: e(f"{l['id']} first activity must require a core final challenge")
        elif l["xpToUnlock"] > cum_after[gate[0]] - byid[acts[0]["requires"][0]]["xp"]: e(f"{l['id']} xpToUnlock {l['xpToUnlock']} not reachable before its prerequisite")
        print(f"{l['id']} (optional): {len(acts)} activities, {lxp} XP, unlock at {l['xpToUnlock']}")
        continue
    cum += lxp
    cum_after[l["id"]] = cum
    print(f"{l['id']}: {len(acts)} activities, {lxp} XP, cumulative {cum}, unlock at {l['xpToUnlock']}")
core_ac = [a for a in ac if a["level"] not in opt]
if not 25 <= len(core_ac) <= 30: e(f"{len(core_ac)} core activities (want 25-30)")
if lv and lv[0]["xpToUnlock"] != 0: e("level 1 xpToUnlock must be 0")
if [l["xpToUnlock"] for l in lv if l["id"] not in opt] != sorted(l["xpToUnlock"] for l in lv if l["id"] not in opt): e("xpToUnlock must be non-decreasing")
# achievements
gids = [g["id"] for g in ach]
if len(set(gids)) != len(gids): e("duplicate achievement ids")
optg = {g["id"] for g in ach if g.get("rule", {}).get("kind") == "activity" and byid.get(g["rule"].get("activity"), {}).get("level") in opt}
if not 12 <= len(ach) - len(optg) <= 18: e(f"{len(ach) - len(optg)} core achievements (want 12-18)")
total = sum(a["xp"] for a in core_ac)  # xp/count achievements must be reachable without add-ons
for g in ach:
    r = g.get("rule", {}); k = r.get("kind")
    if k not in RULES: e(f"{g['id']} bad rule"); continue
    if k == "activity" and r.get("activity") not in byid: e(f"{g['id']} unknown activity")
    if k == "level" and r.get("level") not in lids: e(f"{g['id']} unknown level")
    if k == "xp" and not 0 < r.get("min", 0) <= total: e(f"{g['id']} xp unreachable")
    if k == "count":
        n = [a for a in core_ac if ("activityType" not in r or a["type"] == r["activityType"]) and ("completionKind" not in r or a["completion"]["kind"] == r["completionKind"])]
        if not 0 < r.get("min", 0) <= len(n): e(f"{g['id']} count unreachable ({len(n)} matching)")
print(f"total {len(ac)} activities ({len(core_ac)} core, {total} core XP), {len(ach)} achievements")
if err:
    print("FAILED"); [print(" -", m) for m in err]; sys.exit(1)
print("OK")
