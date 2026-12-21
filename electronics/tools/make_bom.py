#!/usr/bin/env python3
"""Build electronics/BOM.csv from kicad/design.py + live JLCPCB prices (tools/jlc_cache.jsonl).

Prices: JLCPCB parts-library list price in USD at the quantity tier for a 5-board batch
(qty/board x 5), queried via jlcpcb.com's public part search; excl. VAT, excl. shipping/customs.
JLC 'extended' SMT parts add a one-off feeder fee per unique part per order (integrator figure
$3.07 at the time of writing) -> reported separately.
"""
import os, sys, json, csv, collections, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kicad"))
sys.path.insert(0, HERE)
import design
from jlc_query import query, price, CACHE

BOARDS = 5
EXT_FEE = 3.07

OFFBOARD = [
    # (item, qty/robot, part number, LCSC, note, fallback price USD or None, source if fallback)
    ("18650 Li-ion cell, PROTECTED (PCM), button top, >=2500 mAh", 1, "e.g. protected Samsung 25R/35E or LG MJ1 based cell", None,
     "buy from EU battery dealer; UN38.3 docs required", 7.50, "ESTIMATE (EU retail EUR 6-9, Dec 2026)"),
    ("18650 holder 1-cell with leads", 1, "BH-18650-B1BA002", "C2988620", "verify lead/solder-tag version; screw-secured bay", None, None),
    ("10k NTC thermistor, B3435, epoxy bead with leads", 1, "MF52A103J3435", "C5439713", "glued to the cell holder against the cell, to J2 pin 3 / pin 2", None, None),
    ("TT gear motor 1:48, 3-6 V, double-D shaft", 2, "generic TT 1:48", None, "solder 100 nF ceramic across terminals", 1.60, "ESTIMATE (AliExpress/EU hobby, 2026)"),
    ("Ultrasonic sensor 3.3 V capable (HC-SR04P or RCWL-1601)", 1, "HC-SR04P", None, "must be the 3.0-5.5 V variant", 1.30, "ESTIMATE"),
    ("TCRT5000 line sensor module (with AO output)", 2, "generic TCRT5000 module", None, "optional in kit", 0.45, "ESTIMATE"),
    ("JST-XH housing 2p (motors)", 2, "XHP-2", "C144401", "", None, None),
    ("JST-XH housing 3p (battery+NTC, 2x line)", 3, "XHP-3", "C144402", "", None, None),
    ("JST-XH housing 4p (ultrasonic)", 1, "XHP-4", "C495659", "XHP-4-R used (stock)", None, None),
    ("JST-XH crimp contact", 15, "SXH-001T-P0.6", "C140573", "or buy pre-crimped cable sets", None, None),
    ("Wire 24 AWG (motors/battery) + 26 AWG (sensors), ~1.5 m", 1, "-", None, "", 0.40, "ESTIMATE"),
    ("100 nF ceramic capacitor across each motor (THT)", 2, "50V X7R 2.54 mm", None, "EMC: motor noise suppression", 0.03, "ESTIMATE"),
]


def latest_prices():
    d = {}
    if os.path.exists(CACHE):
        for line in open(CACHE):
            r = json.loads(line)
            d[r["lcsc"]] = r
    return d


def get(lcsc, cache):
    if lcsc in cache:
        return cache[lcsc]
    for p in query(lcsc, 20):
        if p["componentCode"] == lcsc:
            r = dict(ts=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), kw=lcsc, lcsc=lcsc,
                     model=p["componentModelEn"], brand=p.get("componentBrandEn"), pkg=p.get("componentSpecificationEn"),
                     lib=p["componentLibraryType"], preferred=p.get("preferredComponentFlag"), stock=p["stockCount"],
                     usd1=price(p, 1), usd10=price(p, 10), usd100=price(p, 100), tiers=p.get("componentPrices"))
            open(CACHE, "a").write(json.dumps(r) + "\n")
            cache[lcsc] = r
            return r
    return None


