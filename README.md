# M-Bot — Educational Robotics Ecosystem (Gen 1)

A 3D-printed, BLE-controlled robot for children aged 8–14 (Mars rover or tractor body on one shared chassis, optional claw add-on), with a cross-platform app, Blockly programming, child-safe accounts and cloud progress sync.

Start with **[SPEC.md](SPEC.md)**, the single source of truth for interfaces, and **[docs/DECISIONS.md](docs/DECISIONS.md)**, which explains why each technology was chosen.

See the robot in 3D: **[docs/viewer/](docs/viewer/)** is an interactive parts explorer (rotate, hide or isolate parts, explode, lift the claw), and **[docs/video/](docs/video/)** has the presentation video.

| Folder | Contents |
|---|---|
| `mechanical/` | Parametric OpenSCAD sources, STL files, renders, printing and assembly guide |
| `electronics/` | KiCad project, Gerbers, BOM, design calculations, compatibility audit |
| `firmware/` | ESP32-C3 firmware (Arduino + NimBLE), host tests, BLE QC test tool |
| `app/` | React/TypeScript PWA + Capacitor (Android/iOS), Blockly, demo mode |
| `backend/` | Supabase migrations (schema + RLS + RPCs), Edge Functions, setup guide |
| `content/` | Curriculum JSON (levels, activities, achievements) + validator |
| `business/` | Price research, cost model, business plan |
| `docs/` | Decisions, safety and EU compliance, manufacturing and QC, integration report |

Every folder has a `STATUS.md` listing what is done, what has been verified, and what is still open.

## Current status (Gen 1, PCB rev B2)
Everything is designed, but no physical prototype has been built yet. **[docs/INTEGRATION.md](docs/INTEGRATION.md)** lists what was verified with tools, what still needs hardware, and the ranked open issues. Antenna clearance is resolved (rev A1). The €40 target is met on paper: **€29.75 per robot** (rover body) at a batch of 5 with PCBs ordered 30 at a time (€40.56 with a 5-board order). See `business/COSTS.md`. Prices are estimates until real parts are bought.

Try the app right away in demo mode (simulated robot, local progress):

```bash
cd app && npm install && npm run dev
```
