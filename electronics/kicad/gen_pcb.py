#!/usr/bin/python3
"""Build mbot.kicad_pcb from the schematic netlist (mbot.net) + design.py placement.

Run with the system python that has KiCad 7's pcbnew module:  /usr/bin/python3 gen_pcb.py place|route|finish
  place  : footprints, nets, outline, holes, antenna keep-out, GND zones -> mbot.kicad_pcb + mbot.dsn
  route  : (external) freerouting reads mbot.dsn, writes mbot.ses   (see run_all.sh)
  finish : import mbot.ses (own importer; KiCad 7's ImportSpecctraSES needs the GUI), fill zones,
           run DRC (pcbnew.WriteDRCReport), save.
"""
import os, sys, math, re
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sexp, design
from sexp import find, find1

FPLIB = "/usr/share/kicad/footprints"
PCB = os.path.join(HERE, "mbot.kicad_pcb")
PLACED = os.path.join(HERE, "build", "placed.kicad_pcb")             # intermediate files
PLACED_NOZONE = os.path.join(HERE, "build", "placed_nozone.kicad_pcb")
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
OX, OY = 100.0, 150.0          # KiCad position of SPEC origin (rear-left corner)


def K(x, y):                   # SPEC (Y forward) -> KiCad (Y down)
    return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY - y))


def mm(v):
    return pcbnew.ToMM(v)


