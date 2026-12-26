#!/usr/bin/env python3
"""M-Bot main board rev B -- electrical calculations (4xAA supply, no on-board charger).

Run:  python3 electronics/calc/power_calc.py  > electronics/calc/power_calc.out
'DS' = manufacturer datasheet value; 'ESTIMATE' = typical/remembered value, verify on the bench.
Datasheet hosts (lcsc.com, espressif.com) are blocked in this build environment, so the HT7833,
B5819W and ESP32-C3 figures are typical values marked ESTIMATE where not on ti.com.
(The rev A/A1 18650 + BQ24075 calculation is in git history.)
"""
P = print

# ------------------------------------------------------------------ supply: 4 x AA in series
PACKS = {
    #            fresh  nominal  end   Ri per cell (ohm)   source
    "NiMH 2000 mAh": (1.45, 1.20, 0.95, 0.03),   # ESTIMATE: off-charger 1.40-1.45 V, Ri 20-40 mOhm
    "alkaline LR6":  (1.60, 1.25, 0.90, 0.20),   # ESTIMATE: fresh OCV 1.58-1.65 V, Ri 0.15-0.3 Ohm (rises when used)
}
N_CELLS = 4
VBUS = 5.0

# loads (A)
I_ESP_BLE_AVG = 0.040       # ESTIMATE: ESP32-C3 BLE connected, modem sleep
I_ESP_BLE_PEAK = 0.130      # ESTIMATE
I_ESP_WIFI_PEAK = 0.350     # ESTIMATE (802.11b TX ~335 mA)
I_ESP_WIFI_AVG = 0.095      # ESTIMATE: Wi-Fi connected, light traffic
I_US = 0.008                # ultrasonic at 3.3 V (ESTIMATE)
I_LINE = 0.020              # per TCRT5000 module (ESTIMATE)
I_LED_R = (3.3 - 2.0) / 470          # red status LED, GPIO20 high
I_LED_G = (3.3 - 2.75) / 100         # green status LED, GPIO8 low (KT-0805G Vf 2.6-3.1 V -> 2..7 mA)
I_DRV_Q = 0.0017            # DRV8833 IVM typ (DS)
I_LDO_Q = 0.000005          # HT7833 Iq 5 uA typ / 7 uA max (Holtek DS)
R_DIV = 139e3               # VBAT_SENSE divider 100k + 39k
I_MOTOR_RUN = 0.25          # TT 1:48 under robot load (ESTIMATE, measure!)
R_MOTOR = 4.0               # TT winding resistance (ESTIMATE)
V_TRIP, R_SENSE = 0.200, 0.2  # DRV8833 xISEN trip (DS 160/200/240 mV), 2 x 0.1 ohm in series
I_LIMIT = V_TRIP / R_SENSE
VF_SCHOTTKY = {0.01: 0.20, 0.1: 0.32, 0.3: 0.42, 0.5: 0.48}   # B5819W Vf vs I (ESTIMATE, 1N5819-class curve)
LDO_DROPOUT = {0.04: 0.09, 0.15: 0.18, 0.35: 0.35}           # HT7833: Holtek DS 360 mV typ / 500 mV max @ 500 mA; UMW 90 mV @ 40 mA
ESP_VMIN = 3.0              # ESP32-C3 VDD min (DS 3.0 V)


def vpwr(vb, i):
    """power LED current from VSYS"""
    return max(vb - 2.8, 0) / 1000


P("=" * 78)
P("M-Bot main board rev B - calculations (4xAA)")
P("=" * 78)

P("\n0. Pack voltage (open circuit, 4 cells)")
for k, (vf, vn, ve, ri) in PACKS.items():
    P(f"   {k:15s} fresh {vf*N_CELLS:4.2f} V   nominal {vn*N_CELLS:4.2f} V   end {ve*N_CELLS:4.2f} V   Ri pack {ri*N_CELLS:4.2f} ohm")
P("   design range VBAT 3.6 .. 6.6 V (INTERFACE.md); all parts on VSYS rated >= 7 V (DRV8833 VM 10.8 V, HT7833 8 V,"
  " 22 uF caps 25 V, AO3401A 30 V)")

P("\n1. Current budget (from the battery)")
I_3V3_idle = I_ESP_BLE_AVG + I_US + 2 * I_LINE + I_LED_G
I_bat_idle = I_3V3_idle + I_LDO_Q + I_DRV_Q + 5.0 / R_DIV + vpwr(5.0, 0)
cases = {
    "idle, BLE connected, sensors on, green LED":   I_bat_idle,
    "idle, Wi-Fi connected instead of BLE":         I_bat_idle - I_ESP_BLE_AVG + I_ESP_WIFI_AVG,
    "driving, 2 motors running (typ)":              I_bat_idle + 2 * I_MOTOR_RUN,
    "Wi-Fi TX peak + both motors running":          I_bat_idle - I_ESP_BLE_AVG + I_ESP_WIFI_PEAK + 2 * I_MOTOR_RUN,
    "worst: both motors stalled (DRV limit, +20 %)": I_bat_idle - I_ESP_BLE_AVG + I_ESP_WIFI_PEAK + 2 * I_LIMIT * 1.2,
}
for k, v in cases.items():
    P(f"   {k:47s} {v*1000:7.0f} mA")
