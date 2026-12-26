"""M-Bot main board rev B (4xAA, no charger) -- single source of truth for the schematic, netlist and placement.

Everything (KiCad schematic, ERC, netlist, PCB placement, BOM, CPL) is generated from this file:
    gen_sch.py  -> mbot.kicad_sch  (symbols + net labels, ERC with kicad-cli)
    gen_pcb.py  -> mbot.kicad_pcb  (placement, outline, zones; nets from the schematic netlist)

Coordinates in PLACE are SPEC §2 board coordinates in mm: origin rear-left, X to the right,
Y forward (front edge Y=50), seen from the top. Rotation in degrees (KiCad convention, CCW).
'c' = put the centre of the footprint's pads at (x, y); 'o' = put the footprint origin at (x, y).
"""

# ---------------------------------------------------------------------------------------------
# Parts: ref -> (symbol lib_id, value, footprint, LCSC, MPN, {pin: net}, assembly)
#   assembly: SMT = JLC SMT assembly, THT = hand-soldered through-hole (not in JLC CPL),
#             DNP = footprint only
# ---------------------------------------------------------------------------------------------
R0402 = "Resistor_SMD:R_0402_1005Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
SOT23 = "Package_TO_SOT_SMD:SOT-23"
SOT235 = "Package_TO_SOT_SMD:SOT-23-5"
XH = "Connector_JST:JST_XH_B{n}B-XH-A_1x0{n}_P2.50mm_Vertical"


def R(val, lcsc, a, b, fp=R0402, mpn=None, asm="SMT"):
    return ("Device:R", val, fp, lcsc, mpn, {"1": a, "2": b}, asm)


def C(val, lcsc, a, b, fp=C0402, mpn=None):
    return ("Device:C", val, fp, lcsc, mpn, {"1": a, "2": b}, "SMT")