def load_fp(fpid):
    lib, name = fpid.split(":")
    path = os.path.join(HERE, "lib", "mbot.pretty") if lib == "mbot" else os.path.join(FPLIB, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit("footprint not found: " + fpid)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def netlist_pins():
    net = sexp.parse(open(os.path.join(HERE, "mbot.net")).read())
    res = {}
    for n in find(find1(net, "nets"), "net"):
        name = find1(n, "name")[1].lstrip("/")
        for nd in find(n, "node"):
            res[(find1(nd, "ref")[1], find1(nd, "pin")[1])] = name
    return res


def place():
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(2)
    ds = board.GetDesignSettings()
    ds.m_TrackMinWidth = pcbnew.FromMM(0.15)
    ds.m_MinClearance = pcbnew.FromMM(0.15)
    ds.m_ViasMinSize = pcbnew.FromMM(0.5)
    ds.m_MinThroughDrill = pcbnew.FromMM(0.3)
    ds.m_CopperEdgeClearance = pcbnew.FromMM(0.3)
    ds.m_HoleClearance = pcbnew.FromMM(0.25)
    ds.SetAuxOrigin(K(0, 0)); ds.SetGridOrigin(K(0, 0))      # fab outputs use the SPEC origin
    nc = ds.m_NetSettings.m_DefaultNetClass
    nc.SetClearance(pcbnew.FromMM(0.2)); nc.SetTrackWidth(pcbnew.FromMM(0.2))
    nc.SetViaDiameter(pcbnew.FromMM(0.6)); nc.SetViaDrill(pcbnew.FromMM(0.3))

    pins = netlist_pins()
    nets = {}
    for name in sorted(set(pins.values())):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        nets[name] = ni

    for ref, (lid, val, fpid, lcsc, mpn, pinmap, asm) in design.PARTS.items():
        fp = load_fp(fpid)
        fp.SetReference(ref)
        fp.SetValue(val)
        board.Add(fp)
        mode, x, y, rot = design.PLACE[ref]
        fp.SetPosition(pcbnew.VECTOR2I(0, 0))
        fp.SetOrientationDegrees(rot)
        if mode == "c":
            xs = [p.GetPosition().x for p in fp.Pads()]
            ys = [p.GetPosition().y for p in fp.Pads()]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            t = K(x, y)
            fp.SetPosition(pcbnew.VECTOR2I(int(t.x - cx), int(t.y - cy)))
        else:
            fp.SetPosition(K(x, y))
        for pad in fp.Pads():
            n = pins.get((ref, pad.GetNumber()))
            if n and not n.startswith("unconnected-"):
                pad.SetNet(nets[n])
        r = fp.Reference()
        r.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8)))
        r.SetTextThickness(pcbnew.FromMM(0.12))
        fp.Value().SetVisible(False)
        if asm == "THT" or asm == "PAD":
            pass
        if asm == "DNP":
            fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        if asm == "PAD":
            fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)

    # vias in exposed pads (JLC-friendly 0.3 mm drill)
    for ref, offs in design.EP_VIAS.items():
        cx, cy = design.PLACE[ref][1], design.PLACE[ref][2]
        for dx, dy in offs:
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(K(cx + dx, cy + dy)); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3))
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(nets["GND"])
            board.Add(v)

    # fixed pre-routes (design.PREROUTE_*)
    for net, x, y in design.PREROUTE_VIAS:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(K(x, y)); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(nets[net])
        board.Add(v)
    for net, layer, w, pts in design.PREROUTE_TRACKS:
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(K(*a)); t.SetEnd(K(*b)); t.SetWidth(pcbnew.FromMM(w))
            t.SetLayer({"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}[layer]); t.SetNet(nets[net])
            board.Add(t)

    # mounting holes
    for i, (x, y) in enumerate(design.MOUNTING_HOLES):
        fp = load_fp("MountingHole:MountingHole_3.2mm_M3")
        fp.SetReference("H%d" % (i + 1)); fp.SetPosition(K(x, y)); fp.Reference().SetVisible(False)
        board.Add(fp)

    # outline (1 mm corner radius not needed; plain rectangle)
    pts = [(0, 0), (design.BOARD_W, 0), (design.BOARD_W, design.BOARD_H), (0, design.BOARD_H)]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(K(*a)); s.SetEnd(K(*b))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1))
        board.Add(s)

    # antenna keep-out on both copper layers (rule area: no tracks, vias, pads, pours)
    x0, y0, x1, y1 = design.ANTENNA_KEEPOUT
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu)
    z.SetLayerSet(ls)
    z.SetZoneName("ANTENNA_KEEPOUT")
    ol = z.Outline(); ol.NewOutline()
    # extend 1 mm past whichever board edge the keep-out touches
    y0e = y0 - 1 if y0 <= 0 else y0
    y1e = y1 + 1 if y1 >= design.BOARD_H else y1
    for (x, y) in [(x0, y0e), (x1, y0e), (x1, y1e), (x0, y1e)]:
        ol.Append(K(x, y))
    board.Add(z)

    export_dsn(board)          # before the pours: freerouting treats pours as obstacles
    board.Save(PLACED_NOZONE)
    # GND pours, both layers
    for layer, prio in ((pcbnew.F_Cu, 0), (pcbnew.B_Cu, 0)):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer); z.SetNet(nets["GND"]); z.SetAssignedPriority(prio)
        z.SetLocalClearance(pcbnew.FromMM(0.3)); z.SetMinThickness(pcbnew.FromMM(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
        z.SetThermalReliefGap(pcbnew.FromMM(0.3)); z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.4))
        z.SetZoneName("GND_" + ("F" if layer == pcbnew.F_Cu else "B"))
        ol = z.Outline(); ol.NewOutline()
        for (x, y) in pts:
            ol.Append(K(x, y))
        board.Add(z)

    # board texts
    for txt, x, y, layer, size in [("M-Bot rev B", 8.0, 30.0, pcbnew.F_SilkS, 1.2),
                                   ("M-Bot main board rev B  2026-12", 35.0, 25.0, pcbnew.B_SilkS, 1.2),
                                   ("ON", 9.5, 1.2, pcbnew.F_SilkS, 0.8), ("OFF", 18.5, 1.2, pcbnew.F_SilkS, 0.8)]:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt); t.SetPosition(K(x, y)); t.SetLayer(layer)
        t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
        t.SetTextThickness(pcbnew.FromMM(0.15))
        if layer == pcbnew.B_SilkS:
            t.SetMirrored(True)
        board.Add(t)

    board.Save(PCB)
    board.Save(PLACED)
    print("placed", len(design.PARTS), "parts")


