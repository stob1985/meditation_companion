#!/usr/bin/env python3
"""FlowX új-funkció kereső (CLAUDE.md 3/4. szabály, docs/CHENTO_FLOWX.md).

Lefuttatja a tools/flowx_discover.js-t (Playwright, belépés nélkül), és összeveti a talált végpontokat és menüpontokat
a docs/flowx_api_ismert.txt listával. Ha valami ÚJ: kiírja → meg kell vizsgálni (WF6/WF4), és ha hasznos, beépíteni.
Gyorsítótár: data/flowx_api_scan.json; 6 órán belül nem fut újra (--force: mindenképp).
A kereskedési/fiók végpontok (/api/v1–v3, exchange-oauth, venue-socket, auth) magánfiókhoz kellenek → nem relevánsak.
"""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWN = os.path.join(HERE, "docs", "flowx_api_ismert.txt")
CACHE = os.path.join(HERE, "data", "flowx_api_scan.json")
IGNORE = ("/api/v1/", "/api/v2/", "/api/v3/", "/api/exchange-oauth", "/api/venue-socket", "/api/auth")


def known():
    s = set()
    for ln in open(KNOWN, encoding="utf-8"):
        ln = ln.split("#")[0].strip()
        if ln:
            s.add(ln)
    return s


def scan(force=False):
    if not force and os.path.exists(CACHE) and time.time() - os.path.getmtime(CACHE) < 6 * 3600:
        return json.load(open(CACHE)), True
    r = subprocess.run(["node", os.path.join(HERE, "tools", "flowx_discover.js")], capture_output=True, text=True, timeout=180)
    d = json.loads(r.stdout.strip().splitlines()[-1])
    d["ts"] = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
    json.dump(d, open(CACHE, "w"), indent=1)
    return d, False


def main(force=False):
    try:
        d, cached = scan(force)
    except Exception as e:
        print(f"   FlowX-felderítés nem futott le: {str(e)[:120]} (a teendő: kézzel `python3 tools/flowx_discover.py --force`)")
        return []
    k = known()
    items = [a for a in d["apis"] if not a.startswith(IGNORE)] + \
            [c.split("flowx.trade", 1)[1] for c in d["calls"] if not c.split("flowx.trade", 1)[1].startswith(IGNORE)] + \
            ["nav:" + n for n in d["nav"]]
    new = sorted({i for i in items if i not in k and not any(i.startswith(x.rstrip("*")) for x in k if x.endswith("*"))})
    src = f"gyorsítótár {d['ts']}" if cached else f"friss {d['ts']}"
    if new:
        print(f"   ⚠ ÚJ FlowX-elem ({src}): " + ", ".join(new))
        print("     → vizsgáld meg (WF6), és ha hasznos a döntéshez, építsd be (flowx_deep.py) + vedd fel a docs/flowx_api_ismert.txt-be")
    else:
        print(f"   nincs új FlowX-végpont vagy menüpont ({src}; {len(set(items))} ismert elem)")
    return new


if __name__ == "__main__":
    main("--force" in sys.argv)
