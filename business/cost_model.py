#!/usr/bin/env python3
"""M-Bot per-robot cost model. Run: python3 cost_model.py  -> writes COSTS.md
Prices come from prices.csv (see status column). All parameters below are editable."""
import math, os

# ---------------- PARAMETERS ----------------
VAT = 0.21                 # Lithuania/EU standard rate (change per country)
VAT_RECLAIMABLE = False    # True if the company is VAT-registered and reclaims input VAT (then costs shown net)
USD_EUR = 0.92             # ESTIMATE exchange rate - update
GBP_EUR = 1.15
BATCH_SIZES = [5, 50, 500]
BASE_BATCH = 5
PLA_G, TPU_G = 237, 20     # mechanical/PRINTING.md: PETG 138 + PLA+ 99 (priced as PLA), TPU 20 (PrusaSlicer)
SCRAP = 0.10               # failed-print allowance
PLA_EUR_KG, TPU_EUR_KG = 19.99, 33.99     # incl VAT (aio.lv listings)
PRINT_HOURS, MACHINE_EUR_H = 28, 0.12     # ESTIMATE: energy + wear per print-hour
SPARE_PCT = 0.05           # spare-parts allowance on purchased parts
INCLUDE_USB_CABLE = False
USB_CABLE_EUR = 1.50       # ESTIMATE
PACKAGING_EUR = 1.50       # ESTIMATE
BATTERY_EUR = 8.25         # nkon Keeppower 3500 (low confidence). Pessimistic: 15.55 (Soshine, galaxus.de)
BATTERY_PESSIMISTIC = 15.55
HOLDER_EUR = 3.49
MOTOR_EUR = 2.54           # funduinoshop; ESTIMATE EUR 1.30 via AliExpress packs
ULTRASONIC_EUR = 3.68      # HC-SR04P gleanntronics; Olimex RCWL-1604 1.70
LINE_MODULE_EUR = 1.00     # ESTIMATE x2
N_LINE = 2
BALL_EUR = 0.40            # ESTIMATE, 12.7 mm POM/glass ball (non-metal, antenna clearance)
SCREW_PAIR_EUR, SCREW_PAIRS = 0.045, 12   # ESTIMATE
XH_CABLE_EUR = 0.78        # per cable; cables per robot: 2 motor + 1 batt? (battery on holder leads -> XH) + 1 ultrasonic(4p) + 2 line(3p)
XH_CABLES = 6
PARTS_ATTRITION = 0.05     # JLC parts overage/lost during assembly
JLC_SETUP, JLC_STENCIL, JLC_FEEDER = 8.18, 1.53, 3.07      # USD, Economic PCBA (verified)
JLC_JOINT_SMT, JLC_JOINT_THT, JLC_HAND = 0.0016, 0.0164, 0.0   # THT hand-soldered in-house (E6)
SMT_JOINTS, THT_JOINTS = 160, 0                             # ESTIMATE
PCB_BARE_USD = {5: 2.0, 50: 12.0, 500: 90.0}                # ESTIMATE (5 pcs ~$2, larger quotes extrapolated)
SHIP_USD = {5: 22.0, 50: 45.0, 500: 180.0}                  # ESTIMATE express shipping to EU
DISBURSE_EUR, CUSTOMS_FLAT_EUR = 12.0, 3.0                  # ESTIMATE, per parcel
VOLUME_FACTOR = {5: 1.00, 50: 0.88, 500: 0.75}              # ESTIMATE price-break on purchased parts/modules
DATE = "2026-12-21"

# per-board PCBA BOM, loaded from the electronics team's BOM (electronics/BOM.csv, live JLC prices).
# (name, category, qty, unit USD, extended-feeder fee?) ; THT parts are hand-soldered in-house (DECISIONS E6).
import csv as _csv
def _cat(ref):
    r = ref.split(",")[0]
    if r == "U1": return "Microcontroller"
    if r in ("U4",) or r.startswith("RS") or r == "R19": return "Motor driver"
    if r in ("U2", "J1", "U5", "Q1", "Q2", "R1", "R3", "R4", "R5", "D2"): return "Charging system"
    if r.startswith("J"): return "Connectors"
    return "Other"
BOM = []
_bom_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "electronics", "BOM.csv")
for _r in _csv.DictReader(open(_bom_path)):
    if not _r.get("assembly") or _r["assembly"].startswith(("off-board", "do not")): continue
    BOM.append((_r["value"], _cat(_r["ref"]), 1, float(_r["ext_price_usd"] or 0),
                _r["assembly"] == "JLC SMT" and _r["jlc_library"] == "extended"))

def to_eur_gross(usd):             # LCSC USD ex-VAT -> EUR (VAT added at import)
    return usd * USD_EUR

