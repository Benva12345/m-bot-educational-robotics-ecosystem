#!/usr/bin/env python3
"""M-Bot main board rev A -- electrical calculations (current budget, thermal, traces, runtime, charging).

Run:  python3 electronics/calc/power_calc.py  > electronics/calc/power_calc.out
Every input is listed with its source. 'DS' = manufacturer datasheet value (checked on ti.com for TI parts
on 2026-12-21; Espressif/TT-motor values from memory/typical, marked ESTIMATE -> verify on the bench).
"""
import math

P = print

# ------------------------------------------------------------------ inputs
VBAT_FULL, VBAT_NOM, VBAT_LOCK, VBAT_SLEEP = 4.20, 3.70, 3.45, 3.30
VBUS = 5.0
CELL_MAH = 2500             # minimum cell spec in SPEC (2500-3500 mAh)
USABLE = 0.85               # fraction of capacity above 3.45 V under load (ESTIMATE, Li-ion NMC/NCA curve)

# loads (A)
I_ESP_BLE_AVG = 0.040       # ESTIMATE: ESP32-C3 BLE connected, 30-50 ms interval, modem sleep, 160 MHz
I_ESP_BLE_PEAK = 0.130      # ESTIMATE (ESP32-C3 datasheet table "RF current consumption", BLE TX ~0 dBm)
I_ESP_WIFI_PEAK = 0.350     # ESTIMATE (802.11b TX 20 dBm ~335 mA) - only for future OTA
I_RGB = 0.015               # WS2812B-2020: 3 x ~12 mA full, firmware caps at 40 % (DS: Worldsemi)
I_RGB_IDLE = 0.001
I_US = 0.008                # HC-SR04P/RCWL-1601 at 3.3 V (ESTIMATE; module datasheets 2-8 mA)
I_LINE = 0.020              # per TCRT5000 module: IR LED ~15 mA + LM393 + LED (ESTIMATE, depends on module)
I_LEDS = 0.0015             # power LED (1k from VSYS) ~1 mA
I_DRV_Q = 0.0017            # DRV8833 IVM typ (DS: 1.7 mA)
I_LDO_Q = 0.00005           # ME6211 Iq ~40-60 uA (ESTIMATE from LCSC datasheet)
I_DIV = VBAT_FULL / 200e3   # VBAT sense divider
I_MOTOR_RUN = 0.25          # TT 1:48 under robot load at 3.7 V (ESTIMATE, measure!)
I_MOTOR_FREE = 0.12         # no load (ESTIMATE)
R_MOTOR = 3.5               # TT winding resistance (ESTIMATE) -> stall ~1.0 A at 3.7 V
V_TRIP, R_SENSE = 0.200, 0.2  # DRV8833 xISEN trip (DS 160/200/240 mV), 2 x 0.1 ohm in series
I_LIMIT = V_TRIP / R_SENSE

P("=" * 78)
P("M-Bot main board rev A - calculations")
P("=" * 78)

# ------------------------------------------------------------------ 1. current budget
P("\n1. Current budget (from the battery, VSYS)")
I_logic = I_ESP_BLE_AVG + I_RGB_IDLE + I_US + 2 * I_LINE + I_LEDS + I_DRV_Q + I_LDO_Q + I_DIV
cases = {
    "idle, BLE connected, sensors on":            I_logic,
    "driving, 2 motors running (typ)":            I_logic + 2 * I_MOTOR_RUN + I_RGB,
    "BLE TX peak + both motors running":          I_logic - I_ESP_BLE_AVG + I_ESP_BLE_PEAK + 2 * I_MOTOR_RUN + I_RGB,
    "worst: both motors stalled (DRV limit)":     I_logic - I_ESP_BLE_AVG + I_ESP_BLE_PEAK + 2 * I_LIMIT * 1.2 + I_RGB,
    "future Wi-Fi OTA peak (motors locked)":      I_logic - I_ESP_BLE_AVG + I_ESP_WIFI_PEAK,
}
for k, v in cases.items():
    P(f"   {k:45s} {v*1000:7.0f} mA")
I_stall_unlimited = VBAT_FULL / (R_MOTOR + 0.45 + R_SENSE)
P(f"   DRV8833 current regulation: Itrip = {V_TRIP*1e3:.0f} mV / {R_SENSE:.2f} ohm = {I_LIMIT:.2f} A per motor "
  f"(0.80..1.20 A over VTRIP tolerance)")
P(f"   without limit a stalled TT motor at 4.2 V would draw ~{I_stall_unlimited:.2f} A (R_wind {R_MOTOR} ohm ESTIMATE)")
I_PEAK = cases["worst: both motors stalled (DRV limit)"]