ROUTE_CLASSES = {
    # pass 1: power nets at a minimum width that still leaves routing room (widen() grows them to 0.8/1.0 later)
    # (rev A1: rails 0.5 / 3V3 0.25; rev B: rails 0.5 / 3V3 0.3; rev B1: + motor nets 0.35 -- 5 settings tried)
    1: [("PWRHI", ["VBUS", "VBAT", "BAT_RAW", "VIN_LDO", "VSYS"], 0.5, "Via[0-1]_800:400_um"),
        ("PWRMOT", ["ML_OUT1", "ML_OUT2", "MR_OUT1", "MR_OUT2", "ML_ISEN", "MR_ISEN", "ML_ISEN_M", "MR_ISEN_M"], 0.35, "Via[0-1]_800:400_um"),
        ("P3V3", ["+3V3"], 0.3, "Via[0-1]_600:300_um")],
    # pass 2: completes the board starting from pass-1 wiring; any non-GND wiring may be ripped up and is then
    # rerouted at these (narrower) widths; widen() afterwards grows rail tracks wherever clearance allows
    2: [("PWRHI", ["VBUS", "VBAT", "BAT_RAW", "VIN_LDO", "VSYS"], 0.5, "Via[0-1]_800:400_um"),
        ("PWRMOT", ["ML_OUT1", "ML_OUT2", "MR_OUT1", "MR_OUT2", "ML_ISEN", "MR_ISEN", "ML_ISEN_M", "MR_ISEN_M"], 0.3, "Via[0-1]_800:400_um"),
        ("P3V3", ["+3V3"], 0.3, "Via[0-1]_600:300_um")],
}


def export_dsn(board, path=None, pass_no=1):
    dsn = path or os.path.join(HERE, "mbot.dsn")
    if not pcbnew.ExportSpecctraDSN(board, dsn):
        raise SystemExit("DSN export failed")
    txt = open(dsn).read()
    classes = ROUTE_CLASSES[min(pass_no, 2)]
    special = [n for c in classes for n in c[1]]
    k0 = txt.find("(class kicad_default")
    k1 = txt.find("(circuit", k0)
    head = txt[k0:k1]
    for n in special:
        head = re.sub(r'(?<=\s)%s(?=\s)' % re.escape(n), " ", head)
    txt = txt[:k0] + head + txt[k1:]
    if pass_no == 1:
        txt = txt.replace("(type route)", "(type protect)")   # EP vias
    else:
        # pass 2: keep pass-1 rail wiring (wide) fixed; signal and motor wiring may be ripped up and rerouted
        keep = {"GND", "VBUS"} if pass_no == 2 else {"GND"}   # GND: EP vias; VBUS: USB-C pre-route
        txt = re.sub(r'\(net "?([^\s")]+)"?\)\(type route\)',
                     lambda m: m.group(0).replace("route", "protect") if m.group(1) in keep else m.group(0), txt)
    txt = txt.replace('(padstack "Via[0-1]_600:300_um"', '(padstack "Via[0-1]_800:400_um"\n      (shape (circle F.Cu 800 0 0))\n      (shape (circle B.Cu 800 0 0))\n      (attach off)\n    )\n    (padstack "Via[0-1]_600:300_um"', 1)
    txt = txt.replace('(via "Via[0-1]_600:300_um")', '(via "Via[0-1]_600:300_um" "Via[0-1]_800:400_um")', 1)
    cls = ""
    for name, nets, w, via in classes:
        present = [n for n in nets if re.search(r'\(net "?%s"?\s' % re.escape(n), txt)]
        cls += '    (class %s %s\n      (circuit (use_via "%s"))\n      (rule (width %d) (clearance 200))\n    )\n' % (
            name, " ".join('"%s"' % n for n in present), via, int(w * 1000))
    i = txt.rfind("(wiring")
    j = txt.rfind(")", 0, i)
    txt = txt[:j] + cls + txt[j:]
    open(dsn, "w").write(txt)


def clear_tracks(board):
    for t in list(board.GetTracks()):
        board.Remove(t)