PARTS = {
    # ---------------- USB-C input ----------------
    "J1": ("Connector:USB_C_Receptacle_USB2.0_16P", "USB-C 16P", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
           "C165948", "HRO TYPE-C-31-M-12",
           {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "S1": "GND",
            "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
            "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DN", "B7": "USB_DN",
            "A8": None, "B8": None}, "SMT"),
    "R1": R("5.1k", "C25905", "CC1", "GND"),
    "R2": R("5.1k", "C25905", "CC2", "GND"),
    "C1": C("1uF 25V", "C52923", "VBUS", "GND"),
    # ---------------- Battery: 4xAA (NiMH or alkaline) off-board holder, VBAT 3.6..6.6 V (rev B) ----------------
    "J2": ("Connector_Generic:Conn_01x02", "BATT+/GND 4xAA", XH.format(n=2), "C158012", "B2B-XH-A(LF)(SN)",
           {"1": "BAT_RAW", "2": "GND"}, "THT"),
    "Q1": ("Transistor_FET:AO3401A", "AO3401A (rev. pol.)", SOT23, "C15127", "AO3401A",
           {"1": "Q1_G", "2": "VBAT", "3": "BAT_RAW"}, "SMT"),
    "R8": R("10k", "C25744", "Q1_G", "GND"),
    "Q2": ("Transistor_FET:AO3401A", "AO3401A (load sw.)", SOT23, "C15127", "AO3401A",
           {"1": "SW_G", "2": "VBAT", "3": "VSYS"}, "SMT"),
    "R9": R("100k", "C25741", "SW_G", "VBAT"),
    # rev B1: SHOU HAN SK12D07VG3 (50 V / 300 mA, switches only the Q2 gate: 66 uA through R9), hand-soldered
    "SW1": ("Switch:SW_SPDT", "POWER", "mbot:SW_Slide_SPDT_Angled_SHOUHAN_SK12D07VG3", "C431547",
            "SHOU HAN SK12D07VG3", {"1": "GND", "2": "SW_G", "3": "VBAT"}, "THT"),
    # ---------------- VSYS rail = switched VBAT (3.6..6.6 V) ----------------
    "C4": C("22uF 25V", "C45783", "VSYS", "GND", fp=C0805),
    "C5": C("22uF 25V", "C45783", "VSYS", "GND", fp=C0805),
    "C6": C("100nF", "C1525", "VSYS", "GND"),
    "R10": R("100k 1%", "C25741", "VSYS", "VBAT_SENSE"),
    "R11": R("39k 1%", "C23153", "VBAT_SENSE", "GND", fp="Resistor_SMD:R_0603_1608Metric"),   # Vbat = Vadc*139/39
    "C7": C("100nF", "C1525", "VBAT_SENSE", "GND"),
    "R12": R("1k", "C11702", "VSYS", "LED_PWR_A"),
    "D1": ("Device:LED", "GREEN PWR", "LED_SMD:LED_0805_2012Metric", "C2297", "KT-0805G",
           {"1": "GND", "2": "LED_PWR_A"}, "SMT"),
    # ---------------- logic supply: VBUS / VSYS diode-OR -> 3.3 V LDO (rev B) ----------------
    # D4/D5 block USB -> battery back-feed (alkalines must never be charged) and battery -> VBUS.
    "D4": ("Device:D_Schottky", "B5819W", "Diode_SMD:D_SOD-123", "C8598", "B5819W SL",
           {"1": "VIN_LDO", "2": "VSYS"}, "SMT"),
    "D5": ("Device:D_Schottky", "B5819W", "Diode_SMD:D_SOD-123", "C8598", "B5819W SL",
           {"1": "VIN_LDO", "2": "VBUS"}, "SMT"),
    "U3": ("Regulator_Linear:HT75xx-1-SOT89", "HT7833", "Package_TO_SOT_SMD:SOT-89-3", "C50936", "Holtek HT7833",
           {"1": "GND", "2": "VIN_LDO", "3": "+3V3"}, "SMT"),
    "C8": C("10uF 25V", "C15850", "VIN_LDO", "GND", fp=C0805),
    "C9": C("10uF", "C19702", "+3V3", "GND", fp=C0603),
    # ---------------- MCU ----------------
    "U1": ("mbot:ESP32-C3-MINI-1", "ESP32-C3-MINI-1-N4", "mbot:ESP32-C3-MINI-1", "C2838502", "ESP32-C3-MINI-1-N4",
           {"3": "+3V3", "8": "ESP_EN",
            "12": "VBAT_SENSE",   # GPIO0  ADC1_CH0
            "13": "LINE_L",       # GPIO1  ADC1_CH1
            "5": "PIEZO",         # GPIO2  (strap, pulled up)
            "6": "LINE_R",        # GPIO3  ADC1_CH3
            "18": "US_ECHO",      # GPIO4
            "19": "ML_IN1",       # GPIO5  (SPEC: AIN1 = motor L IN1)
            "20": "ML_IN2",       # GPIO6  (SPEC: AIN2 = motor L IN2)
            "21": "MR_IN1",       # GPIO7  (SPEC: BIN1 = motor R IN1)
            "22": "LED_G_K",      # GPIO8  (strap, pulled up) -- green LED cathode, active LOW (rev B)
            "23": "BOOT",         # GPIO9  (strap, pulled up, button)
            "16": "MR_IN2",       # GPIO10 (SPEC: BIN2 = motor R IN2)
            "26": "USB_DN",       # GPIO18
            "27": "USB_DP",       # GPIO19
            "30": "LED_RED",      # GPIO20 (U0RXD) -- red LED, active HIGH (rev B; PGOOD removed)
            "31": "US_TRIG",      # GPIO21 (U0TXD)
            **{p: "GND" for p in ["1", "2", "11", "14", "36", "37", "38", "39", "40", "41", "42", "43", "44",
                                  "45", "46", "47", "48", "49", "50", "51", "52", "53"]},
            **{p: None for p in ["4", "7", "9", "10", "15", "17", "24", "25", "28", "29", "32", "33", "34", "35"]}},
           "SMT"),
    "C10": C("10uF", "C19702", "+3V3", "GND", fp=C0603),
    "C11": C("100nF", "C1525", "+3V3", "GND"),
    "R13": R("10k", "C25744", "+3V3", "ESP_EN"),
    "C12": C("1uF", "C52923", "ESP_EN", "GND"),
    "R18": R("10k", "C25744", "+3V3", "BOOT"),
    "SW2": ("Switch:SW_Push", "USER/BOOT", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", "C318884", "XKB TS-1187A-B-A-B",
            {"1": "BOOT", "2": "GND"}, "SMT"),
    # ---------------- piezo ----------------
    "R14": R("10k", "C25744", "+3V3", "PIEZO"),
    "R15": R("100", "C25076", "PIEZO", "PIEZO_DRV"),
    "BZ1": ("Device:Buzzer", "PIEZO", "Buzzer_Beeper:Buzzer_TDK_PS1240P02BT_D12.2mm_H6.5mm", "C76871",
            "TDK PS1240P02BT", {"1": "PIEZO_DRV", "2": "GND"}, "THT"),
    # ---------------- status LEDs under the light pipe (rev B, replaces WS2812B + level shifter) ----------------
    "R16": R("10k", "C25744", "+3V3", "LED_G_K"),          # keeps GPIO8 HIGH at boot (strap)
    "R17": R("100", "C25076", "+3V3", "LED_G_A"),
    "D3": ("Device:LED", "GREEN", "LED_SMD:LED_0805_2012Metric", "C2297", "KT-0805G",
           {"1": "LED_G_K", "2": "LED_G_A"}, "SMT"),
    "R6": R("470", "C25117", "LED_RED", "LED_R_A"),
    "D2": ("Device:LED", "RED", "LED_SMD:LED_0805_2012Metric", "C84256", "NCD0805R1",
           {"1": "GND", "2": "LED_R_A"}, "SMT"),
    # ---------------- motor driver ----------------
    "U4": ("Driver_Motor:DRV8833PWP", "DRV8833PWPR",
           "Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.46x2.31mm", "C50506", "DRV8833PWPR",
           # bridge B drives the LEFT motor, bridge A the RIGHT motor (layout: U4 rotated, B outputs face J3)
           {"1": "DRV_NSLEEP", "2": "MR_OUT1", "3": "MR_ISEN", "4": "MR_OUT2", "5": "ML_OUT2", "6": "ML_ISEN", "7": "ML_OUT1",
            "8": None, "9": "ML_IN1", "10": "ML_IN2", "11": "VCP", "12": "VSYS", "13": "GND", "14": "VINT",
            "15": "MR_IN2", "16": "MR_IN1", "17": "GND"}, "SMT"),
    "C15": C("2.2uF", "C12530", "VINT", "GND"),
    "C16": C("10nF 50V", "C15195", "VCP", "VSYS"),
    "C17": C("100nF", "C1525", "VSYS", "GND"),
    "R23": R("10k", "C25744", "+3V3", "DRV_NSLEEP"),
    "RS1": R("0.1 1%", "C25334", "MR_ISEN", "MR_ISEN_M", fp="Resistor_SMD:R_1206_3216Metric"),
    "RS2": R("0.1 1%", "C25334", "MR_ISEN_M", "GND", fp="Resistor_SMD:R_1206_3216Metric"),
    "RS3": R("0.1 1%", "C25334", "ML_ISEN", "ML_ISEN_M", fp="Resistor_SMD:R_1206_3216Metric"),
    "RS4": R("0.1 1%", "C25334", "ML_ISEN_M", "GND", fp="Resistor_SMD:R_1206_3216Metric"),
    "R19": R("4.7k", "C25900", "ML_IN1", "GND"),
    "R20": R("4.7k", "C25900", "ML_IN2", "GND"),
    "R21": R("4.7k", "C25900", "MR_IN1", "GND"),
    "R22": R("4.7k", "C25900", "MR_IN2", "GND"),
    "J3": ("Connector_Generic:Conn_01x02", "MOTOR L", XH.format(n=2), "C158012", "B2B-XH-A(LF)(SN)",
           {"1": "ML_OUT1", "2": "ML_OUT2"}, "THT"),
    "J4": ("Connector_Generic:Conn_01x02", "MOTOR R", XH.format(n=2), "C158012", "B2B-XH-A(LF)(SN)",
           {"1": "MR_OUT1", "2": "MR_OUT2"}, "THT"),
    # ---------------- sensors / expansion ----------------
    "J5": ("Connector_Generic:Conn_01x03", "LINE L", XH.format(n=3), "C144394", "B3B-XH-A(LF)(SN)",
           {"1": "+3V3", "2": "GND", "3": "LINE_L_IN"}, "THT"),
    "R24": R("10k", "C25744", "LINE_L_IN", "LINE_L"),
    "R25": R("33k", "C25779", "LINE_L", "GND"),
    "C18": C("10nF", "C15195", "LINE_L", "GND"),
    "J6": ("Connector_Generic:Conn_01x03", "LINE R", XH.format(n=3), "C144394", "B3B-XH-A(LF)(SN)",
           {"1": "+3V3", "2": "GND", "3": "LINE_R_IN"}, "THT"),
    "R26": R("10k", "C25744", "LINE_R_IN", "LINE_R"),
    "R27": R("33k", "C25779", "LINE_R", "GND"),
    "C19": C("10nF", "C15195", "LINE_R", "GND"),
    "J7": ("Connector_Generic:Conn_01x04", "ULTRASONIC", XH.format(n=4), "C144395", "B4B-XH-A(LF)(SN)",
           {"1": "+3V3", "2": "US_TRIG", "3": "US_ECHO", "4": "GND"}, "THT"),
    "J8": ("Connector_Generic:Conn_01x04", "EXPANSION", XH.format(n=4), "C144395", "B4B-XH-A(LF)(SN)",
           {"1": "+3V3", "2": "GND", "3": "EXP_IO", "4": "VSYS"}, "THT"),
    "R28": R("0R", "C17168", "EXP_IO", "LED_RED"),   # rev B2: FITTED -- J8 pin 3 = GPIO20 (servo signal, shared with the red LED)
    # ---------------- test points (bare pads, no BOM line) ----------------
    "TP1": ("Connector:TestPoint", "VSYS", "TestPoint:TestPoint_Pad_D1.5mm", None, None, {"1": "VSYS"}, "PAD"),
    "TP2": ("Connector:TestPoint", "3V3", "TestPoint:TestPoint_Pad_D1.5mm", None, None, {"1": "+3V3"}, "PAD"),
    "TP3": ("Connector:TestPoint", "GND", "TestPoint:TestPoint_Pad_D1.5mm", None, None, {"1": "GND"}, "PAD"),
    "TP4": ("Connector:TestPoint", "VBAT", "TestPoint:TestPoint_Pad_D1.5mm", None, None, {"1": "VBAT"}, "PAD"),
    "TP5": ("Connector:TestPoint", "BOOT", "TestPoint:TestPoint_Pad_D1.5mm", None, None, {"1": "BOOT"}, "PAD"),
    "TP6": ("Connector:TestPoint", "VBUS", "TestPoint:TestPoint_Pad_D1.5mm", None, None, {"1": "VBUS"}, "PAD"),
    "TP7": ("Connector:TestPoint", "TXD", "TestPoint:TestPoint_Pad_D1.5mm", None, None, {"1": "US_TRIG"}, "PAD"),
}

