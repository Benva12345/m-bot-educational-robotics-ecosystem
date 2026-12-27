# M-Bot parts explorer

An interactive 3D viewer of the rover and the claw add-on (`index.html`, built on three.js 0.170).

- Rotate, zoom and pan. Click a part to see what it does, its material, filament mass and print time.
- The parts table hides or shows each part or a whole group (eye button), or shows only one part (target button).
- **Explode** pulls the assembly apart. **Ghost hidden parts** shows hidden parts as faint outlines.
- **Claw add-on** fits the claw and removes the bumper, which it replaces. **Claw lift** moves the arm through its 75° travel. The fingers close as they leave the cam.
- Keys: H hides the selected part, Esc clears, A shows all.

`parts/` holds the STL files exported from the OpenSCAD assemblies in their assembled positions. `pcb.jpg` is the board texture, made from the KiCad layers.

Run it locally (it loads its files by relative path, so it needs a web server):

```bash
cd docs/viewer && python3 -m http.server 8000
```

Then open http://localhost:8000.