P(f"   3V3 rail typ {I_3V3_idle*1000:.0f} mA, peak {(I_3V3_idle - I_ESP_BLE_AVG + I_ESP_WIFI_PEAK)*1000:.0f} mA (HT7833 rated 500 mA)")

P("\n2. Motor current limit at the highest pack voltage")
for vb in (6.6, 6.4, 5.8, 4.8):
    i_stall = vb / (R_MOTOR + 0.45 + R_SENSE)
    P(f"   VBAT {vb:3.1f} V: unlimited TT stall ~{i_stall:4.2f} A -> DRV8833 regulates to {I_LIMIT:.2f} A "
      f"(0.80..1.20 A); OCP >= 2 A not reached")

P("\n3. 3.3 V headroom: VIN_LDO = VBAT - Vf(D4); regulation needs VIN >= 3.3 V + dropout")
for i3 in (0.04, 0.15, 0.35):
    vf = min(VF_SCHOTTKY.items(), key=lambda kv: abs(kv[0] - i3))[1]
    vd = LDO_DROPOUT[i3]
    vmin = 3.3 + vd + vf
    P(f"   3V3 load {i3*1000:4.0f} mA: Vf {vf:.2f} V + dropout {vd:.2f} V -> full regulation down to VBAT = {vmin:4.2f} V "
      f"({vmin/N_CELLS:4.2f} V/cell)")
vb = 3.6
for i3 in (0.04, 0.35):
    vf = min(VF_SCHOTTKY.items(), key=lambda kv: abs(kv[0] - i3))[1]
    vd = LDO_DROPOUT[i3]
    v3 = min(3.3, vb - vf - vd)
    P(f"   at VBAT 3.6 V (pack empty), {i3*1000:.0f} mA: 3V3 ~ {v3:4.2f} V  (ESP32-C3 min {ESP_VMIN} V) "
      f"-> {'OK' if v3 >= ESP_VMIN else 'BROWN-OUT RISK'}")
P("   USB only: VIN_LDO = 5.0 - 0.4 = 4.6 V -> regulated with 0.9 V margin at 350 mA")
P("   AMS1117-3.3 (JLC basic) for comparison: dropout ~1.1 V -> needs VBAT >= 4.8 V = 1.2 V/cell: rejected")

P("\n4. Battery sag under load (Ri x I)")
for k, (vf, vn, ve, ri) in PACKS.items():
    rp = ri * N_CELLS
    for lbl, i in (("2 motors running", cases["driving, 2 motors running (typ)"]),
                   ("both stalled", cases["worst: both motors stalled (DRV limit, +20 %)"])):
        P(f"   {k:15s} {lbl:17s} {i:4.2f} A x {rp:4.2f} ohm = {i*rp:4.2f} V sag "
          f"(nominal {vn*N_CELLS:4.2f} -> {vn*N_CELLS - i*rp:4.2f} V)")
P("   -> alkaline near end of life (Ri x2..3) can brown out at motor start: firmware ramps PWM (soft start) and"
  " locks the motors below ~4.0 V loaded")

P("\n5. Thermal")
for vb, i3 in ((6.6, 0.13), (6.6, 0.35), (5.8, 0.13), (4.8, 0.13)):
    vin = vb - 0.32
    pd = (vin - 3.3) * i3
    P(f"   HT7833 SOT-89 VBAT {vb:3.1f} V, {i3*1000:3.0f} mA: {pd:4.2f} W -> +{pd*200:3.0f} C (RthJA 200 C/W, Holtek DS, no heatsink; PD max 0.5 W "
      f"at 25 C)")
P("   peak 350 mA is burst-only (Wi-Fi TX); average dissipation stays < 0.4 W on fresh alkaline")
rds = 0.36 * 1.4   # DRV8833 HS+LS typ 360 mOhm at 25 C, x1.4 hot
P(f"   DRV8833 both bridges at 1.2 A: {2*1.2**2*rds:4.2f} W -> Tj ~ {40 + 2*1.2**2*rds*40.5:3.0f} C at 40 C ambient (TSD 150 C)")
P(f"   D4 B5819W at 0.35 A: {0.42*0.35:4.2f} W (SOD-123, fine)")
P(f"   Q1+Q2 AO3401A at 2.6 A: 2 x {2.6**2*0.085*1000:3.0f} mW (85 mOhm max @ -2.5 V; at VBAT >= 3.6 V Vgs is -3.6 V, "
  f"Rds lower) -> transient only")

