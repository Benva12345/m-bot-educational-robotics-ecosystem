# Firmware status (v0.3.0, PCB rev B/B2)

## Servo arm add-on
`A <pos>`, `C arm/armmin/armmax/armspd` (NVS), telemetry 7th value `arm_pos` and flag 32, 50 Hz 14-bit servo on GPIO20, brownout rules (move only with motor commands <= 30 %, stop and latch below 4300 mV, no pulses while locked), 120 deg/s cap, defaults 1100/1890 us (75 deg, armspd max 160), 0.6 s motor ramp while carrying, 4 cm safestop with the arm down, hold on disconnect, factory-test step. Also fixed: LEDs are now initialised before the boot battery gate (the rev B red warning blink was never shown). `bletest.py` updated for the longer telemetry line.
Open: arm direction unverified (swap armmin/armmax); safestop stopping distance with the carry ramp and the caster-lift limit are unmeasured; not tried with a real servo (stall current, buzz, GPIO20 level during boot, whether the red LED on the shared net glows with servo pulses).

## Rev B changes (from rev A firmware)
4xAA battery table/thresholds (lock 4.20 V, sleep 4.00 V), `C chem nimh|alk` (NVS), VBAT divider 139/39, USB = USB-Serial-JTAG host only (PGOOD and VSYS heuristic removed), RGB LED replaced by green (GPIO8, active low) + red (GPIO20) LEDC LEDs (`L` blue ignored), motors use one LEDC channel each (PWM pin moves IN1/IN2) to fit the 6 channels, VBAT-compensated duty limit min(1, 6 V/VBAT), factory test adapted. Line-sensor x43/33 rescale unchanged.

## Verified
* arduino-cli 1.6.1, esp32 core 3.3.13, NimBLE 2.6.1, `esp32:esp32:esp32c3:CDCOnBoot=cdc,FlashSize=4M,PartitionScheme=default`, `-Wall -Wextra`: compiles, no project warnings. Flash 630,119 B (48 %), RAM 26,708 B (8 %).
* Host tests: 285 checks, 0 failures.
* NOT run on hardware: BLE, LEDC duty = 2^bits as constant level (used for motor full-on, LED off), moving the PWM between motor pins at direction change (passes through zero speed, brake in between), ADC accuracy at 100k/39k, factory test, `bletest.py`, PlatformIO build.

## Open issues
1. Factory test is entered by holding the button 2 s within 5 s after boot (GPIO9 low at reset = ROM download mode).
2. A USB wall charger (no data host) is not detected as "USB present" (irrelevant without a charger; the lock only guards programming cables).
3. GPIO8 (green, active low) and GPIO20 are LEDC outputs from setup; GPIO8 stays high-impedance with the pull-up until `led::begin()` (LED off).
4. Battery tables are generic ESTIMATES; measure the cells shipped. Percent drops under motor load (sag). NiMH is the default: fresh alkaline reads 100 % until it sags.
5. VBAT limit uses the filtered VBAT (tau 300 ms) which sags under load, so the limit is slightly conservative-high (less limiting) while driving; revisit with measurements.
6. BLE unauthenticated; HW rev "B"; no OTA; 4 MB default partitions. Protocol additions as before (`OK B/L/T/C/W` acks, no ack for `M`, `E 2 line`), plus `C chem`, `A`, `E 5 arm`.
