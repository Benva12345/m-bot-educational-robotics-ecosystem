#!/usr/bin/python3
"""Fabrication outputs for JLCPCB from the routed mbot.kicad_pcb:
   fab/gerber/*  + fab/mbot_gerbers.zip (Gerber X2 + Excellon, origin = SPEC rear-left corner)
   fab/mbot_bom_jlc.csv  (Comment, Designator, Footprint, LCSC Part #)   -- SMT parts only
   fab/mbot_cpl_jlc.csv  (Designator, Mid X, Mid Y, Layer, Rotation)    -- SMT parts only
   ../BOM.csv            full priced BOM incl. THT (hand-soldered) and off-board items
Rotation note: KiCad rotations are written unchanged; check the JLC DFM 3D preview, some packages need
an offset (typ. SOT-23/SOT-23-5/6, QFN, HTSSOP) -- see STATUS.md."""
import os, sys, csv, json, subprocess, zipfile, glob, collections
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design
FAB = os.path.join(HERE, "fab")
PCB = os.path.join(HERE, "mbot.kicad_pcb")
os.makedirs(os.path.join(FAB, "gerber"), exist_ok=True)
for f in glob.glob(os.path.join(FAB, "gerber", "*")):
    os.remove(f)
layers = "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
subprocess.run(["kicad-cli", "pcb", "export", "gerbers", "--layers", layers, "--subtract-soldermask",
                "--use-drill-file-origin", "-o", os.path.join(FAB, "gerber") + "/", PCB], check=True)
subprocess.run(["kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--drill-origin", "plot",
                "--excellon-separate-th", "--generate-map", "--map-format", "gerberx2",
                "-o", os.path.join(FAB, "gerber") + "/", PCB], check=True)
with zipfile.ZipFile(os.path.join(FAB, "mbot_gerbers.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob(os.path.join(FAB, "gerber", "*"))):
        z.write(f, os.path.basename(f))

board = pcbnew.LoadBoard(PCB)
ox, oy = 100.0, 150.0
fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
cpl = []
groups = collections.OrderedDict()
for ref, (lid, val, fpid, lcsc, mpn, pinmap, asm) in design.PARTS.items():
    if asm != "SMT":
        continue
    fp = fps[ref]
    p = fp.GetPosition()
    cpl.append([ref, "%.3fmm" % (pcbnew.ToMM(p.x) - ox), "%.3fmm" % (oy - pcbnew.ToMM(p.y)), "Top",
                "%g" % (fp.GetOrientationDegrees() % 360)])
    key = (val, fpid.split(":")[1], lcsc)
    groups.setdefault(key, []).append(ref)
with open(os.path.join(FAB, "mbot_cpl_jlc.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]); w.writerows(cpl)
with open(os.path.join(FAB, "mbot_bom_jlc.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for (val, fpn, lcsc), refs in groups.items():
        w.writerow([val, ",".join(refs), fpn, lcsc])
print("CPL", len(cpl), "SMT placements;", len(groups), "BOM lines")
