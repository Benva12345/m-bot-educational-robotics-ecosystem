# M-Bot firmware (PCB rev B/B2: 4xAA, two discrete LEDs, optional servo arm)

ESP32-C3-MINI-1 (N4), Arduino-ESP32 core 3.x, NimBLE-Arduino 2.x. Binding interfaces: `../SPEC.md` section 3 (pins) and section 4 (BLE protocol).

```
firmware/
  mbot/                 sketch folder (arduino-cli + PlatformIO src_dir)
    mbot.ino            entry point (setup/loop -> app.cpp)
    app.cpp             main loop, command execution, lockouts, telemetry
    config.h            pin map, PWM, timing constants
    protocol.h          command parser + line assembler        (pure, unit-tested)
    battery_logic.h     4xAA tables, low-battery lock/sleep    (pure, unit-tested)
    arm_logic.h         servo arm slew, throttle, pulse timing  (pure, unit-tested)
    motion_logic.h      deadman, G timing, trim/maxspd, ramp, safestop gate, median, ring buffer (pure, unit-tested)
    motors/ultrasonic/sensors/arm/led/piezo/button/settings/power/ble_link/factory_test .cpp/.h
  test/                 host unit tests (g++), `make -C test`
  tools/bletest.py      QC / bring-up over BLE (bleak)
  platformio.ini
```

## Build

### arduino-cli (tested here)
```sh
arduino-cli config add board_manager.additional_urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core install esp32:esp32@3.3.13        # any 3.x should work
arduino-cli lib install "NimBLE-Arduino@2.6.1"     # must be 2.x (3.x-dev API differs)
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc,FlashSize=4M,PartitionScheme=default,FlashMode=dio \
  --build-property "compiler.cpp.extra_flags=-DCONFIG_BT_NIMBLE_MAX_CONNECTIONS=1" mbot
```
`CDCOnBoot=cdc` is mandatory (the build `#error`s otherwise): UART0 pins GPIO20/21 are the red LED / arm servo and ultrasonic TRIG, so `Serial` must be the native USB port.

### PlatformIO
```sh
pio run            # uses the pioarduino platform (Arduino-ESP32 3.x); official espressif32 is stuck on core 2.x
```
(`platformio.ini` was written but could not be run in the authoring environment: see STATUS.md.)

## Flash (USB-C)
The USB-C port is the ESP32-C3 native USB-Serial-JTAG: no driver chip, no auto-reset on some hosts.

* Normal: `arduino-cli upload -p /dev/ttyACM0 --fqbn <same fqbn as above> mbot` (or `pio run -t upload`). The core auto-resets into the bootloader over USB.
* Manual download mode (blank chip, crashed firmware, or the port does not appear): **hold BOOT (the USER button, GPIO9), tap/replug power or USB, then release BOOT**. The port re-enumerates as "USB JTAG/serial debug unit"; flash, then power-cycle (slide switch off/on).
* Production image (bootloader + partitions + app in one file), written at offset 0:
  `esptool --chip esp32c3 -b 460800 write-flash 0x0 build/mbot.ino.merged.bin`   (esptool 4.x: `write_flash`)
* Motors are locked while a USB host is connected, so test driving on the batteries.

## Factory test (production QC)
GPIO9 is both the user button and the C3 **boot strap**: holding it during power-up enters the ROM download mode instead of running firmware. So the test is entered **after boot**:

1. Switch the robot on (batteries, USB not connected so the motors can run). It chirps, green LED blinks slowly.
2. Within 5 s, **press and hold the button for 2 s**. Factory test starts.
3. Sequence, with beeps (all prompts also print as `FT ...` lines on the USB serial port at 115200 for a fixture):
   LED red/green/both with rising beeps, buzzer sweep, battery voltage check (4.0-6.8 V), motors (L fwd/back, R fwd/back, both: operator confirms both wheels turn the right way; skipped with `FT MOTORS SKIPPED` on USB/low battery),
   servo arm 0 -> 100 -> 0 (only if `C arm 1`: operator checks lift and claw),
   ultrasonic (green LED: hold hand 5-30 cm in front, 10 s), line sensors (yellow = both LEDs: cover left, then right with paper/finger, 10 s each), button (red LED: press, 10 s).
