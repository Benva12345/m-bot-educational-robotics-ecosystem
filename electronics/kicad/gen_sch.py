#!/usr/bin/env python3
"""Generate mbot.kicad_sch (KiCad 7 format) from design.py.

Each symbol is placed on a grid; every connected pin gets a local net label exactly on its
connection point, unconnected pins get a no-connect flag. KiCad connects equal labels, so the
schematic is electrically complete and passes through kicad-cli ERC / netlist export.
"""
import os, sys, uuid, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sexp
from sexp import Sym, find, find1
import design

HERE = os.path.dirname(os.path.abspath(__file__))
SYSLIB = "/usr/share/kicad/symbols"
ESPRESSIF_SRC = os.environ.get("ESPRESSIF_SYM")  # only needed to (re)build lib/mbot.kicad_sym
PROJECT = "mbot"
ROOT_UUID = "6a1f3c2e-0b7d-4c55-9a51-4d0e8a7b1001"
_u = 0


def uid():
    global _u
    _u += 1
    return str(uuid.uuid5(uuid.UUID(ROOT_UUID), "mbot-%d" % _u))


DROP = {"exclude_from_sim", "in_pos_files", "duplicate_pin_numbers_are_jumpers", "show_name",
        "do_not_autoplace", "embedded_fonts"}


def sanitize(e):
    """Down-convert KiCad 8/9 symbol syntax to KiCad 7."""
    if not isinstance(e, list):
        return e
    out = []
    hide = False
    for x in e:
        if isinstance(x, list) and x and x[0] in DROP:
            continue
        if isinstance(x, list) and x and x[0] == "hide" and len(x) == 2:
            hide = hide or x[1] == "yes"
            continue
        out.append(sanitize(x))
    if hide:
        if out and out[0] == "property":
            eff = find1(out, "effects")
            if eff is None:
                eff = [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]]]
                out.append(eff)
            eff.append(Sym("hide"))
        elif out and out[0] == "pin":
            out.insert(3, Sym("hide"))
        elif out and out[0] in ("pin_names", "pin_numbers"):
            out.append(Sym("hide"))
    return out


_libcache = {}


def load_lib(lib):
    if lib not in _libcache:
        path = os.path.join(HERE, "lib", "mbot.kicad_sym") if lib == "mbot" else os.path.join(SYSLIB, lib + ".kicad_sym")
        _libcache[lib] = sexp.parse(open(path).read())
    return _libcache[lib]


def get_symbol(lib_id):
    lib, name = lib_id.split(":")
    t = load_lib(lib)
    syms = {s[1]: s for s in find(t, "symbol")}
    s = copy.deepcopy(syms[name])
    ext = find1(s, "extends")
    if ext:
        parent = copy.deepcopy(syms[ext[1]])
        pname = parent[1]
        new = [Sym("symbol"), lib_id]
        for x in parent[2:]:
            if isinstance(x, list) and x[0] == "property":
                continue
            if isinstance(x, list) and x[0] == "symbol":
                x[1] = x[1].replace(pname, name, 1)
            new.append(x)
        props = [x for x in s if isinstance(x, list) and x[0] == "property"]
        # properties go before the unit sub-symbols
        idx = next(i for i, x in enumerate(new) if isinstance(x, list) and x[0] == "symbol")
        new[idx:idx] = props
        s = new
    else:
        s[1] = lib_id
    return sanitize(s)


def pins_of(sym):
    res = []

    def walk(e):
        for x in e:
            if isinstance(x, list):
                if x and x[0] == "pin":
                    at = find1(x, "at")
                    res.append((find1(x, "number")[1], float(at[1]), float(at[2]), int(float(at[3]) if len(at) > 3 else 0)))
                else:
                    walk(x)
    walk(sym)
    return res


def prop(name, value, x, y, hide=False, justify=None):
    eff = [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]]]
    if justify:
        eff.append([Sym("justify"), Sym(justify)])
    if hide:
        eff.append(Sym("hide"))
    return [Sym("property"), name, value, [Sym("at"), x, y, 0], eff]


def snap(v, g=2.54):
    return round(v / g) * g


