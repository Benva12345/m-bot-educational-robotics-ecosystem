#!/usr/bin/env python3
"""M-Bot per-robot cost model (rev B: 4xAA, no on-board charger). Run: python3 cost_model.py -> COSTS.md
PCBA parts are read from ../electronics/BOM.csv. If that file still holds the rev A charger (BQ24075 U2), the
rev B transform below is applied automatically; once electronics publishes the rev B BOM the transform is a no-op.
Prices of kit parts: prices.csv (verified|ESTIMATE)."""
import csv, os

# ---------------- PARAMETERS ----------------
VAT = 0.21                  # Lithuania/EU standard rate
VAT_RECLAIMABLE = False     # base: VAT not reclaimed (gross costs). A reclaimed row is shown too.
USD_EUR = 0.92              # ESTIMATE
BASE_BATCH = 5
PCB_ORDER_QTY = 30          # boards per JLC order (one order covers 6 batches of 5); per-robot share = 1/PCB_ORDER_QTY
INCLUDE_AA_CELLS = False    # cells sold separately / bought by user; scenarios show both
AA_CELLS_EUR = 1.80         # 4 x alkaline from 48-pack (Energizer, galaxus.at EUR 0.43-0.50/cell)  [NiMH cheap 5.00 ESTIMATE, Eneloop 25.85 RS]
# filament (mechanical/PRINTING.md): PETG 138 g + PLA+ 99 g + TPU 20 g, prices EUR/kg incl. VAT
# body variants on the shared chassis: (PETG g, PLA g, TPU g, print hours), PrusaSlicer
BODIES = {"rover": (137.1, 97.5, 20.6, 26.0),    # mechanical/rover/README.md (255.1 g, 26.0 h)
          "tractor": (123, 87, 20, 22.8)}        # mechanical rev B PRINTING.md (230 g, 22.8 h)
BODY = "rover"                                   # main product body
PETG_G, PLA_G, TPU_G = BODIES[BODY][:3]
PETG_KG, PLA_KG, TPU_KG = 17.90, 12.99, 31.99
SCRAP = 0.10
PRINT_HOURS, MACHINE_EUR_H = BODIES[BODY][3], 0.12     # machine rate is an ESTIMATE (energy+wear)
SPARE_PCT = 0.05
PACKAGING_EUR = 1.50        # ESTIMATE
INCLUDE_USB_CABLE, USB_CABLE_EUR = False, 1.50
# kit parts, EUR per piece incl. VAT/shipping (AliExpress-class values are ESTIMATE, see prices.csv)
BATT_BOX_EUR = 1.85         # 4xAA box with cover+switch, melopero.com (verified snapshot); AliExpress est. ~0.9
MOTOR_EUR = 1.20            # ESTIMATE, TT 1:48 in 10-packs
ULTRASONIC_EUR = 1.30       # ESTIMATE from HC-SR04P 5-pack $5.84 (reach.dog)
LINE_MODULE_EUR, N_LINE = 0.50, 2   # ESTIMATE TCRT5000 module
BALL_EUR = 0.25             # ESTIMATE 12.7 mm POM ball
SCREW_EUR, SCREWS = 0.025, 16       # ESTIMATE M3 self-tapping assortment
XH_CABLE_EUR, XH_CABLES = 0.20, 6   # ESTIMATE pre-crimped XH 10-packs (EU retail 0.63-0.87)
PARTS_ATTRITION = 0.05
# JLCPCB Economic PCBA (verified, jlcpcb.com/help/article/pcb-assembly-price)
JLC_SETUP, JLC_STENCIL, JLC_FEEDER = 8.18, 1.53, 3.07
JLC_JOINT_SMT = 0.0016
SMT_JOINTS = 150            # ESTIMATE (rev B fewer parts)
PCB_BARE_USD = {5: 2.0, 30: 9.0, 50: 12.0, 500: 90.0}     # ESTIMATE
SHIP_USD = {5: 22.0, 30: 35.0, 50: 45.0, 500: 180.0}      # ESTIMATE express to EU
DISBURSE_EUR, CUSTOMS_FLAT_EUR = 12.0, 3.0                # ESTIMATE per parcel
VOLUME_FACTOR = {5: 1.00, 30: 0.95, 50: 0.88, 500: 0.75} # ESTIMATE
DATE = "2026-12-27"