4. Result: green LED + three rising beeps = PASS. Red LED + N beeps = first failed step (1 battery, 2 ultrasonic, 3 line-L, 4 line-R, 5 button). `FT RESULT PASS|FAIL` and `FT MASK <bits>` are printed; the mask is stored in NVS key `qc`.
   With the arm enabled there is no red LED: all prompts and results show on green (use beeps / serial to tell PASS from FAIL).
5. Press the button to reboot into normal mode.

## BLE protocol summary (authoritative text: SPEC.md section 4)
Advertised name `M-Bot-XXXX` (last 2 bytes of the BLE address); Nordic UART service `6E400001-...`, RX write `6E400002`, TX notify `6E400003`. ASCII lines, `\n` terminated, <= 100 bytes. Hardware id in `I` = full BLE public address, 12 hex chars. MTU 247 requested; notifications are chunked to MTU-3 (20 bytes at the default MTU 23); the receiver must re-assemble lines.

| App -> robot | Robot reply |
|---|---|
| `P` | `OK P` |
| `I` | `I <hwid> <fw> <hw_rev> <name>` |
| `M l r` (-100..100) | none on success. Deadman: motors stop 600 ms after the last `M`. Locked: `E 3 usb` / `E 4 battery` (rate-limited to 1/s) |
| `G l r ms` (ms 0..10000) | `OK G` when finished (no deadman). `S` or `M` cancels it (no `OK G`) |
| `S` | `OK S` |
| `B hz ms`, `L r g b`, `T ms`, `C key val`, `W` | `OK B/L/T/C/W` |
| `A pos` (0..100, servo arm) | `OK A` at once, the arm then slews at `armspd`. `E 5 arm` if not enabled, `E 4 battery` on low battery or after a VBAT dip, `E 3 usb` with a USB host, `E 2 A` on bad args |
| bad/unknown | `E 2 <cmd>` / `E 1 <cmd>` |

Robot -> app: `T dist_mm lineL lineR batt_mV batt_pct flags arm_pos` every `T` ms (default 200; dropped when the TX queue is congested), `K 0|1` button, flags 1=USB/charging power, 2=low battery, 4=motors locked, 8=safestop currently blocking (enabled and obstacle < 80 mm), 16=button, 32=arm enabled. `arm_pos` = current slewed position 0..100, -1 when the arm is disabled.

Notes / decisions: `OK` acks are sent for every command except `M` (streamed). `C name` sets a nickname returned in `I`; the advertised name stays `M-Bot-XXXX`. Config values persist in NVS (`trimL`/`trimR`/`maxspd`/`safestop`/`name`/`chem`/`arm`/`armmin`/`armmax`/`armspd`); trim +x % speeds that wheel up by x %, `maxspd` scales both wheels. **`C chem nimh|alk`** (default `nimh`) picks the battery-percent table (4-cell NiMH 1.0-1.35 V/cell, or alkaline 1.0-1.6 V/cell); reported % is clamped to 100.