def mid():
    """after pass 1: board + pass-1 wiring -> mbot_p2.dsn (pass-1 wiring protected)"""
    board = pcbnew.LoadBoard(PLACED_NOZONE)
    import_ses(board, os.path.join(HERE, "mbot_p1.ses"))
    export_dsn(board, os.path.join(HERE, "mbot_p2.dsn"), 2)


def mid3():
    """optional pass 3: board + pass-2 wiring -> mbot_p3.dsn with nothing but GND protected, so Freerouting
    can rip up and reroute around the last open connections"""
    board = pcbnew.LoadBoard(PLACED_NOZONE)
    import_ses(board, os.path.join(HERE, "mbot.ses"))
    export_dsn(board, os.path.join(HERE, "mbot_p3.dsn"), 3)


def import_ses(board, ses):
    """Minimal Specctra session importer: wires and vias of 'network_out'."""
    t = sexp.parse(open(ses).read())
    routes = find1(t, "routes")
    res = find1(routes, "resolution")
    div = float(res[2])                                    # units per mil/um
    unit = str(res[1])
    scale = {"um": 1e-3, "mil": 0.0254, "mm": 1.0, "inch": 25.4}[unit] / div   # -> mm
    netcodes = {}
    layers = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
    # Specctra Y axis points up; KiCad's DSN export negates Y
    ntr = nvia = 0
    existing = {(round(pcbnew.ToMM(t.GetPosition().x), 3), round(-pcbnew.ToMM(t.GetPosition().y), 3))
                for t in board.GetTracks() if t.GetClass() == "PCB_VIA"}
    def tkey(layer, a, b):
        a = (round(a[0], 3), round(a[1], 3)); b = (round(b[0], 3), round(b[1], 3))
        return (layer,) + (a + b if a <= b else b + a)
    seen = {tkey(t.GetLayer(), (pcbnew.ToMM(t.GetStart().x), -pcbnew.ToMM(t.GetStart().y)),
                 (pcbnew.ToMM(t.GetEnd().x), -pcbnew.ToMM(t.GetEnd().y)))
            for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"}
    for net in find(find1(routes, "network_out"), "net"):
        name = str(net[1])
        ni = board.FindNet(name)
        for w in find(net, "wire"):
            path = find1(w, "path")
            layer = layers[str(path[1])]
            width = float(path[2]) * scale
            coords = [float(v) * scale for v in path[3:]]
            pts = list(zip(coords[0::2], coords[1::2]))
            for a, b in zip(pts, pts[1:]):
                k = tkey(layer, a, b)
                if k in seen or k[1:3] == k[3:5]:            # pre-routes come back from Freerouting; skip copies
                    continue
                seen.add(k)
                tr = pcbnew.PCB_TRACK(board)
                tr.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]), pcbnew.FromMM(-a[1])))
                tr.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(b[0]), pcbnew.FromMM(-b[1])))
                tr.SetWidth(pcbnew.FromMM(width)); tr.SetLayer(layer)
                if ni: tr.SetNet(ni)
                board.Add(tr); ntr += 1
        for v in find(net, "via"):
            key = (round(float(v[2]) * scale, 3), round(float(v[3]) * scale, 3))
            if key in existing:
                continue
            m = re.search(r"_(\d+):(\d+)_um", str(v[1]))
            dia, drill = (int(m.group(1)) / 1000, int(m.group(2)) / 1000) if m else (0.6, 0.3)
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(float(v[2]) * scale), pcbnew.FromMM(-float(v[3]) * scale)))
            via.SetWidth(pcbnew.FromMM(dia)); via.SetDrill(pcbnew.FromMM(drill))
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            if ni: via.SetNet(ni)
            board.Add(via); nvia += 1
    print("imported", ntr, "track segments,", nvia, "vias")


