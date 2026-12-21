#!/usr/bin/python3
"""Print connector / interface-part data (SPEC coordinates) for INTERFACE.md from mbot.kicad_pcb."""
import pcbnew, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design
b = pcbnew.LoadBoard(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mbot.kicad_pcb"))
X = lambda v: pcbnew.ToMM(v.x) - 100
Y = lambda v: 150 - pcbnew.ToMM(v.y)
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    r = fp.GetReference()
    if not (r[0] in "JH" or r in ("SW1", "SW2", "BZ1", "D1", "D2", "D3", "U1") or r.startswith("TP")):
        continue
    pads = sorted(fp.Pads(), key=lambda p: (p.GetNumber(), X(p.GetPosition())))
    cx = sum(X(p.GetPosition()) for p in pads) / len(pads) if pads else X(fp.GetPosition())
    cy = sum(Y(p.GetPosition()) for p in pads) / len(pads) if pads else Y(fp.GetPosition())
    cy_box = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox(False, False)
    pins = []
    for p in pads:
        if p.GetNumber() and p.GetNumber()[0].isdigit() and len(pins) < 4 and r[0] == "J":
            pins.append(f"{p.GetNumber()}:{p.GetNetname()}@({X(p.GetPosition()):.2f},{Y(p.GetPosition()):.2f})")
    print(f"{r:5s} centre ({cx:6.2f},{cy:6.2f}) rot {fp.GetOrientationDegrees():5.0f}  courtyard X {pcbnew.ToMM(cy_box.GetLeft())-100:6.2f}..{pcbnew.ToMM(cy_box.GetRight())-100:6.2f} "
          f"Y {150-pcbnew.ToMM(cy_box.GetBottom()):6.2f}..{150-pcbnew.ToMM(cy_box.GetTop()):6.2f}  {' '.join(pins)}")