## Behaviour details (rev B)
* Battery: VBAT_SENSE GPIO0, divider 100k/39k, `Vbat = Vadc x 139/39`. Motors lock below 4.20 V (1.05 V/cell, unlock above 4.40 V), deep sleep below 4.00 V for 2 s (wakes every 30 s to re-check; a flat pack at boot goes straight back to sleep). Flag 2 follows the lock threshold.
* **Motor voltage limit:** TT motors are rated 3-6 V, fresh alkaline gives ~6.4 V. Duty is multiplied by `min(1, 6.0 V / VBAT_filtered)` (94 % at 6.4 V, full below 6.0 V), on top of trim and `maxspd`.
* USB present = USB-Serial-JTAG host connected only (flag 1); motors locked while true. No charger, no PGOOD, no VSYS heuristic.
* Motors: DRV8833, 20 kHz LEDC, **slow decay** (`MBOT_SLOW_DECAY`). One input per motor is static and the other carries the PWM, which moves between IN1/IN2 on direction change (needed to fit the LEDC channels: 2 motors + piezo + 2 LEDs = 5 of 6). 0 -> 100 % ramps in ~330 ms, 100 -> 0 in 100 ms; `S`, deadman, disconnect and lock brake immediately (deadman and disconnect are ramped while carrying, see Servo arm).
* LEDs (40 % cap, LEDC 1 kHz): GREEN GPIO8 active low, RED GPIO20 active high. `L r g b`: r -> red, g -> green, **b is ignored** (yellow = both). Slow green blink = advertising, green steady (dim) = connected (or the user colour), red pulse = low battery, both blink 3x = `W`.
* BLE disconnect stops motors; advertising restarts; one central. Task watchdog 3 s. Safestop (`C safestop 1`): net-forward commands inhibited while distance < 80 mm (release 100 mm); 40/60 mm with the arm enabled and down (see Servo arm).

## Servo arm (add-on, SG90/MG90S)
Signal on **GPIO20** (shared with the red LED; PCB rev B2 fits R28 -> J8 pin 3), power from J8 pin 4. pos 0 = arm down, claw held open by the cam; pos 100 = arm up, claw spring-closed.

| Config | Range (default) | Meaning |
|---|---|---|
| `C arm 0\|1` | (0) | enable the arm. The red LED is then unused, `L` ignores r, patterns are green only (low battery = fast green blink) |
| `C armmin us` / `C armmax us` | 500..2500 (1100 / 1890) | pulse width at pos 0 / 100 (75 deg travel). **Direction is unverified: if the arm moves the wrong way, swap the values** (`C armmin 1890`, `C armmax 1100`) |
| `C armspd pct_per_s` | 10..160 (100) | slew speed; 100 %/s = 75 deg/s, 160 = 120 deg/s. A widened pulse range is also held to 120 deg/s |

* 50 Hz, 14-bit LEDC on its own channel/timer. GPIO20 is driven low first thing at boot. No pulses until the first `A`, which starts them at the assumed park position (0) and then slews. Pulses continue while pos > 0 and stop 1 s after reaching 0.
* Brownout rules: the arm moves only while both |motor command| <= 30 %. Above that a move pauses (position held) and new `A` targets wait, without an error. If VBAT (unfiltered) reads below 4300 mV during a move, pulses stop and `A` returns `E 4` until reboot or `C arm 0` + `C arm 1`.
* No pulses while the motors are locked (low battery, USB host); a move in progress is cancelled. BLE disconnect: the arm stops where it is and holds. `S` stops the wheels only.
* **Safestop with the arm:** when the arm is enabled and down (pos <= 5) the safestop distance is 4 cm (release 6 cm) instead of 8 cm, because the object being approached sits 30-35 mm in front of the eyes (the claw itself is clear of the sonar cone). Arm up or disabled: 8 cm.
* **Carrying (pos > 10):** acceleration and braking are limited to 0 -> 100 % in 0.6 s (with a 40 g load the caster lifts above 0.12 g). Applies to `M`/`G`, deadman, disconnect and safestop, so stopping distances are longer. `S` stays immediate, as do lockouts and deep sleep.
* The position is open loop, so the first `A` can make a physically raised arm jump.

## Host unit tests
`make -C firmware/test` (g++, ASan+UBSan): parser (incl. `C chem`), line assembly, NiMH/alkaline tables, lock/sleep thresholds, chem switch, VBAT duty limit, deadman, G timing, scaling, ramp, obstacle gate, median, ring buffer, servo arm (parsing, errors, slew, throttle, pulse stop, telemetry format).

## QC over BLE
`pip install bleak; python tools/bletest.py scan | ping | info | telemetry | drive --l 60 --r 60 --seconds 2 | raw "G 50 50 800" | qc`