# power flags for ERC (nets driven only by passive pins)
PWR_FLAGS = ["VBUS", "GND", "VSYS", "VBAT", "BAT_RAW", "VIN_LDO", "VINT"]  # VINT: DRV8833 internal regulator output, typed power_in in the KiCad library

# ---------------------------------------------------------------------------------------------
# Placement (SPEC board coordinates). See INTERFACE.md for the published connector data.
# ---------------------------------------------------------------------------------------------
PLACE = {
    # interface-fixed parts
    "J1": ("o", 35.0, 3.65, 0),     # USB-C, receptacle front face flush with rear edge Y=0
    "SW1": ("o", 12.0, 2.2, 0),     # slide switch, pins at X=12/14/16, body face at Y=0, actuator 3.0 mm behind Y=0 (rev B1)
    "J2": ("c", 15.0, 47.15, 0),    # battery (front edge, battery bay in front of PCB), pin 1 (BAT+) left
    "J3": ("c", 2.75, 25.0, 90),    # motor L, left edge
    "J4": ("c", 67.25, 25.0, 270),  # motor R, right edge
    "J5": ("c", 10.0, 39.0, 0),     # line L
    "J7": ("c", 34.9, 47.15, 0),    # ultrasonic
    "J6": ("c", 61.0, 39.0, 0),     # line R
    "J8": ("c", 22.5, 36.5, 0),     # expansion
    "D2": ("c", 34.0, 40.0, 90),    # red status LED   } both under the light pipe at (35, 40)
    "D3": ("c", 36.0, 40.0, 90),    # green status LED }
    "SW2": ("c", 57.6, 46.1, 0),    # user/boot button (rev A1: front-right corner)
    "BZ1": ("c", 20.0, 25.0, 0),    # piezo
    "D1": ("c", 26.0, 4.0, 0),      # power LED
    "U1": ("o", 53.0, 8.3, 180),    # ESP32-C3-MINI-1, rev A1: antenna at the REAR edge (Y 0..5.4)
    # free placement
    "R1": ("c", 31.0, 10.2, 90), "R2": ("c", 39.0, 10.2, 90),
    "C1": ("c", 41.0, 7.5, 90),
    "Q1": ("c", 18.5, 41.4, 0), "R8": ("c", 22.0, 41.4, 90),
    "Q2": ("c", 22.0, 10.0, 0), "R9": ("c", 18.5, 10.0, 90),
    "C4": ("c", 28.0, 20.0, 90), "C5": ("c", 49.0, 22.0, 90), "C6": ("c", 31.0, 18.0, 0),
    "R10": ("c", 51.0, 22.0, 90), "R11": ("c", 52.2, 22.0, 90), "C7": ("c", 53.4, 22.0, 90),
    "R12": ("c", 23.0, 4.0, 0),
    "U3": ("c", 27.6, 15.0, 0), "C8": ("c", 24.0, 15.0, 90), "C9": ("c", 32.6, 15.0, 90),
    "D4": ("c", 21.8, 15.6, 90), "D5": ("c", 35.0, 11.6, 0),
    "C10": ("c", 44.0, 12.0, 90), "C11": ("c", 44.0, 15.3, 90), "R13": ("c", 42.2, 12.0, 90), "C12": ("c", 42.2, 14.6, 90),
    "R18": ("c", 54.0, 31.0, 90),
    "R14": ("c", 44.0, 31.0, 90), "R15": ("c", 28.5, 29.0, 0),
    "R16": ("c", 52.5, 31.0, 90), "R17": ("c", 37.7, 40.0, 90), "R6": ("c", 32.3, 40.0, 90),
    "U4": ("c", 38.0, 22.0, 270),
    # DRV8833 support caps sit under their pins (pin 11 VCP / 12 VM / 14 VINT, 0.65 mm pitch) so no escape crosses
    "C16": ("c", 37.5, 17.3, 0), "C17": ("c", 37.98, 15.9, 270), "C15": ("c", 39.0, 16.6, 270),
    "R23": ("c", 42.0, 26.5, 0),
    "RS1": ("c", 43.4, 22.0, 90), "RS2": ("c", 45.7, 22.0, 90), "RS3": ("c", 32.6, 22.0, 90), "RS4": ("c", 30.3, 22.0, 90),
    "R19": ("c", 45.5, 31.0, 90), "R20": ("c", 47.0, 31.0, 90), "R21": ("c", 48.5, 31.0, 90), "R22": ("c", 51.0, 31.0, 90),
    "R24": ("c", 10.0, 33.5, 0), "R25": ("c", 10.0, 32.0, 0), "C18": ("c", 10.0, 30.5, 0),
    "R26": ("c", 60.5, 33.5, 0), "R27": ("c", 60.5, 32.0, 0), "C19": ("c", 60.5, 30.5, 0),
    "R28": ("c", 27.0, 42.0, 0),
    "TP1": ("c", 8.0, 15.0, 0), "TP2": ("c", 8.0, 18.5, 0), "TP3": ("c", 8.0, 11.5, 0), "TP4": ("c", 62.3, 15.0, 0),
    "TP5": ("c", 62.3, 18.5, 0), "TP6": ("c", 62.3, 11.5, 0), "TP7": ("c", 59.0, 22.0, 0),
}

