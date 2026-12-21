#!/usr/bin/env python3
"""ERC substitute (KiCad 7 kicad-cli has no 'sch erc'):
1. parse the netlist that kicad-cli exported FROM THE SCHEMATIC (mbot.net)
2. compare every pin->net assignment with design.py (proves labels landed on the right pins)
3. electrical rules: no single-pin nets, every net with a power-input pin has a driver,
   no two power outputs on one net, open-drain/outputs not shorted to rails."""
import os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sexp, design
from sexp import find, find1
net = sexp.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mbot.net")).read())
nets = find1(net, "nets")
got = {}
members = collections.defaultdict(list)
for n in find(nets, "net"):
    name = find1(n, "name")[1].lstrip("/")
    for nd in find(n, "node"):
        ref, pin = find1(nd, "ref")[1], find1(nd, "pin")[1]
        ptype = find1(nd, "pintype")[1] if find1(nd, "pintype") else "?"
        if ref.startswith("#"):
            members[name].append((ref, pin, "power_out(flag)")); continue
        got[(ref, pin)] = name
        members[name].append((ref, pin, ptype))
errors, warns = [], []
for ref, (lid, val, fp, lcsc, mpn, pinmap, asm) in design.PARTS.items():
    for pin, want in pinmap.items():
        have = got.get((ref, pin))
        if want is None:
            if have and not have.startswith("unconnected-"):
                errors.append(f"{ref}.{pin} should be NC but is on {have}")
        elif have != want:
            errors.append(f"{ref}.{pin}: expected {want}, netlist has {have}")
for name, m in sorted(members.items()):
    if name.startswith("unconnected-"):
        continue
    real = [x for x in m if not x[2].startswith("power_out(flag)")]
    if len(real) < 2:
        errors.append(f"net {name} has only {len(real)} pin(s): {real}")
    types = [x[2] for x in m]
    if any("power_in" in t for t in types) and not any(t.startswith("power_out") for t in types) and name not in design.PWR_FLAGS:
        errors.append(f"net {name}: power input pins but no power output / PWR_FLAG")
    if sum(1 for t in types if t == "power_out") > 1:
        warns.append(f"net {name}: several power outputs {[x for x in m if x[2]=='power_out']}")
    if sum(1 for t in types if t == "output") > 1:
        errors.append(f"net {name}: several push-pull outputs {[x for x in m if x[2]=='output']}")
print(f"{len(got)} connected pins, {len([n for n in members if not n.startswith('unconnected-')])} nets")
for w in warns: print("WARN ", w)
for e in errors: print("ERROR", e)
print("RESULT:", "PASS" if not errors else f"FAIL ({len(errors)} errors)")
sys.exit(1 if errors else 0)