def tier_price(r, q):
    if r.get("tiers"):
        for t in r["tiers"]:
            if t["startNumber"] <= q and (t["endNumber"] == -1 or q <= t["endNumber"]):
                return t["productPrice"]
    return r["usd1"] if q < 10 else (r["usd10"] if q < 100 else r["usd100"])


def main():
    cache = {}
    # always refresh from the API so the BOM shows today's prices/stock
    lines = collections.OrderedDict()
    for ref, (lid, val, fp, lcsc, mpn, pinmap, asm) in design.PARTS.items():
        if asm == "PAD":
            continue
        key = (lcsc, val, asm)
        lines.setdefault(key, dict(refs=[], val=val, mpn=mpn, fp=fp.split(":")[1], asm=asm, lcsc=lcsc))["refs"].append(ref)
    rows = []
    total = 0.0
    ext_smt = set()
    for key, L in lines.items():
        r = get(L["lcsc"], cache)
        qty = len(L["refs"]) if L["asm"] != "DNP" else 0
        up = tier_price(r, max(qty * BOARDS, 1)) if r else None
        lib = (r["lib"] if r else "?")
        libtxt = {"base": "basic", "expand": "extended"}.get(lib, lib) + (" (preferred)" if r and r.get("preferred") else "")
        if L["asm"] == "SMT" and lib == "expand" and not (r and r.get("preferred")):
            ext_smt.add(L["lcsc"])
        ext = (up or 0) * qty
        total += ext
        asm = {"SMT": "JLC SMT", "THT": "THT hand-soldered (not in JLC CPL)", "DNP": "do not populate"}[L["asm"]]
        rows.append([",".join(L["refs"]), qty, L["val"], L["mpn"] or "", L["lcsc"], r["model"] if r else "",
                     "%.4f" % up if up is not None else "", "%.4f" % ext, libtxt, r["stock"] if r else "", asm,
                     "JLCPCB parts API (jlcpcb.com) list price @%d pcs" % max(qty * BOARDS, 1), r["ts"][:10] if r else "",
                     "USD excl. VAT"])
    off_total = 0.0
    off_rows = []
    for item, qty, pn, lcsc, note, fb, src in OFFBOARD:
        r = get(lcsc, cache) if lcsc else None
        if r:
            up = tier_price(r, qty * BOARDS); s = "JLCPCB/LCSC parts API list price @%d pcs" % (qty * BOARDS); dt = r["ts"][:10]
        else:
            up, s, dt = fb, src, "2026-12-21"
        off_total += up * qty
        off_rows.append(["OFF-BOARD", qty, item, pn, lcsc or "", note, "%.4f" % up, "%.4f" % (up * qty), "", "", "off-board (kit)", s, dt,
                         "USD excl. VAT" if r else "ESTIMATE, EUR~USD, incl. VAT retail"])
    hdr = ["ref", "qty_per_board", "value", "part_number", "lcsc", "lcsc_model", "unit_price_usd", "ext_price_usd",
           "jlc_library", "jlc_stock", "assembly", "source", "date", "vat_status"]
    out = os.path.join(HERE, "..", "BOM.csv")
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(hdr)
        w.writerows(rows)
        w.writerow([])
        w.writerows(off_rows)
        w.writerow([])
        w.writerow(["SUMMARY", "", "on-board parts per board (USD, excl. VAT)", "", "", "", "", "%.2f" % total])
        w.writerow(["SUMMARY", "", "off-board kit items per robot (mixed; see vat_status)", "", "", "", "", "%.2f" % off_total])
        w.writerow(["SUMMARY", len(ext_smt), "unique JLC EXTENDED SMT parts (feeder fee each, per order)", "", " ".join(sorted(ext_smt)), "",
                    "%.2f" % EXT_FEE, "%.2f" % (len(ext_smt) * EXT_FEE / BOARDS), "", "", "", "fee per board at %d boards" % BOARDS])
    print(f"on-board parts/board ${total:.2f}; off-board ${off_total:.2f}; extended SMT parts: {len(ext_smt)} -> {sorted(ext_smt)}")


if __name__ == "__main__":
    main()