# thermal/ground vias (0.3 mm drill, 0.6 mm pad) in exposed pads, SPEC coords relative to part centre
EP_VIAS = {"U4": [(dx, dy) for dx in (-1.6, -0.55, 0.55, 1.6) for dy in (-0.8, 0.8)]}

# fixed pre-routes (SPEC coordinates), placed before autorouting and kept fixed by it.
# USB-C: the two VBUS pad pairs (A4/B9 left, A9/B4 right) are joined by a via right behind each pad and a
# 0.8 mm bar on B.Cu under the receptacle's signal pins (the standard USB-C 2-layer escape).
# DRV8833: VCP, VM and VINT escape straight down to their caps; VM leaves through a via to B.Cu.
PREROUTE_VIAS = [("VBUS", 32.55, 9.45), ("VBUS", 37.45, 9.45), ("VSYS", 36.55, 16.2), ("MR_OUT1", 39.625, 26.9)]
PREROUTE_TRACKS = [("VBUS", "F.Cu", 0.6, [(32.55, 7.695), (32.55, 9.45)]),
                   ("VBUS", "F.Cu", 0.6, [(37.45, 7.695), (37.45, 9.45)]),
                   ("VBUS", "B.Cu", 0.8, [(32.55, 9.45), (37.45, 9.45)]),
                   ("VCP", "F.Cu", 0.25, [(37.025, 19.1375), (37.025, 17.3)]),
                   ("VSYS", "F.Cu", 0.3, [(37.675, 19.1375), (37.675, 18.2), (37.98, 17.9), (37.98, 16.38)]),
                   ("VSYS", "F.Cu", 0.4, [(37.98, 16.38), (36.75, 16.38), (36.55, 16.2)]),
                   ("VINT", "F.Cu", 0.25, [(38.975, 19.1375), (38.975, 17.5), (39.0, 17.08)]),
                   # rev A1: right-motor output 1 escapes straight up to a via (rest routed by Freerouting)
                   ("MR_OUT1", "F.Cu", 0.4, [(39.625, 24.8625), (39.625, 26.9)])]

