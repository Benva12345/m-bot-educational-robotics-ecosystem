#!/usr/bin/env python3
"""M-Bot BLE QC / bring-up tool (needs: pip install bleak).

  python bletest.py scan
  python bletest.py ping   [--name M-Bot-1A2B | --addr XX:..]
  python bletest.py info
  python bletest.py telemetry [--seconds 10]
  python bletest.py drive  --l 60 --r 60 --seconds 1.5     # streams M at 10 Hz, then S
  python bletest.py raw "G 50 50 800"                      # send any protocol line, print replies
  python bletest.py qc                                     # automated bench check (robot on blocks / battery power!)

The robot is found by advertised name prefix "M-Bot-" (first match) unless --name / --addr is given.
Protocol: ../../SPEC.md section 4.  Lines are '\n' terminated ASCII, <= 100 bytes.
"""
import argparse
import asyncio
import sys
import time

from bleak import BleakClient, BleakScanner

NUS_SERVICE = "6E400001-B5A3-F393-E0A9-E50E24DCCA9E"
NUS_RX = "6E400002-B5A3-F393-E0A9-E50E24DCCA9E"   # app -> robot (write)
NUS_TX = "6E400003-B5A3-F393-E0A9-E50E24DCCA9E"   # robot -> app (notify)


class Robot:
    def __init__(self, client: BleakClient):
        self.c = client
        self.buf = b""
        self.lines: asyncio.Queue[str] = asyncio.Queue()
        self.telemetry = None  # last parsed telemetry dict

    def _on_notify(self, _char, data: bytearray):
        self.buf += bytes(data)
        while b"\n" in self.buf:
            line, self.buf = self.buf.split(b"\n", 1)
            text = line.decode("ascii", "replace").strip()
            if not text:
                continue
            if text.startswith("T "):
                p = text.split()
                if len(p) == 8:
                    try:
                        self.telemetry = dict(dist=int(p[1]), lineL=int(p[2]), lineR=int(p[3]),
                                              mv=int(p[4]), pct=int(p[5]), flags=int(p[6]), arm=int(p[7]), t=time.time())
                    except ValueError:
                        pass
            self.lines.put_nowait(text)

    async def start(self):
        await self.c.start_notify(NUS_TX, self._on_notify)

    async def send(self, line: str):
        data = (line.strip() + "\n").encode("ascii")
        if len(data) > 101:
            raise ValueError("line too long (max 100 bytes)")
        chunk = max(20, (getattr(self.c, "mtu_size", 23) or 23) - 3)
        for i in range(0, len(data), chunk):
            await self.c.write_gatt_char(NUS_RX, data[i:i + chunk], response=False)

    async def expect(self, prefix: str, timeout=2.0, skip_telemetry=True) -> str:
        """Wait for a line starting with prefix (ignores telemetry and unrelated lines)."""
        end = time.time() + timeout
        while True:
            left = end - time.time()
            if left <= 0:
                raise TimeoutError(f"no '{prefix}' reply within {timeout}s")
            line = await asyncio.wait_for(self.lines.get(), left)
            if line.startswith(prefix):
                return line
            if line.startswith("E "):
                raise RuntimeError(f"robot error: {line}")

    async def cmd(self, line: str, ack: str, timeout=2.0) -> str:
        await self.send(line)
        return await self.expect(ack, timeout)


async def find(args):
    if args.addr:
        return args.addr
    print("scanning ...", file=sys.stderr)
    devs = await BleakScanner.discover(timeout=args.scan_time, return_adv=True)
    cands = []
    for addr, (dev, adv) in devs.items():
        name = adv.local_name or dev.name or ""
        has_nus = NUS_SERVICE.lower() in [u.lower() for u in (adv.service_uuids or [])]
        if name.startswith("M-Bot-") or has_nus:
            cands.append((adv.rssi, name, addr))
    if args.name:
        cands = [c for c in cands if c[1] == args.name]
    if not cands:
        sys.exit("no M-Bot found (is it on, not charging-only, not connected to another phone?)")
    cands.sort(reverse=True)
    print(f"using {cands[0][1]} {cands[0][2]} (rssi {cands[0][0]})", file=sys.stderr)
    return cands[0][2]


async def do_scan(args):
    devs = await BleakScanner.discover(timeout=args.scan_time, return_adv=True)
    for addr, (dev, adv) in sorted(devs.items(), key=lambda kv: -kv[1][1].rssi):
        name = adv.local_name or dev.name or ""
        if name.startswith("M-Bot-"):
            print(f"{name:12s} {addr}  rssi {adv.rssi}")


