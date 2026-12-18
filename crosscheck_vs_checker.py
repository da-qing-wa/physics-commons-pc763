#!/usr/bin/env python3
"""Confirmation only: compare solve_pc763.replay() with the checker's own replay(), exactly.

Usage: python3 crosscheck_vs_checker.py <dir with check.py, records.json, reference/> <dir with solve_pc763.py>
"""
import sys
from fractions import Fraction
from pathlib import Path
vdir, sdir = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
sys.path.insert(0, str(vdir)); import check
sys.path.insert(0, str(sdir)); import solve_pc763
config = check.read_json(str(vdir), "records.json")
lines = check.reference_text("time_series.dat", config).splitlines()
headers = sum(line.startswith("#") for line in lines)
diagnostics = []
for line in lines:
    if line.strip() and not line.startswith("#"):
        columns = line.split()
        diagnostics.append(tuple(Fraction(columns[i]) for i in (1, 9, 10)))  # t, abm, jbm
repeated = [row[0] for prev, row in zip(diagnostics, diagnostics[1:]) if row == prev]
rows = solve_pc763.volume_series(vdir / "reference" / "time_series.dat")
assert (headers, len(diagnostics), len(rows)) == (4, 6672, 6671)
assert repeated == [Fraction("257.981")] and rows == list(dict.fromkeys(diagnostics))
print(f"{headers} headers, {len(diagnostics)} diagnostic rows, {len(rows)} unique times, "
      f"duplicate at t={float(repeated[0])}")

theirs = check.replay(config)
mine = solve_pc763.replay(vdir)
assert len(theirs) == len(mine) == 15
for i, ((hl, sup, e, er, res), r) in enumerate(zip(theirs, mine), 1):
    same = (hl == abs(r["HL"]), sup == r["support"], e == r["EL"], er == r["EL_replay"],
            res == r["spread"] / abs(r["HL"]))
    assert all(same), f"output {i} mismatch: {same}"
    print(i, "identical")
bounds = check.submitted_bounds(sdir / "submission")
gaps = [sup - b for b, (_, sup, *_rest) in zip(bounds, theirs, strict=True)]
assert all(0 <= g < Fraction(1, 10**24) for g in gaps)
print("all bounds maximal on the 24-place grid, max slack =", float(max(gaps)))
