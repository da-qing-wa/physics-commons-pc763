#!/usr/bin/env python3
"""Confirmation only: compare solve_pc763.replay() with the checker's own replay(), exactly.

Usage: python3 crosscheck_vs_checker.py <dir with check.py, records.json, reference/> <dir with solve_pc763.py>
"""
import json, sys
from fractions import Fraction
from pathlib import Path
vdir, sdir = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
sys.path.insert(0, str(vdir)); import check
sys.path.insert(0, str(sdir)); import solve_pc763
config = check.read_json(str(vdir), "records.json")
theirs = check.replay(config)
mine = solve_pc763.replay(vdir)
assert len(theirs) == len(mine) == 15
for i, ((hl, sup, e, er, res), r) in enumerate(zip(theirs, mine), 1):
    same = (hl == abs(r["HL"]), sup == r["support"], e == r["EL"], er == r["EL_replay"],
            res == r["spread"] / abs(r["HL"]))
    print(i, "identical" if all(same) else f"MISMATCH {same}")
bounds = [Fraction(b) for b in json.load(open(sdir / "submission" / "bounds.json"))["loss_lower_bounds"]]
gaps = [sup - b for b, (_, sup, *_rest) in zip(bounds, theirs)]
assert all(g >= 0 for g in gaps)
print("all b_i <= checker supported_loss; max slack =", float(max(gaps)), "(< 1e-24 expected)")