# ---------------- ARM_MODULE (add-on: 1 servo gripper/arm on the expansion header) ----------------
SERVO_EUR = {"SG90 (plastic gear)": 1.60, "MG90S (metal gear, recommended)": 2.65}  # per pc from 10-packs, eBay.de snippets
ARM_DIODE_USD, ARM_CAP_USD = 0.0878, 0.0986  # LCSC C2459 1N5401 @10 (fetched); C494548 1000uF 10V @5 (electronics/BOM.csv); ex VAT
ARM_RES_EUR = 0.02          # ESTIMATE 1 kOhm axial resistor, signal line
ARM_CABLE_EUR = 0.40        # ESTIMATE XH 4-pin pigtail + 3-pin servo header + heat-shrink
ARM_FIL_G, ARM_ROCK_G = 22.7, 3.0             # mechanical slicer figures (arm + Mars rock), priced as PETG
ARM_PRINT_H = (2*60 + 52 + 14) / 60      # arm 2 h 52 min + rock 14 min
ARM_HARDWARE_EUR = 0.10     # ESTIMATE 3 x M3 screws + rubber band
ARM_PACK_EUR = 0.40         # ESTIMATE bag + label
ARM_MIN, LABOUR_EUR_H = 5, 15.0                 # technician minutes; ESTIMATE labour rate
ARM_RETAIL_EUR = 16.90      # incl. VAT

def arm_cost(servo_eur, labour=True):
    k = nv()
    r = {"Servo": servo_eur * k,
         "1N5401 diode + 1000 uF capacitor + 1 k resistor": (ARM_DIODE_USD + ARM_CAP_USD) * USD_EUR * vat_mult() + ARM_RES_EUR * k,
         "Adapter cable": ARM_CABLE_EUR * k,
         "Filament (+10% scrap) and machine time": (ARM_FIL_G + ARM_ROCK_G) * PETG_KG / 1000 * (1 + SCRAP) * k + ARM_PRINT_H * MACHINE_EUR_H * (1 + SCRAP),
         "Screws + rubber band": ARM_HARDWARE_EUR * k,
         "Packaging": ARM_PACK_EUR * k}
    r["Spare allowance (5%)"] = SPARE_PCT * (sum(r.values()) - r["Filament (+10% scrap) and machine time"])
    if labour: r["Assembly labour (%d min)" % ARM_MIN] = ARM_MIN / 60 * LABOUR_EUR_H
    return r

def arm_section():
    a, b = [arm_cost(v) for v in SERVO_EUR.values()]
    L = ["\n## ARM_MODULE add-on (per module, batch of 5; VAT not reclaimed; servos bought as 10-pack, spares stay in stock)\n",
         "| Item | " + " | ".join(SERVO_EUR) + " |\n|---|---:|---:|"]
    L += [f"| {k} | {f(a[k])} | {f(b[k])} |" for k in a]
    ta, tb = sum(a.values()), sum(b.values()); net = ARM_RETAIL_EUR / (1 + VAT)
    L.append(f"| **Total** | {f(ta)} | {f(tb)} |")
    L.append(f"| Gross margin at EUR {f(ARM_RETAIL_EUR)} incl. VAT (net {f(net)}) | {(1-ta/net)*100:.0f}% | {(1-tb/net)*100:.0f}% |")
    L.append(f"\nBatch of 5 modules (MG90S): EUR {f(tb*5)}. Order-level shipping not included. **Recommendation: MG90S** - children force the arm by hand, which strips plastic gears; extra cost about EUR {f(tb-ta)}. "
             "Electronics (AUDIT.md): the 1N5401 keeps fresh alkaline at <= 5.9 V at the servo; 1.2 A worst-case stall can brown out unless packs are full NiMH, so firmware must sequence arm and drive. Clone MG90S quality varies - test each.")
    return L

# ---------------- BOM ----------------
def _cat(ref):
    r = ref.split(",")[0]
    if r == "U1": return "Microcontroller"
    if r == "U4" or r.startswith("RS") or r == "R19": return "Motor driver"
    if r in ("U2", "R3", "R4", "R5", "D2"): return "Charging system"
    if r == "J1": return "Other"
    if r.startswith("J"): return "Connectors"
    return "Other"