async def stream_drive(r: Robot, l: int, rr: int, seconds: float):
    end = time.time() + seconds
    while time.time() < end:
        await r.send(f"M {l} {rr}")
        await asyncio.sleep(0.1)   # must stay well below the 600 ms deadman
    await r.cmd("S", "OK S")


async def qc(r: Robot):
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        ok &= bool(cond)
        print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")

    t0 = time.time(); await r.cmd("P", "OK P"); check("ping", True, f"{(time.time()-t0)*1000:.0f} ms")
    info = (await r.cmd("I", "I ")).split()
    check("info", len(info) == 5, " ".join(info))
    await r.cmd("T 100", "OK T")
    await asyncio.sleep(0.6)
    tel = r.telemetry
    check("telemetry arrives", tel is not None and time.time() - tel["t"] < 0.5)
    if tel:
        check("battery 3.0-4.4 V", 3000 <= tel["mv"] <= 4400, f"{tel['mv']} mV {tel['pct']} %")
        check("flags sane", tel["flags"] < 64, f"flags={tel['flags']}")
        locked = bool(tel["flags"] & 4)
    else:
        locked = True
    for rgb in ("255 0 0", "0 255 0", "0 0 255", "255 255 255"):
        await r.cmd(f"L {rgb}", "OK L"); await asyncio.sleep(0.4)
    await r.cmd("L 0 255 0", "OK L")
    await r.cmd("B 2000 200", "OK B")
    await r.cmd("W", "OK W"); await asyncio.sleep(1.3)
    await r.cmd("C trimL 0", "OK C"); await r.cmd("C trimR 0", "OK C"); await r.cmd("C maxspd 100", "OK C")
    # bad input handling
    await r.send("Z 1"); check("unknown cmd -> E 1", (await r.lines_until("E ")).startswith("E 1 Z"))
    await r.send("M 500 0"); check("bad args -> E 2", (await r.lines_until("E ")).startswith("E 2 M"))
    if locked:
        await r.send("M 50 50")
        e = await r.lines_until("E ")
        check("motors locked reply (USB/low batt)", e.startswith(("E 3", "E 4")), e)
        print("motors locked -> unplug USB / charge battery and re-run for the drive tests")
    else:
        # deadman: one M, then silence -> must stop by itself (observe the wheels!)
        await r.send("M 50 50"); await asyncio.sleep(0.2)
        print("  wheels should turn now and STOP by themselves after ~0.6 s (deadman) ...")
        await asyncio.sleep(1.2)
        t0 = time.time(); await r.send("G 50 50 600"); await r.expect("OK G", 3.0)
        check("timed move G acks after ~0.6 s", 0.4 < time.time() - t0 < 1.5, f"{time.time()-t0:.2f}s")
        await stream_drive(r, 50, -50, 1.0)
    await r.cmd("T 0", "OK T")
    print("QC", "PASS" if ok else "FAIL")
    return ok


async def lines_until(self, prefix, timeout=2.0):
    return await self.expect(prefix, timeout)
Robot.lines_until = lines_until


async def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["scan", "ping", "info", "telemetry", "drive", "raw", "qc"])
    ap.add_argument("text", nargs="?", help="line for 'raw'")
    ap.add_argument("--name"); ap.add_argument("--addr")
    ap.add_argument("--scan-time", type=float, default=5.0)
    ap.add_argument("--seconds", type=float, default=10.0)
    ap.add_argument("--l", type=int, default=50); ap.add_argument("--r", type=int, default=50)
    args = ap.parse_args()

    if args.action == "scan":
        return await do_scan(args)
    addr = await find(args)
    async with BleakClient(addr, timeout=15.0) as client:
        r = Robot(client)
        await r.start()
        if args.action == "ping":
            t0 = time.time(); print(await r.cmd("P", "OK P"), f"{(time.time()-t0)*1000:.0f} ms")
        elif args.action == "info":
            print(await r.cmd("I", "I "))
        elif args.action == "telemetry":
            end = time.time() + args.seconds
            while time.time() < end:
                try:
                    print(await asyncio.wait_for(r.lines.get(), 1.0))
                except asyncio.TimeoutError:
                    pass
        elif args.action == "drive":
            try:
                await stream_drive(r, args.l, args.r, args.seconds if args.seconds != 10.0 else 1.5)
            finally:
                await r.send("S")
        elif args.action == "raw":
            await r.send(args.text or "P")
            end = time.time() + 1.5
            while time.time() < end:
                try:
                    print(await asyncio.wait_for(r.lines.get(), max(0.05, end - time.time())))
                except asyncio.TimeoutError:
                    break
        elif args.action == "qc":
            sys.exit(0 if await qc(r) else 1)


if __name__ == "__main__":
    asyncio.run(main())