def build():
    lib_syms = {}
    items = []
    used_ids = sorted({p[0] for p in design.PARTS.values()} | {"power:PWR_FLAG"})
    for lid in used_ids:
        lib_syms[lid] = get_symbol(lid)

    # ---- layout: shelf packing on A1 sheet, grouped in design order ----
    X0, Y0, XMAX = 20.32, 20.32, 570.0
    x, y, shelf_h = X0, Y0, 0.0
    placed = {}
    for ref, (lid, val, fp, lcsc, mpn, pinmap, asm) in design.PARTS.items():
        pins = pins_of(lib_syms[lid])
        xs = [p[1] for p in pins] + [0]
        ys = [p[2] for p in pins] + [0]
        lw = 22.0 if any(p[3] == 0 for p in pins) else 2.0     # label space left (pins pointing right)
        rw = 22.0 if any(p[3] == 180 for p in pins) else 2.0
        w = (max(xs) - min(xs)) + lw + rw + 10
        h = (max(ys) - min(ys)) + 18
        if x + w > XMAX:
            x, y, shelf_h = X0, y + shelf_h, 0.0
        ox = snap(x + lw - min(xs))
        oy = snap(y + 6 + max(ys))
        placed[ref] = (ox, oy, pins)
        x += w
        shelf_h = max(shelf_h, h)

    for ref, (lid, val, fp, lcsc, mpn, pinmap, asm) in design.PARTS.items():
        ox, oy, pins = placed[ref]
        pin_numbers = sorted({p[0] for p in pins})
        missing = [p for p in pin_numbers if p not in pinmap]
        extra = [p for p in pinmap if p not in pin_numbers]
        if missing or extra:
            raise SystemExit(f"{ref}: pins missing in design {missing}, unknown pins {extra}")
        dnp = asm == "DNP"
        inst = [Sym("symbol"), [Sym("lib_id"), lid], [Sym("at"), ox, oy, 0], [Sym("unit"), 1],
                [Sym("in_bom"), Sym("no" if asm == "PAD" else "yes")], [Sym("on_board"), Sym("yes")],
                [Sym("dnp"), Sym("yes" if dnp else "no")], [Sym("uuid"), uid()]]
        inst.append(prop("Reference", ref, ox, oy - 3.0))
        inst.append(prop("Value", val, ox, oy + 3.0))
        inst.append(prop("Footprint", fp, ox, oy, hide=True))
        inst.append(prop("Datasheet", "", ox, oy, hide=True))
        inst.append(prop("LCSC", lcsc or "", ox, oy, hide=True))
        inst.append(prop("MPN", mpn or "", ox, oy, hide=True))
        inst.append(prop("Assembly", asm, ox, oy, hide=True))
        for pn in pin_numbers:
            inst.append([Sym("pin"), pn, [Sym("uuid"), uid()]])
        inst.append([Sym("instances"), [Sym("project"), PROJECT,
                     [Sym("path"), "/" + ROOT_UUID, [Sym("reference"), ref], [Sym("unit"), 1]]]])
        items.append(inst)
        done = set()
        for (num, px, py, ang) in pins:
            sx, sy = round(ox + px, 4), round(oy - py, 4)
            if (sx, sy) in done:
                continue
            done.add((sx, sy))
            net = pinmap[num]
            if net is None:
                items.append([Sym("no_connect"), [Sym("at"), sx, sy], [Sym("uuid"), uid()]])
                continue
            # label text points away from the symbol body
            la, just = {0: (180, "right"), 180: (0, "left"), 90: (270, "right"), 270: (90, "left")}[ang % 360]
            items.append([Sym("label"), net, [Sym("at"), sx, sy, la], [Sym("fields_autoplaced")],
                          [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]], [Sym("justify"), Sym(just), Sym("bottom")]],
                          [Sym("uuid"), uid()]])

    # ---- power flags ----
    fx, fy = 300.0, 370.0
    for i, net in enumerate(design.PWR_FLAGS):
        ox, oy = fx + i * 25.4, fy
        items.append([Sym("symbol"), [Sym("lib_id"), "power:PWR_FLAG"], [Sym("at"), ox, oy, 0], [Sym("unit"), 1],
                      [Sym("in_bom"), Sym("yes")], [Sym("on_board"), Sym("yes")], [Sym("dnp"), Sym("no")],
                      [Sym("uuid"), uid()],
                      prop("Reference", "#FLG%02d" % (i + 1), ox, oy - 4, hide=True), prop("Value", "PWR_FLAG", ox, oy - 3),
                      prop("Footprint", "", ox, oy, hide=True), prop("Datasheet", "~", ox, oy, hide=True),
                      [Sym("pin"), "1", [Sym("uuid"), uid()]],
                      [Sym("instances"), [Sym("project"), PROJECT, [Sym("path"), "/" + ROOT_UUID,
                                          [Sym("reference"), "#FLG%02d" % (i + 1)], [Sym("unit"), 1]]]]])
        items.append([Sym("label"), net, [Sym("at"), ox, oy, 270], [Sym("fields_autoplaced")],
                      [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]], [Sym("justify"), Sym("right"), Sym("bottom")]],
                      [Sym("uuid"), uid()]])

    notes = [
        "M-Bot main board rev B - generated by gen_sch.py from design.py (do not edit by hand).",
        "Connectivity is by net labels placed on the pin ends. Block diagram and design notes: ../DESIGN.md",
        "Power: 4xAA (NiMH/alkaline, 3.6..6.6 V) -> J2 -> Q1 reverse-polarity P-FET -> VBAT -> Q2 load switch (SW1) -> VSYS -> DRV8833 VM.",
        "Logic: VSYS -D4-> VIN_LDO <-D5- VBUS (USB-C, programming only; no charging, no back-feed) -> HT7833 -> +3V3.",
        "Status LEDs: RED on GPIO20 (active high), GREEN on GPIO8 (active low, 10k pull-up keeps the boot strap high).",
    ]
    for i, t in enumerate(notes):
        items.append([Sym("text"), t, [Sym("at"), 20.32, 340.0 + i * 5.08, 0],
                      [Sym("effects"), [Sym("font"), [Sym("size"), 2.0, 2.0]], [Sym("justify"), Sym("left"), Sym("bottom")]],
                      [Sym("uuid"), uid()]])

    sch = [Sym("kicad_sch"), [Sym("version"), Sym("20230121")], [Sym("generator"), Sym("eeschema")],
           [Sym("uuid"), ROOT_UUID], [Sym("paper"), "A2"],
           [Sym("title_block"), [Sym("title"), "M-Bot main board"], [Sym("date"), "2026-12-21"], [Sym("rev"), "B"],
            [Sym("company"), "M-Bot project"], [Sym("comment"), 1, "Generated from electronics/kicad/design.py"]],
           [Sym("lib_symbols")] + [lib_syms[k] for k in used_ids]] + items + \
          [[Sym("sheet_instances"), [Sym("path"), "/", [Sym("page"), "1"]]]]
    with open(os.path.join(HERE, "mbot.kicad_sch"), "w") as f:
        f.write(sexp.dump(sch) + "\n")
    print("wrote mbot.kicad_sch with", len(design.PARTS), "parts")