# ------------------------------------------------------------------ 2. motor voltage range
P("\n2. Motor supply: VSYS = Vcell - drops; TT motors rated 3-6 V")
for vb in (VBAT_FULL, VBAT_NOM, VBAT_LOCK):
    drop = 2 * I_MOTOR_RUN * (0.085 + 0.085 + 0.05)   # Q1 + Q2 + BQ BAT-OUT FET (worst/typ)
    P(f"   Vcell {vb:.2f} V -> VSYS ~{vb-drop:.2f} V while driving (path drop {drop*1000:.0f} mV at {2*I_MOTOR_RUN:.1f} A)")

# ------------------------------------------------------------------ 3. trace widths IPC-2221
P("\n3. Trace widths (IPC-2221 external layer, 1 oz = 35 um)")
def ipc_width_mm(I, dT, oz=1.0, external=True):
    k = 0.048 if external else 0.024
    area_mil2 = (I / (k * dT ** 0.44)) ** (1 / 0.725)
    th_mil = 1.378 * oz
    return area_mil2 / th_mil * 0.0254
for I in (0.5, 1.0, 2.0, 2.5):
    P(f"   {I:4.1f} A : dT=10 C -> {ipc_width_mm(I,10):.2f} mm ; dT=20 C -> {ipc_width_mm(I,20):.2f} mm")
P("   Rule used: VBAT/BAT_RAW/VOUT/VSYS (<=2.5 A peak, short) >= 0.8 mm where pads allow, motor outputs (<=1.2 A) >= 0.6 mm;")
P("   short necks to 0.5 mm QFN / 0.65 mm HTSSOP pads are 0.25-0.4 mm for < 3 mm length (negligible heating). GND = pours both layers.")
def track_res(width_mm, length_mm, oz=1.0):
    rho = 1.72e-8 * (1 + 0.0039 * 20)     # copper at 45 C
    return rho * (length_mm / 1000) / (width_mm / 1000 * 35e-6 * oz)
P(f"   R(0.8 mm x 40 mm) = {track_res(0.8,40)*1000:.1f} mOhm  -> {2.2*track_res(0.8,40)*1000:.0f} mV at 2.2 A")

# ------------------------------------------------------------------ 4. thermal
P("\n4. Thermal")
# DRV8833 PWP: RthJA 40.5 C/W (DS, JEDEC board), Rds(on) HS+LS: 450 mOhm @2.7V 25C, 650 mOhm @2.7V 85C (DS)
for label, I in (("running 2 x 0.25 A", I_MOTOR_RUN), ("both in current limit 2 x 1.2 A (worst)", 1.2)):
    for r in (0.45, 0.65):
        Pd = 2 * I * I * r
        P(f"   DRV8833 {label:40s} Rds {r*1000:.0f} mOhm: P={Pd:.2f} W, dT={Pd*40.5:.0f} C -> Tj@40C amb {40+Pd*40.5:.0f} C (TSD 150 C)")
# LDO ME6211 SOT-23-5, RthJA ~250 C/W (ESTIMATE)
for vin, I, lab in ((VBAT_FULL, I_ESP_BLE_AVG + I_US + 2 * I_LINE, "battery 4.2 V, avg"),
                    (VBAT_FULL, I_ESP_BLE_PEAK + I_US + 2 * I_LINE, "battery 4.2 V, BLE peak"),
                    (5.0, I_ESP_BLE_PEAK + I_US + 2 * I_LINE, "USB (VSYS ~5.0 V), BLE peak"),
                    (5.0, I_ESP_WIFI_PEAK + 0.05, "USB, Wi-Fi TX peak (ms)")):
    Pd = (vin - 3.3) * I
    P(f"   LDO {lab:32s} I={I*1000:4.0f} mA P={Pd*1000:4.0f} mW dT~{Pd*250:3.0f} C")
# BQ24075: RthJA 44.5 C/W (DS). Linear charger: P ~ (VBUS - VBAT) * ICHG
ICHG = 890 / 1000.0                # KISET/RISET (DS: 797/890/975 AOhm) with RISET = 1.00 k
for vb in (3.0, 3.6, 4.0):
    Pd = (VBUS - vb) * ICHG
    P(f"   BQ24075 charging at VBAT {vb:.1f} V, {ICHG:.2f} A: P={Pd:.2f} W dT={Pd*44.5:.0f} C "
      f"(Tj>125 C -> IC's thermal loop reduces ICHG automatically)")
