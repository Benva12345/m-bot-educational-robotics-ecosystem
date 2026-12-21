#!/usr/bin/env python3
"""Query JLCPCB's public parts search (same endpoint the jlcpcb.com parts page uses).
Usage: jlc_query.py KEYWORD [KEYWORD...]  -> prints C#, model, package, basic/extended, stock, unit USD @1/@10
Results are also appended as JSON lines to tools/jlc_cache.jsonl with a UTC timestamp (price evidence)."""
import json, sys, datetime, urllib.request, os
URL = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
CACHE = os.path.join(os.path.dirname(__file__), "jlc_cache.jsonl")

def query(kw, n=8):
    body = json.dumps({"keyword": kw, "currentPage": 1, "pageSize": n}).encode()
    req = urllib.request.Request(URL, body, {"Content-Type": "application/json", "User-Agent": "mbot-bom-check"})
    d = json.load(urllib.request.urlopen(req, timeout=40))
    return (d.get("data") or {}).get("componentPageInfo", {}).get("list") or []

def price(p, q):
    for t in p.get("componentPrices") or []:
        if t["startNumber"] <= q and (t["endNumber"] == -1 or q <= t["endNumber"]):
            return t["productPrice"]
    return None

if __name__ == "__main__":
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    with open(CACHE, "a") as f:
        for kw in sys.argv[1:]:
            print(f"== {kw}")
            for p in query(kw):
                rec = dict(ts=ts, kw=kw, lcsc=p["componentCode"], model=p["componentModelEn"],
                           brand=p.get("componentBrandEn"), pkg=p.get("componentSpecificationEn"),
                           lib=p["componentLibraryType"], preferred=p.get("preferredComponentFlag"),
                           stock=p["stockCount"], usd1=price(p, 1), usd10=price(p, 10), usd100=price(p, 100),
                           desc=p.get("describe"))
                f.write(json.dumps(rec) + "\n")
                print(f"  {rec['lcsc']:<10} {rec['model'][:28]:<28} {str(rec['pkg'])[:14]:<14} {rec['lib']:<8}{'P' if rec['preferred'] else ' '} stock={rec['stock']:<8} $1={rec['usd1']} $10={rec['usd10']}")