def vat_mult(): return 1.0 if VAT_RECLAIMABLE else 1 + VAT

def pcba_cost(n, boards=None):
    """returns dict category->EUR for an order of n boards (VAT-adjusted)"""
    vf = VOLUME_FACTOR[n]
    parts_usd = {}
    ext_types = 0
    for name, cat, q, p, ext in BOM:
        parts_usd[cat] = parts_usd.get(cat, 0) + q * p * n * (1 + PARTS_ATTRITION) * vf
        ext_types += 1 if ext else 0
    fees_usd = JLC_SETUP + JLC_STENCIL + ext_types * JLC_FEEDER + SMT_JOINTS * n * JLC_JOINT_SMT \
               + THT_JOINTS * n * JLC_JOINT_THT + JLC_HAND
    pcb_usd = PCB_BARE_USD[n]
    ship_usd = SHIP_USD[n]
    m = vat_mult()
    out = {c: v * USD_EUR * m / n for c, v in parts_usd.items()}
    pcb_eur_total = ((pcb_usd + fees_usd + ship_usd) * USD_EUR) * m + (DISBURSE_EUR + CUSTOMS_FLAT_EUR) * (1 if VAT_RECLAIMABLE else 1)
    # import VAT also applies to part value (parts_usd) - already included via m
    out["PCB"] = pcb_eur_total / n
    out["_fees_usd"], out["_ext"] = fees_usd, ext_types
    return out

def robot_cost(n, battery=None):
    battery = BATTERY_EUR if battery is None else battery
    vf = VOLUME_FACTOR[n]
    p = pcba_cost(n)
    nv = 1.0 if not VAT_RECLAIMABLE else 1/(1+VAT)    # EU retail prices are gross
    rows = {}
    rows["Microcontroller"] = p.get("Microcontroller", 0)
    rows["Motors"] = 2 * MOTOR_EUR * vf * nv
    rows["Motor driver"] = p.get("Motor driver", 0)
    rows["Battery"] = (battery + HOLDER_EUR) * vf * nv
    rows["Charging system"] = p.get("Charging system", 0)
    rows["Sensors"] = (ULTRASONIC_EUR + N_LINE * LINE_MODULE_EUR) * vf * nv
    rows["PCB"] = p["PCB"]
    fil = (PLA_G / 1000 * PLA_EUR_KG + TPU_G / 1000 * TPU_EUR_KG) * (1 + SCRAP) * nv \
          + PRINT_HOURS * MACHINE_EUR_H * (1 + SCRAP)
    rows["Filament (incl. 10% scrap + machine time)"] = fil
    rows["Wheels (POM ball caster; wheels/tyres are printed)"] = BALL_EUR * vf * nv
    rows["Screws & nuts"] = SCREW_PAIR_EUR * SCREW_PAIRS * vf * nv
    rows["Connectors (XH headers + cables)"] = (p.get("Connectors", 0) + XH_CABLE_EUR * XH_CABLES * vf * nv)
    other = p.get("Other", 0) + PACKAGING_EUR * nv + (USB_CABLE_EUR * nv if INCLUDE_USB_CABLE else 0)
    subtotal = sum(rows.values()) + other
    spare = SPARE_PCT * (subtotal - fil)
    rows["Other (LDO, LED, switch, piezo, passives, packaging)"] = other
    rows["Spare-parts allowance (5%)"] = spare
    rows["TOTAL"] = sum(rows.values())
    return rows, p

def fmt(x): return f"{x:6.2f}"

def optimised(n):
    """Scenario: VAT reclaimed, cheaper motors/ultrasonic, no line sensors in base kit, LDO/MOSFET/switches from JLC basic library (ESTIMATE: availability not verified)."""
    global VAT_RECLAIMABLE, MOTOR_EUR, ULTRASONIC_EUR, N_LINE, BOM
    saved = (VAT_RECLAIMABLE, MOTOR_EUR, ULTRASONIC_EUR, N_LINE, BOM)
    VAT_RECLAIMABLE, MOTOR_EUR, ULTRASONIC_EUR, N_LINE = True, 1.30/1.21, 1.70/1.21, 0
    BOM = [(a, b, c, d, False if a.startswith(("AP2112", "P-MOSFET", "Slide", "Tactile")) else e) for a, b, c, d, e in saved[4]]
    try:
        return robot_cost(n)[0]["TOTAL"]
    finally:
        VAT_RECLAIMABLE, MOTOR_EUR, ULTRASONIC_EUR, N_LINE, BOM = saved

