#!/usr/bin/python3
"""Print courtyard boxes (SPEC coords) and pairwise courtyard overlaps of mbot.kicad_pcb."""
import pcbnew, sys, os
b = pcbnew.LoadBoard(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mbot.kicad_pcb"))
box = {}
for fp in b.GetFootprints():
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    if cy.OutlineCount() == 0:
        bb = fp.GetBoundingBox(False, False)
    else:
        bb = cy.BBox()
    x0, x1 = pcbnew.ToMM(bb.GetLeft()) - 100, pcbnew.ToMM(bb.GetRight()) - 100
    y0, y1 = 150 - pcbnew.ToMM(bb.GetBottom()), 150 - pcbnew.ToMM(bb.GetTop())
    box[fp.GetReference()] = (x0, y0, x1, y1)
if "-v" in sys.argv:
    for r, (x0, y0, x1, y1) in sorted(box.items()):
        print(f"{r:5s} X {x0:6.2f}..{x1:6.2f}  Y {y0:6.2f}..{y1:6.2f}")
refs = sorted(box)
for i, a in enumerate(refs):
    for c in refs[i + 1:]:
        A, B = box[a], box[c]
        ox = min(A[2], B[2]) - max(A[0], B[0]); oy = min(A[3], B[3]) - max(A[1], B[1])
        if ox > 0.01 and oy > 0.01:
            print(f"OVERLAP {a}-{c}: {ox:.2f} x {oy:.2f} mm")
for r, (x0, y0, x1, y1) in box.items():
    if x0 < -0.01 or y0 < -0.01 or x1 > 70.01 or y1 > 50.01:
        print(f"OUTSIDE {r}: X {x0:.2f}..{x1:.2f} Y {y0:.2f}..{y1:.2f}")