# rev B transform (applied only while BOM.csv still contains the rev A charger U2)
REVB_DROP = {"U2", "R3", "R4", "R5", "D2", "U5", "U6", "D3"}   # charger+NTC divider, USB ESD IC (extended), level shifter, RGB LED
REVB_ADD = [  # (name, cat, qty, unit USD, jlc smt extended?)
    ("2x basic LED (power/status) + 2 resistors", "Other", 2, 0.02, False),
]
REVB_SWAP = {"SW1": ("SS12D07 slide switch (THT, hand-soldered)", 0.05),            # ESTIMATE, LCSC C22435633 $0.0197@20
             "U3": ("AMS1117-3.3 basic LDO (ESTIMATE, verify dropout/EN at 4xAA)", 0.07)}

def load_bom():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "electronics", "BOM.csv")
    rows = list(csv.DictReader(open(path)))
    revA = any(r["ref"].split(",")[0] == "U2" for r in rows)
    bom = []
    for r in rows:
        asm = r.get("assembly") or ""
        if not asm or asm.startswith(("off-board", "do not")): continue
        if "add-on" in asm or r["ref"].startswith("ADD-ON"): continue   # optional modules are costed in their own section (ARM_MODULE), not per robot
        ref0 = r["ref"].split(",")[0]
        name, price = r["value"], float(r["ext_price_usd"] or 0)
        ext = asm == "JLC SMT" and r["jlc_library"] == "extended"
        if revA:
            if ref0 in REVB_DROP: continue
            if ref0 in REVB_SWAP:
                name, price = REVB_SWAP[ref0]; ext = False
        cat = _cat(r["ref"])
        if cat == "Charging system" and not revA: cat = "Other"   # rev B reuses refs R3-R5/D2 for non-charger parts
        bom.append((name, cat, 1, price, ext))
    if revA: bom += REVB_ADD
    return bom, revA
BOM, TRANSFORMED = load_bom()

def vat_mult(): return 1.0 if VAT_RECLAIMABLE else 1 + VAT
def nv(): return 1.0 if not VAT_RECLAIMABLE else 1 / (1 + VAT)

def pcba(batch, order):
    """Per-robot PCBA numbers. Parts scale with the batch; fixed order fees are shared by `order` boards."""
    key = order if order in PCB_BARE_USD else max(k for k in PCB_BARE_USD if k <= order)
    vf, m = VOLUME_FACTOR.get(batch, 1.0), vat_mult()
    parts, ext = {}, 0
    for name, cat, q, p, e in BOM:
        parts[cat] = parts.get(cat, 0) + q * p * (1 + PARTS_ATTRITION) * vf
        ext += 1 if e else 0
    fees_usd = JLC_SETUP + JLC_STENCIL + ext * JLC_FEEDER + SMT_JOINTS * order * JLC_JOINT_SMT
    fixed_eur = (PCB_BARE_USD[key] + fees_usd + SHIP_USD[key]) * USD_EUR * m + (DISBURSE_EUR + CUSTOMS_FLAT_EUR)
    out = {c: v * USD_EUR * m for c, v in parts.items()}
    out["PCB"] = fixed_eur / order
    out["_ext"], out["_fees_usd"], out["_fixed_eur"] = ext, fees_usd, fixed_eur
    return out