MOUNTING_HOLES = [(4, 4), (66, 4), (4, 46), (66, 46)]
BOARD_W, BOARD_H = 70.0, 50.0
# antenna keep-out (no copper, both layers): module antenna region + 1 mm each side, to the front edge
# rev A1: module rotated 180 deg at (53.0, 8.3); antenna = rear 5.4 mm of the module, keep-out +1 mm each side
ANTENNA_KEEPOUT = (53.0 - 6.6 - 1.0, 0.0, 53.0 + 6.6 + 1.0, 8.3 - 2.9)   # x0, y0, x1, y1 = 45.4, 0, 60.6, 5.4

# Net classes for routing (track width mm, clearance mm)
NETCLASS_POWER = (["VBUS", "VBAT", "BAT_RAW", "VIN_LDO", "VSYS", "ML_OUT1", "ML_OUT2", "MR_OUT1", "MR_OUT2",
                   "ML_ISEN", "MR_ISEN", "ML_ISEN_M", "MR_ISEN_M"], 1.0, 0.2)
NETCLASS_3V3 = (["+3V3"], 0.5, 0.2)

# Freerouting widths (must fit into 0.5 mm pitch QFN pads); power nets are widened afterwards
# by gen_pcb.py 'widen' wherever clearance allows (target = NETCLASS width)
ROUTE_WIDTH = (0.25, 0.25)   # signal nets are routed at 0.2 mm (default net class)
