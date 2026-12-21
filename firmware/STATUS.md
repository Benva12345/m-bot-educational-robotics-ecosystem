# Firmware status (v0.1.0)

## Done
All requested modules implemented: motors (DRV8833, LEDC 20 kHz, slow decay, trim, maxspd, ramp), ultrasonic (ISR echo timing, state machine, 25 ms timeout, median-3, 0 = no echo), line sensors, battery (calibrated mV x2, OCV table, hysteresis, lock < 3.45 V, deep sleep < 3.30 V), WS2812 patterns with 40 % cap, piezo sequencer, debounced button + K events, NVS config, NimBLE NUS server (single central, re-advertise, line assembly, MTU-chunked notifications, TX queue), command parser per SPEC section 4, deadman 600 ms, timed `G`, telemetry timer, safestop, USB lockout (`isUsbPowerPresent()` in `power.cpp`), stop on disconnect, task watchdog, factory-test mode, `tools/bletest.py`, host tests, `platformio.ini`.

## Verified (really run)
* arduino-cli 1.6.1, esp32 core 3.3.13, NimBLE-Arduino 2.6.1, FQBN `esp32:esp32:esp32c3:CDCOnBoot=cdc,FlashSize=4M,PartitionScheme=default`, `-Wall -Wextra`: **compiles, no warnings in project files**. Flash 626,761 B (47 % of the 1.25 MB app partition), static RAM 26,628 B (8 % of 320 KB). (The NimBLE host + Wi-Fi-less IDF libs account for most of the flash.)
* Host unit tests: 143 checks, 0 failures (g++ 17, ASan + UBSan).
* `bletest.py` byte-compiles (`py_compile`).

## NOT verified (no hardware, no radio here)
* Nothing has been run on a C3: BLE advertising packet fit (128-bit UUID in adv, name in scan response), MTU negotiation, notify throughput, LEDC duty = 1024 giving a clean constant level on the C3, WS2812 timing through `rgbLedWrite`, ADC calibration/linearity, ultrasonic readings, deep-sleep current, factory-test flow, `bletest.py` against a real robot.
* `platformio.ini` not run (dl.platformio.org / github.io unreachable). Build was done with arduino-cli using manually installed core/tools (index host downloads.arduino.cc unreachable, the esp32 core/toolchain/NimBLE came from github.com). Command line in README is the standard flow.
* `CONFIG_BT_NIMBLE_MAX_CONNECTIONS=1` is passed via `compiler.cpp.extra_flags`; whether the library picks it up in every toolchain was not checked (single-central behaviour also follows from NimBLE stopping advertising on connect).

## Open issues / decisions for the integrator
1. **Factory test entry**: SPEC/brief said "hold button at power-on", but GPIO9 low at reset selects ROM download mode on the C3. Implemented as "hold 2 s within 5 s after boot". Electronics could add a real separate input (e.g. GPIO20) if a power-on hold is wanted.
2. **USB detection** is a heuristic (VSYS > 4.30 V, or USB host SOF seen). Charger-only + switch ON works only if the BQ24075-class charger really lifts VSYS above 4.3 V (confirm in electronics: VSYS regulation voltage; adjust `kExtPowerOnMv` in `battery_logic.h`). TODO: route PGOOD to a GPIO. While USB is present the reported battery mV is VSYS, not the cell; percent is shown as clamped (100 %).
3. **ADC range**: C3 ADC with 11 dB saturates near 2.5 V. VBAT/2 is fine; TCRT5000 AO above ~2.5 V reads 4095 (electronics: consider a 100k/220k divider on the line outputs or check module output swing).
4. Ultrasonic blind zone < 20 mm is reported as 0 (= "clear"); safestop latches for 500 ms on a no-echo after a close reading to compensate.
5. OCV table is a generic Li-ion curve (ESTIMATE); replace with the real cell's data. Under motor load the voltage sags, so percent drops while driving.
6. BLE is unauthenticated/unencrypted in v1: anyone in range can drive an idle robot (deadman and one-central rule limit the impact). Consider a pairing PIN / per-robot key later.
7. Protocol additions (not in SPEC, harmless): `OK B/L/T` acks, `E 2 line` for >100-byte lines, `E 3 usb` / `E 4 battery` info text; no ack for `M`.
8. HW rev string `A` is a placeholder (`MBOT_HW_REV`).
9. No OTA yet (Wi-Fi reserved); partition table is the default 4 MB scheme (1.25 MB app).
