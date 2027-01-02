#!/usr/bin/env python3
"""Regressziós teszt: ismert múltbeli jeleknél a figyelőnek az ÁRFELTÉTELT fel kell ismernie.
(Az L/S, Coinbase, elnyelés élő érték, ezért 'tökéletes' helyett az árfeltételt ellenőrizzük.)
Futtatás: python3 watch_selftest.py   → 0 = OK, 1 = HIBA"""
import os, subprocess, sys
CASES = [("2026-12-03 08:03", "S5"), ("2026-12-03 12:03", "S4"), ("2026-12-03 12:03", "S5"), ("2026-12-04 20:03", "S6"),
         ("2026-04-06 00:03", "L3"), ("2026-07-04 00:03", "L3"),
         ("2026-08-07 16:03", "S7"), ("2026-04-22 20:03", "S7"),
         ("2026-11-24 00:03", "S9"), ("2026-11-28 00:03", "S9"),
         ("2027-01-01 22:03", "S11")]
bad = 0
for t, setup in CASES:
    env = dict(os.environ, WATCH_NOW=t, WATCH_NO_NOTIFY="1")
    out = subprocess.run([sys.executable, "watch.py", "--no-notify"], env=env, capture_output=True, text=True,
                         cwd=os.path.dirname(os.path.abspath(__file__))).stdout
    ok = any(setup in line and ("TÖKÉLETES" in line or "árfeltétel teljesült" in line or "NEM tökéletes" in line)
             for line in out.splitlines())
    print(f"{'OK ' if ok else 'HIBA'}  {t} UTC  {setup}")
    bad += not ok
    if "FIGYELŐ HIBA" in out:
        print("   adat-hiba:", [l for l in out.splitlines() if ":" in l and "adat" in l][:3])
sys.exit(1 if bad else 0)