def expand_stacked(e):
    """KiCad 9 writes stacked pins as one pin numbered "[1,2,36-53]"; KiCad 7 needs one pin per number."""
    for x in e:
        if isinstance(x, list) and x and x[0] == "symbol":
            expand_stacked(x)
    for i in range(len(e) - 1, -1, -1):
        x = e[i]
        if isinstance(x, list) and x and x[0] == "pin":
            num = find1(x, "number")
            if num[1].startswith("["):
                nums = []
                for part in num[1].strip("[]").split(","):
                    if "-" in part:
                        a, b = part.split("-"); nums += [str(n) for n in range(int(a), int(b) + 1)]
                    else:
                        nums.append(part)
                new = []
                for k, n in enumerate(nums):
                    p = copy.deepcopy(x)
                    find1(p, "number")[1] = n
                    if k:
                        p[1] = Sym("passive")
                        if Sym("hide") not in p:
                            p.insert(3, Sym("hide"))
                    new.append(p)
                e[i:i + 1] = new


def rebuild_mbot_lib(src):
    t = sexp.parse(open(src).read())
    s = [x for x in find(t, "symbol") if x[1] == "ESP32-C3-MINI-1"][0]
    s = sanitize(s)
    expand_stacked(s)
    for p in find(s, "property"):
        if p[1] == "Footprint":
            p[2] = "mbot:ESP32-C3-MINI-1"
    out = [Sym("kicad_symbol_lib"), [Sym("version"), Sym("20220914")], [Sym("generator"), Sym("mbot_gen")], s]
    open(os.path.join(HERE, "lib", "mbot.kicad_sym"), "w").write(sexp.dump(out) + "\n")


if __name__ == "__main__":
    if ESPRESSIF_SRC:
        rebuild_mbot_lib(ESPRESSIF_SRC)
    build()