# P-FETs AO3401A: Rds(on) max 85 mOhm @ Vgs=-2.5 V (DS), RthJA ~125 C/W (SOT-23, ESTIMATE)
for I in (0.6, I_PEAK):
    Pd = I * I * 0.085
    P(f"   AO3401A (Q1 or Q2) at {I:.2f} A: P={Pd*1000:.0f} mW dT={Pd*125:.0f} C")

# ------------------------------------------------------------------ 5. charger settings
P("\n5. BQ24075 settings")
KISET, KILIM, KTMR, KPRE = (797, 890, 975), (1500, 1610, 1720), (36, 48, 60), (70, 88, 106)
RISET, RILIM, RTMR = 1000, 1500, 51
P(f"   ICHG  = KISET/RISET  = {KISET[0]/RISET:.2f} / {KISET[1]/RISET:.2f} / {KISET[2]/RISET:.2f} A (min/typ/max)")
P(f"   IPRE  = KPRE/RISET   = {KPRE[1]/RISET*1000:.0f} mA typ;  ITERM = 0.1 x ICHG = {0.1*KISET[1]/RISET*1000:.0f} mA")
P(f"   IINmax= KILIM/RILIM  = {KILIM[0]/RILIM:.2f} / {KILIM[1]/RILIM:.2f} / {KILIM[2]/RILIM:.2f} A (EN2=1, EN1=0)")
P(f"   t_prechg = RTMR*KTMR = {RTMR*KTMR[0]/60:.0f} / {RTMR*KTMR[1]/60:.0f} / {RTMR*KTMR[2]/60:.0f} min")
P(f"   t_fast   = 10*RTMR*KTMR = {10*RTMR*KTMR[0]/3600:.1f} / {10*RTMR*KTMR[1]/3600:.1f} / {10*RTMR*KTMR[2]/3600:.1f} h")
P("   VBAT(REG) 4.20 V (4.16-4.23), input OVP 6.6 V (6.4-6.8), IN rated 28 V, OUT regulated 5.5 V max")
# NTC TS (75 uA bias, VHOT 0.30 V, VCOLD 2.10 V)
def ntc(T, B, R25=10e3):
    return R25 * math.exp(B * (1 / (T + 273.15) - 1 / 298.15))
for B in (3435, 3950):
    Rhot, Rcold = 0.300 / 75e-6, 2.100 / 75e-6
    Thot = 1 / (1 / 298.15 + math.log(Rhot / 10e3) / B) - 273.15
    Tcold = 1 / (1 / 298.15 + math.log(Rcold / 10e3) / B) - 273.15
    P(f"   10k NTC B={B}: charging allowed {Tcold:4.1f} C .. {Thot:4.1f} C (TS 75 uA; open TS -> 'cold' fault -> no charge)")

# ------------------------------------------------------------------ 6. runtime / charge time
P("\n6. Battery runtime and charge time")
for mah in (2500, 3000, 3500):
    use = mah / 1000 * USABLE
    t_idle = use / cases["idle, BLE connected, sensors on"]
    t_drive = use / cases["driving, 2 motors running (typ)"]
    t_class = use / (0.3 * cases["driving, 2 motors running (typ)"] + 0.7 * cases["idle, BLE connected, sensors on"])
    # charge: CC to ~80 % at ICHG typ, CV tail ~45 min; limited by timer min 5.1 h
    t_chg = (mah / 1000 * 0.8) / ICHG + 0.75
    P(f"   {mah} mAh: drive continuously {t_drive:4.1f} h | classroom (30 % driving) {t_class:4.1f} h | idle {t_idle:4.1f} h"
      f" | charge 0->100 % ~{t_chg:3.1f} h (timer min {10*RTMR*KTMR[0]/3600:.1f} h)")

# ------------------------------------------------------------------ 7. ADC ranges
P("\n7. ADC (ESP32-C3, 12 dB attenuation, linear ~0..2.5 V)")
for v, lab in ((3.0, "cell empty"), (VBAT_LOCK, "motor lock"), (4.2, "full"), (4.6, "USB, worst low"), (5.0, "USB typ"), (5.5, "USB max (OUT reg)")):
    P(f"   VSYS {v:.2f} V ({lab:15s}) -> GPIO0 {v/2:.2f} V")
for rsrc in (0, 4.7e3, 10e3):
    vmax = 3.3 * 33e3 / (33e3 + 10e3 + rsrc)
    P(f"   LINE input 3.3 V, module source {rsrc/1e3:4.1f} k -> 10k/33k divider -> {vmax:.2f} V at ADC")
P(f"   divider source impedance 10k||33k = {1/(1/10e3+1/33e3)/1e3:.1f} k + 10 nF -> tau {7.7e3*10e-9*1e6:.0f} us")
