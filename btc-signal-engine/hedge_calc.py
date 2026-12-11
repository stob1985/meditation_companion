#!/usr/bin/env python3
"""Hedge-kalkulátor (Chento-módszer, dec. 8-i stream / „How to Hedge” videó).

Szabályok, amiket ellenőriz:
  1. A hedge-láb mérete ≤ 70% a domináns pozícióénak („a short mindig kisebb”).
  2. Ha a hedge stopja üt, a NETTÓ eredmény ≥ 0 legyen („a hedge csak a nyereségből eszik, nem veszteség”).
  3. A domináns láb stopja break-even (BE), és a két belépő között nagy rés legyen.
Használat:
  python3 hedge_calc.py --side long --entry 48500 --size 100 --h-entry 50600 --h-size 70 --h-stop 52400 [--price 50700]
A méret tetszőleges egységben (USD névérték vagy BTC-ben kifejezve), a két lábnál ugyanabban.
"""
import argparse


def pnl(side, entry, size, px):
    r = px / entry - 1
    return size * (r if side == "long" else -r)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--side", choices=["long", "short"], required=True, help="a DOMINÁNS pozíció iránya")
    a.add_argument("--entry", type=float, required=True); a.add_argument("--size", type=float, required=True)
    a.add_argument("--h-entry", type=float, required=True); a.add_argument("--h-size", type=float, required=True)
    a.add_argument("--h-stop", type=float, required=True); a.add_argument("--price", type=float)
    o = a.parse_args()
    hs = "short" if o.side == "long" else "long"
    f = lambda x: f"{x:+.2f}"
    print(f"Domináns: {o.side.upper()} {o.entry:,.0f} · méret {o.size:g} · stop BE ({o.entry:,.0f})")
    print(f"Hedge:    {hs.upper()} {o.h_entry:,.0f} · méret {o.h_size:g} ({o.h_size / o.size * 100:.0f}%) · stop {o.h_stop:,.0f}")
    rows = [("hedge stopja üt", o.h_stop), ("hedge belépő", o.h_entry), ("domináns BE-re jön vissza", o.entry)]
    if o.price: rows.insert(0, ("most", o.price))
    print(f"\n{'eset':28s} {'ár':>9s} {'domináns':>9s} {'hedge':>9s} {'nettó':>9s}")
    for n, px in rows:
        d, h = pnl(o.side, o.entry, o.size, px), pnl(hs, o.h_entry, o.h_size, px)
        print(f"{n:28s} {px:>9,.0f} {f(d):>9s} {f(h):>9s} {f(d + h):>9s}")
    d_s, h_s = pnl(o.side, o.entry, o.size, o.h_stop), pnl(hs, o.h_entry, o.h_size, o.h_stop)
    gap = abs(o.h_entry / o.entry - 1) * 100
    print("\nEllenőrzés:")
    print(("✓" if o.h_size <= 0.7 * o.size else "✗") + f" hedge ≤ 70% a domináns méretének ({o.h_size / o.size * 100:.0f}%)")
    print(("✓" if d_s + h_s >= 0 else "✗") + f" hedge-stopnál nettó ≥ 0 (nettó {d_s + h_s:+.2f}: a hedge vesztesége {h_s:+.2f}, a domináns nyeresége {d_s:+.2f})")
    print(f"• rés a két belépő között: {gap:.1f}%" + ("  (kicsi – a két BE-stop egymásba érhet)" if gap < 3 else ""))
    print("• a hedge célja NEM a profit, hanem a domináns pozíció és a nyereség védelme (Chento)")


if __name__ == "__main__":
    main()