def robot_cost(batch=BASE_BATCH, order=None, cells=None):
    order = order or max(PCB_ORDER_QTY, batch) if batch == BASE_BATCH else (order or batch)
    cells = INCLUDE_AA_CELLS if cells is None else cells
    vf, k = VOLUME_FACTOR.get(batch, 1.0), nv()
    p = pcba(batch, order)
    r = {}
    r["Microcontroller"] = p.get("Microcontroller", 0)
    r["Motors"] = 2 * MOTOR_EUR * vf * k
    r["Motor driver"] = p.get("Motor driver", 0)
    r["Battery (4xAA box" + (" + cells)" if cells else ", cells excluded)")] = (BATT_BOX_EUR + (AA_CELLS_EUR if cells else 0)) * vf * k
    if p.get("Charging system"): r["Charging system (rev A only)"] = p["Charging system"]
    r["Sensors"] = (ULTRASONIC_EUR + N_LINE * LINE_MODULE_EUR) * vf * k
    r["PCB (bare + JLC fees + shipping + import, share of order)"] = p["PCB"]
    fil = (PETG_G * PETG_KG + PLA_G * PLA_KG + TPU_G * TPU_KG) / 1000 * (1 + SCRAP) * k + PRINT_HOURS * MACHINE_EUR_H * (1 + SCRAP)
    r["Filament (incl. 10% scrap + machine time)"] = fil
    r["Wheels (POM ball caster; wheels/tyres printed)"] = BALL_EUR * vf * k
    r["Screws"] = SCREW_EUR * SCREWS * vf * k
    r["Connectors (XH headers + cables)"] = p.get("Connectors", 0) + XH_CABLE_EUR * XH_CABLES * vf * k
    r["Other (LDO, LEDs, switch, piezo, USB-C, passives, packaging)"] = p.get("Other", 0) + PACKAGING_EUR * k + (USB_CABLE_EUR * k if INCLUDE_USB_CABLE else 0)
    spare = SPARE_PCT * (sum(r.values()) - fil)
    r["Spare-parts allowance (5%)"] = spare
    r["TOTAL"] = sum(r.values())
    return r, p

def total(batch=BASE_BATCH, order=None, cells=None, reclaim=None, **ov):
    global VAT_RECLAIMABLE
    saved_v = VAT_RECLAIMABLE
    g = globals(); saved = {k: g[k] for k in ov}
    if reclaim is not None: VAT_RECLAIMABLE = reclaim
    g.update(ov)
    try: return robot_cost(batch, order, cells)[0]["TOTAL"]
    finally:
        VAT_RECLAIMABLE = saved_v; g.update(saved)

f = lambda x: f"{x:.2f}"