P("\n6. Runtime (h); effective capacity depends on load (ESTIMATE, to 0.9-1.0 V/cell)")
CAP = {"NiMH 2000 mAh": lambda i: 1900, "alkaline LR6": lambda i: 2300 if i < 0.15 else (1700 if i < 0.4 else 1300)}
classroom = 0.3 * cases["driving, 2 motors running (typ)"] + 0.7 * cases["idle, BLE connected, sensors on, green LED"]
P(f"   {'pack':15s} {'continuous driving':>20s} {'classroom (30% drive)':>22s} {'idle connected':>15s}")
for k, f in CAP.items():
    a = cases["driving, 2 motors running (typ)"]; c = classroom; d = cases["idle, BLE connected, sensors on, green LED"]
    P(f"   {k:15s} {f(a)/1000/a:20.1f} {f(c)/1000/c:22.1f} {f(d)/1000/d:15.1f}")
P(f"   (driving {a*1000:.0f} mA, classroom average {c*1000:.0f} mA, idle {d*1000:.0f} mA)")

P("\n7. Off-state drain (SW1 OFF): Q2 gate = source, divider/LED/LDO unpowered -> AO3401A leakage < 1 uA (DS IDSS)")
P("   SW1 ON adds R9 100k from VBAT to GND: {:.0f} uA".format(6.0 / 100e3 * 1e6))

P("\n8. VBAT_SENSE: Vadc = VSYS x 39/139")
for vb in (3.6, 4.0, 4.8, 5.8, 6.6):
    P(f"   VSYS {vb:3.1f} V -> {vb*39/139:4.2f} V at GPIO0 (12 dB attenuation range ~2.5 V)")
P("   source impedance 28 kOhm, 100 nF -> tau 2.8 ms; reads 0 V when SW1 is OFF (USB-only operation)")

# ------------------------------------------------------------------ 9. rev B2: servo arm on J8 (MG90S default)
P("\n9. Rev B2 servo arm on J8 (pin 3 = GPIO20 via R28 0R, pin 4 = VSYS). Worst case MG90S stall 1.2 A (unverified)")
I_SERVO = {"moving (typ)": 0.25, "start/stall MG90S": 1.2}
R_PATH = 0.12 + 0.15     # Q1+Q2 Rds(on) at Vgs <= -4 V (2 x ~60 mOhm) + VBAT/VSYS copper (~116 mm @0.69 mm + ~60 mm @0.7 mm, 1 oz)
I_LOGIC = 0.15
VF_SI = {0.05: 0.75, 0.25: 0.82, 1.2: 0.95}       # 1N5401-class 3 A silicon diode (ESTIMATE, typical curve)
VF_SS = {0.05: 0.22, 0.25: 0.32, 1.2: 0.50}       # SS24 / 1N5820-class 2-3 A Schottky (ESTIMATE)
packs = {"NiMH full (5.6 V loaded OCV)": (5.6, 0.12), "NiMH nominal (4.8 V)": (4.8, 0.12),
         "NiMH low (4.4 V)": (4.4, 0.16), "alkaline fresh (6.4 V)": (6.4, 0.8), "alkaline part-used (5.0 V)": (5.0, 1.8)}
scen = {"servo stall only (motors stopped)": I_LOGIC + 1.2,
        "driving 2x0.25 A + servo moving": I_LOGIC + 0.5 + 0.25,
        "both motors at 1.0 A limit + servo stall": I_LOGIC + 2.0 + 1.2}
for pk, (ocv, ri) in packs.items():
    P(f"   {pk}")
    for sn, i in scen.items():
        vsys = max(ocv - i * (ri + R_PATH), 0.0)
        vin = vsys - 0.32
        v3 = min(3.3, vin - 0.18)
        flag = "OK" if v3 >= 3.25 else ("marginal (>= 3.0 V)" if v3 >= 3.0 else "BROWN-OUT")
        P(f"      {sn:42s} {i:4.2f} A  VSYS {vsys:4.2f} V  VIN_LDO {vin:4.2f} V  3V3 {max(v3,0):4.2f} V  {flag}")
P("   servo supply through the inline diode (adapter cable), servo idle 10 mA / stall 1.2 A:")
for name, vf in (("1N5401 silicon 3 A", VF_SI), ("SS24 Schottky 2 A", VF_SS)):
    hi = 6.6 - vf[0.05]
    lo = 4.8 - (0.15 + 1.2) * (0.12 + R_PATH) - vf[1.2]
    P(f"      {name:20s}: max at servo {hi:4.2f} V (fresh alkaline 6.6 V, idle); NiMH 4.8 V at stall {lo:4.2f} V; "
      f"dissipation at 1.2 A {vf[1.2]*1.2:4.2f} W")
P("   1N5819 (1 A) at a 1.2 A continuous gripper stall: 0.65 V x 1.2 A = 0.78 W, above its 1 A rating -> use a >= 2 A part")
P("   J8 pin 4 copper: VSYS 0.5 mm min, 1 oz: 1.2 A -> ~+8 C (IPC-2221); JST-XH contact 3 A; 24 AWG cable -> OK")
P("   bulk capacitor at the servo: servo driver pulses 1.2 A x ~0.5 ms: dV = 1.2 x 0.5e-3 / C -> 470 uF 1.3 V, "
  "1000 uF 0.6 V -> 1000 uF 10 V low-ESR")
