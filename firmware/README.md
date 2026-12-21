# M-Bot firmware

ESP32-C3-MINI-1 (N4), Arduino-ESP32 core 3.x, NimBLE-Arduino 2.x. Binding interfaces: `../SPEC.md` section 3 (pins) and section 4 (BLE protocol).

```
firmware/
  mbot/                 sketch folder (arduino-cli + PlatformIO src_dir)
    mbot.ino            entry point (setup/loop -> app.cpp)
    app.cpp             main loop, command execution, lockouts, telemetry
    config.h            pin map, PWM, timing constants
    protocol.h          command parser + line assembler        (pure, unit-tested)
    battery_logic.h     OCV table, low-batt/sleep/USB-by-VSYS  (pure, unit-tested)
    motion_logic.h      deadman, G timing, trim/maxspd, ramp, safestop gate, median, ring buffer (pure, unit-tested)
    motors/ultrasonic/sensors/led/piezo/button/settings/power/ble_link/factory_test .cpp/.h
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
`CDCOnBoot=cdc` is mandatory (the build `#error`s otherwise): UART0 pins GPIO20/21 are the charger PGOOD input and ultrasonic TRIG, so `Serial` must be the native USB port.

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
* Motors are locked while USB is connected, so test driving on the battery.

## Factory test (production QC)
GPIO9 is both the user button and the C3 **boot strap**: holding it during power-up enters the ROM download mode instead of running firmware. So the test is entered **after boot**:

1. Switch the robot on (battery, USB not connected so the motors can run). It chirps, LED blinks blue.
2. Within 5 s, **press and hold the button for 2 s**. Factory test starts.
3. Sequence, with beeps (all prompts also print as `FT ...` lines on the USB serial port at 115200 for a fixture):
   LED red/green/blue/white with rising beeps, buzzer sweep, battery voltage check (3.0-4.5 V), motors (L fwd/back, R fwd/back, both: operator confirms both wheels turn the right way; skipped with `FT MOTORS SKIPPED` on USB/low battery),
   ultrasonic (LED blue: hold hand 5-30 cm in front, 10 s), line sensors (LED cyan: cover left, then right with paper/finger, 10 s each), button (LED white: press, 10 s).
4. Result: green LED + three rising beeps = PASS. Red LED + N beeps = first failed step (1 battery, 2 ultrasonic, 3 line-L, 4 line-R, 5 button). `FT RESULT PASS|FAIL` and `FT MASK <bits>` are printed; the mask is stored in NVS key `qc`.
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
| bad/unknown | `E 2 <cmd>` / `E 1 <cmd>` |

Robot -> app: `T dist_mm lineL lineR batt_mV batt_pct flags` every `T` ms (default 200; dropped when the TX queue is congested), `K 0|1` button, flags 1=USB/charging power, 2=low battery, 4=motors locked, 8=safestop currently blocking (enabled and obstacle < 80 mm), 16=button.

Notes / decisions: `OK` acks are sent for every command except `M` (streamed). `C name` sets a nickname returned in `I`; the advertised name stays `M-Bot-XXXX` so apps can always find robots. Name must be 1-12 printable chars without spaces. Config values persist in NVS (`trimL`/`trimR`/`maxspd`/`safestop`/`name`); trim +x % speeds that wheel up by x %, `maxspd` scales both wheels.

## Behaviour details
* Motors: DRV8833, 20 kHz LEDC, **slow decay** (switch `MBOT_SLOW_DECAY` in `config.h`; fast decay = coast during PWM off). 0 -> 100 % ramps in ~330 ms, 100 -> 0 in 100 ms; `S`, deadman, disconnect and lock brake immediately. Stop = brake (both inputs high), lock = coast.
* Lockouts: USB/charger present (see `power.cpp`: `isUsbPowerPresent()`, VSYS > 4.30 V or USB host seen) or battery < 3.45 V (unlocks above 3.60 V). Below 3.30 V for 2 s -> deep sleep, wakes every 30 s to re-check (button cannot wake a C3 from deep sleep on GPIO9). A cell that is empty at boot goes straight back to sleep.
* LED (40 % brightness cap): blue blink = advertising, user colour (default green) = connected, red pulse = low battery, amber breathing = USB power, white blink = `W`.
* BLE disconnect stops motors; advertising restarts automatically; one central at a time.
* Watchdog: 3 s task WDT on the main loop (panic -> reset; DRV8833 inputs fall to pull-downs = coast).
* Safestop (`C safestop 1`): net-forward commands (l + r > 0) are inhibited while the median distance < 80 mm (released at 100 mm). Reverse and spin-in-place stay allowed.

## Host unit tests
`make -C firmware/test` (g++, ASan+UBSan): parser, line assembly, battery table/hysteresis/USB detection, deadman, G timing, scaling, ramp, obstacle gate, median, ring buffer.

## QC over BLE
`pip install bleak; python tools/bletest.py scan | ping | info | telemetry | drive --l 60 --r 60 --seconds 2 | raw "G 50 50 800" | qc`