def main():
    L = []; w = L.append
    base, p = robot_cost(BASE_BATCH)
    w("# M-Bot cost model, rev B (generated by `cost_model.py`; do not edit by hand)\n")
    w(f"Date {DATE}. VAT {VAT*100:.0f}% (Lithuania/EU), base = **not reclaimed (gross)**, USD/EUR {USD_EUR} (ESTIMATE). Rev B: 4xAA box, no on-board charger, no RGB LED/level shifter, USB-C kept for flashing. "
      f"BOM source: `electronics/BOM.csv` ({'rev A file + rev B transform applied (drop charger/RGB/level shifter/USB ESD, basic LDO, SS12D07 switch)' if TRANSFORMED else 'rev B file, read as is'}). "
      f"JLC extended SMT part types: {p['_ext']} (target <= 3). Filament PETG {PETG_G} g + PLA {PLA_G} g + TPU {TPU_G} g, scrap {SCRAP*100:.0f}%, {PRINT_HOURS} print-hours. AliExpress-class kit prices are ESTIMATES (prices.csv).\n")
    w("## Batch-5 totals (EUR per robot)\n")
    w("| Scenario | AA cells excluded | AA cells included (4 alkaline EUR %.2f) | AA cells = cheap NiMH (EUR 5.00 ESTIMATE) |\n|---|---:|---:|---:|" % AA_CELLS_EUR)
    def row(label, **kw):
        a = total(cells=False, **kw); b = total(cells=True, **kw); c = total(cells=True, AA_CELLS_EUR=5.0, **kw)
        w(f"| {label} | {f(a)} | {f(b)} | {f(c)} |")
    row("(1) JLC order of %d boards (1/%d of fees, PCB, shipping per robot)" % (PCB_ORDER_QTY, PCB_ORDER_QTY), order=PCB_ORDER_QTY)
    row("(2) JLC order of 5 boards only", order=5)
    row("(1) + VAT reclaimed", order=PCB_ORDER_QTY, reclaim=True)
    row("(2) + VAT reclaimed", order=5, reclaim=True)
    t1 = total(cells=False, order=PCB_ORDER_QTY); t1c = total(cells=True, order=PCB_ORDER_QTY)
    w(f"\n**Target EUR 40: scenario (1) without cells {'MET' if t1<=40 else 'NOT MET'} (EUR {f(t1)}); with alkaline cells {'MET' if t1c<=40 else 'NOT MET'} (EUR {f(t1c)}). Scenario (2) without cells: EUR {f(total(cells=False, order=5))}.**\n")
    t = BODIES["tractor"]
    w(f"\nBody: **{BODY}**. With the tractor body instead (scenario 1, cells excluded): EUR {f(total(cells=False, order=PCB_ORDER_QTY, PETG_G=t[0], PLA_G=t[1], TPU_G=t[2], PRINT_HOURS=t[3]))}. "
      "Optional add-on rows in electronics/BOM.csv (ref ADD-ON) are not in the robot cost; the claw module is costed in its own section below.\n")
    w(f"## Per-robot table, batch 5, JLC order of {PCB_ORDER_QTY}, cells excluded\n")
    w("| Item | EUR / robot |\n|---|---:|")
    for k, v in base.items(): w(f"| {'**'+k+'**' if k=='TOTAL' else k} | {f(v)} |")
    w(f"\nBatch-of-5 total: EUR {f(base['TOTAL']*5)}.\n")
    w("## Same table, batch 5, JLC order of 5 boards\n")
    r5 = robot_cost(5, 5)[0]
    w("| Item | EUR / robot |\n|---|---:|")
    for k, v in r5.items(): w(f"| {k} | {f(v)} |")
    w("\n## Batch size sensitivity (cells excluded; order = batch except batch 5 uses the order of %d)\n" % PCB_ORDER_QTY)
    w("| Batch | EUR / robot |\n|---|---:|")
    for n in (5, 50, 500): w(f"| {n} | {f(total(n, cells=False))} |")
    w("\n## JLC order detail\n")
    w(f"Economic PCBA: setup ${JLC_SETUP} + stencil ${JLC_STENCIL} + {p['_ext']} x ${JLC_FEEDER} feeder + SMT joints = ${p['_fees_usd']:.2f} per order (order of {PCB_ORDER_QTY}); "
      f"bare PCB ${PCB_BARE_USD[30]} / ship ${SHIP_USD[30]} (order of 30, ESTIMATE); handling EUR {DISBURSE_EUR+CUSTOMS_FLAT_EUR:.0f}/parcel (ESTIMATE); THT parts hand-soldered in-house. Fixed order cost EUR {p['_fixed_eur']:.2f} -> EUR {p['_fixed_eur']/PCB_ORDER_QTY:.2f}/robot at {PCB_ORDER_QTY} boards vs EUR {pcba(5,5)['_fixed_eur']/5:.2f} at 5.\n")
    w("## Path to EUR 40 (remaining levers)\n")
    gap = t1c - 40
    w(f"Status: scenario (1) with cells = EUR {f(t1c)} ({'under' if gap<=0 else 'over by '+f(gap)}).\n")
    w("1. Order PCBA for 30 boards (done in scenario 1): saves about EUR %.2f/robot vs an order of 5." % (total(cells=False, order=5) - t1))
    w("2. Sell cells separately or use bulk alkaline (EUR 1.80/robot); NiMH cheap pack ~EUR 5, Eneloop 4-pack EUR 25.85 (RS) would break the target.")
    w("3. Reclaim VAT (VAT-registered company): about -%.0f%% on gross costs, see rows above." % (100 * (1 - 1/1.21)))
    w("4. Print time/material is the largest non-electronic line (EUR %.2f): lower infill, 0.28 mm layers, 1 PETG-only shell; each 5 print-hours = EUR %.2f." % (base["Filament (incl. 10% scrap + machine time)"], 5 * MACHINE_EUR_H * 1.1))
    w("5. Drop line sensors from the base kit (optional pack): saves EUR %.2f." % (N_LINE * LINE_MODULE_EUR * 1.0))
    w("6. Remove piezo / expansion header / user switch if unused; every THT part saves hand time, not fees.")
    w("7. Verify real AliExpress totals (shipping, IOSS VAT) - the kit-part prices are ESTIMATES; +/-EUR 3 uncertainty.")
    L.extend(arm_section())
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "COSTS.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    main()
