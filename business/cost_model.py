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
PETG_G, PLA_G, TPU_G = 123, 87, 20   # mechanical rev B PRINTING.md (PrusaSlicer)
PETG_KG, PLA_KG, TPU_KG = 17.90, 12.99, 31.99
SCRAP = 0.10
PRINT_HOURS, MACHINE_EUR_H = 22.8, 0.12     # ESTIMATE energy+wear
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
DATE = "2026-12-23"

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
        ref0 = r["ref"].split(",")[0]
        name, price = r["value"], float(r["ext_price_usd"] or 0)
        ext = asm == "JLC SMT" and r["jlc_library"] == "extended"
        if revA:
            if ref0 in REVB_DROP: continue
            if ref0 in REVB_SWAP:
                name, price = REVB_SWAP[ref0]; ext = False
        bom.append((name, _cat(r["ref"]), 1, price, ext))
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
    r["Charging system (removed in rev B)"] = p.get("Charging system", 0)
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
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "COSTS.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    main()