def widen(board):
    """Widen power tracks as far as clearance allows (freerouting routes them narrow to reach fine-pitch pads)."""
    targets = {n: design.NETCLASS_POWER[1] for n in design.NETCLASS_POWER[0]}
    targets.update({n: design.NETCLASS_3V3[1] for n in design.NETCLASS_3V3[0]})
    clr = pcbnew.FromMM(0.2)
    edge = pcbnew.FromMM(0.35)
    bx = board.GetBoardEdgesBoundingBox()
    obst = {pcbnew.F_Cu: [], pcbnew.B_Cu: []}
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            for L in obst:
                if pad.IsOnLayer(L):
                    obst[L].append(pad)
    tracks = list(board.GetTracks())
    for t in tracks:
        for L in obst:
            if t.IsOnLayer(L):
                obst[L].append(t)
    stats = {}
    for t in tracks:
        if t.GetClass() != "PCB_TRACK" or t.GetNetname() not in targets:
            continue
        L = t.GetLayer()
        w0 = t.GetWidth()
        best = w0
        for w in sorted({targets[t.GetNetname()], 0.8, 0.6, 0.5, 0.4, 0.3}, reverse=True):
            W = pcbnew.FromMM(w)
            if W <= w0:
                break
            t.SetWidth(W)
            bb = t.GetBoundingBox()
            if bb.GetLeft() < bx.GetLeft() + edge or bb.GetRight() > bx.GetRight() - edge or \
               bb.GetTop() < bx.GetTop() + edge or bb.GetBottom() > bx.GetBottom() - edge:
                continue
            bb.Inflate(clr)
            sh = t.GetEffectiveShape(L)
            ok = True
            for o in obst[L]:
                if o is t or o.GetNetCode() == t.GetNetCode():
                    continue
                if not bb.Intersects(o.GetBoundingBox()):
                    continue
                if sh.Collide(o.GetEffectiveShape(L), clr):
                    ok = False
                    break
            if ok:
                best = W
                break
        t.SetWidth(best)
        n = t.GetNetname()
        stats.setdefault(n, []).append((pcbnew.ToMM(best), pcbnew.ToMM(t.GetLength())))
    print("net        min_w  width-weighted (mm)   length@min")
    for n, v in sorted(stats.items()):
        mn = min(w for w, l in v)
        tot = sum(l for w, l in v)
        avg = sum(w * l for w, l in v) / tot
        lmin = sum(l for w, l in v if w == mn)
        print(f"{n:9s} {mn:5.2f}  {avg:5.2f}   {lmin:5.1f} mm of {tot:5.1f} mm")
    return stats


def finish():
    board = pcbnew.LoadBoard(PLACED)
    import_ses(board, os.path.join(HERE, "mbot.ses"))
    widen(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(PCB)
    drc(quiet=True)
    # complete what Freerouting left open (see patch_route.py), then re-check
    import patch_route
    board = pcbnew.LoadBoard(PCB)
    for ln in patch_route.complete_all(board):
        print("patch_route:", ln)
    # drop pre-route vias the router did not use on the far side (non-GND vias touching only one layer)
    board.BuildConnectivity()
    conn = board.GetConnectivity()
    for v in [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() != "GND"]:
        layers = {x.GetLayer() for x in conn.GetConnectedTracks(v)}
        pads = list(conn.GetConnectedPads(v))
        if len(layers) <= 1 and not pads:
            print("removed one-sided via %s at (%.2f, %.2f)" % (v.GetNetname(), pcbnew.ToMM(v.GetPosition().x) - 100,
                                                                150 - pcbnew.ToMM(v.GetPosition().y)))
            board.Delete(v)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(PCB)
    drc()


def drc(quiet=False):
    # zones are filled before every save; refilling here made KiCad 7's Python DRC report the wrong item
    # pairs for 'unconnected_items' (stale ratsnest), so the board is checked exactly as saved.
    board = pcbnew.LoadBoard(PCB)
    rpt = os.path.join(HERE, "drc.rpt")
    pcbnew.WriteDRCReport(board, rpt, pcbnew.EDA_UNITS_MILLIMETRES, True)
    if not quiet:
        print(open(rpt).read()[-3000:])


if __name__ == "__main__":
    {"place": place, "mid": mid, "mid3": mid3, "finish": finish, "drc": drc}[sys.argv[1]]()