def main():
    L = []
    w = L.append
    w("# M-Bot cost model (generated by `cost_model.py` - do not edit by hand)\n")
    w(f"Generated with: VAT {VAT*100:.0f}% ({'reclaimable, costs net' if VAT_RECLAIMABLE else 'NOT reclaimed, costs gross'}), USD/EUR {USD_EUR} (ESTIMATE), "
      f"filament {PLA_G} g PLA + {TPU_G} g TPU, scrap {SCRAP*100:.0f}%, USB cable {'included' if INCLUDE_USB_CABLE else 'excluded'}. Price date {DATE}. Source rows and verified/ESTIMATE status: `prices.csv`.\n")
    base, pb = robot_cost(BASE_BATCH)
    w(f"## Per-robot cost, batch of {BASE_BATCH}\n")
    w("| Item | EUR / robot |\n|---|---:|")
    for k, v in base.items():
        w(f"| {'**'+k+'**' if k=='TOTAL' else k} | {'**'+fmt(v).strip()+'**' if k=='TOTAL' else fmt(v)} |")
    tot = base["TOTAL"]
    w(f"\n**Batch of {BASE_BATCH} total: EUR {tot*BASE_BATCH:.2f}. Target <= EUR 40/robot: {'MET' if tot<=40 else 'NOT MET (over by EUR %.2f)' % (tot-40)}.**\n")
    w("## PCBA order detail (batch of 5)\n")
    w(f"JLCPCB Economic PCBA: setup ${JLC_SETUP}, stencil ${JLC_STENCIL}, feeder loading ${JLC_FEEDER} x {pb['_ext']} extended/non-basic part types, "
      f"SMT ${JLC_JOINT_SMT}/joint, THT ${JLC_JOINT_THT}/joint + ${JLC_HAND} hand-solder labour. Total JLC fees = ${pb['_fees_usd']:.2f} per order (fixed, independent of quantity except joints). "
      f"Bare PCB ${PCB_BARE_USD[5]} (ESTIMATE), express shipping ${SHIP_USD[5]} (ESTIMATE), EUR {DISBURSE_EUR+CUSTOMS_FLAT_EUR:.0f} carrier/customs handling (ESTIMATE), import VAT {VAT*100:.0f}% unless reclaimable.\n")
    w("## Sensitivity\n")
    w("| Scenario | Batch 5 | Batch 50 | Batch 500 |\n|---|---:|---:|---:|")
    def line(label, **kw):
        vals = [robot_cost(n, **kw)[0]["TOTAL"] for n in BATCH_SIZES]
        w(f"| {label} | " + " | ".join(fmt(v) for v in vals) + " |")
    line("Base case (battery EUR %.2f)" % BATTERY_EUR)
    line("Pessimistic battery (EUR %.2f Soshine)" % BATTERY_PESSIMISTIC, battery=BATTERY_PESSIMISTIC)
    w("| Optimised scenario (VAT reclaimed, AliExpress-class motors EUR 1.30, RCWL-class ultrasonic EUR 1.70, no line sensors in base kit, 4 fewer extended JLC parts) | " + " | ".join(fmt(optimised(n)) for n in BATCH_SIZES) + " |")
    w("\nVolume factor on purchased parts/modules (ESTIMATE): " + ", ".join(f"{n}: x{VOLUME_FACTOR[n]}" for n in BATCH_SIZES) + ". Fixed JLC fees amortise over the batch; shipping/bare PCB scale as estimated in the script.\n")
    w("### Breakdown by batch\n")
    w("| Item | " + " | ".join(f"Batch {n}" for n in BATCH_SIZES) + " |\n|---|" + "---:|"*len(BATCH_SIZES))
    res = [robot_cost(n)[0] for n in BATCH_SIZES]
    for k in res[0]:
        w(f"| {k} | " + " | ".join(fmt(r[k]) for r in res) + " |")
    w("\n## Levers if over EUR 40 (not applied in table)\n")
    w("- Drop line sensors from the base kit (optional kit): saves about EUR %.2f.\n- Motors via AliExpress/EU packs (ESTIMATE EUR 1.30 each) instead of EUR %.2f: saves about EUR %.2f.\n- Ultrasonic RCWL-1604-class (EUR 1.70) instead of HC-SR04P (EUR 3.68): saves EUR 1.98 (verify 3.3 V operation).\n- Reduce JLC extended parts (each costs $3.07 per order, i.e. about EUR %.2f/robot at batch 5): use basic-library equivalents for LDO, MOSFETs, switch, tactile switch.\n- Reclaim VAT (company VAT-registered): all gross costs fall by about 17%%.\n- Buy cells in bulk with a reliable protected 3400 mAh supplier; get a quote for 5+ cells." % (
        N_LINE*LINE_MODULE_EUR, MOTOR_EUR, 2*(MOTOR_EUR-1.30), JLC_FEEDER*USD_EUR*vat_mult()/BASE_BATCH))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "COSTS.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    main()
