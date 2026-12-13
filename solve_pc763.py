#!/usr/bin/env python3
"""PC-763 solver: replay the helicity budget of run k4h1d100 from the task.md definitions.

Written from environment/task/task.md, not by importing the checker. All arithmetic is exact
(fractions.Fraction on the archived decimal strings). For each eligible spectrum output it computes

    L_s = H0 - H_L - H_S                      (shell sums)
    L_v = H0 - H_v(t)                         (linear interpolant of the volume diagnostic abm)
    L_j = 2 eta * int_0^t J_v dt              (exact integral of the linear interpolant of jbm)
    S   = min(L_s, L_v, L_j) - 0.02 |H_L|     (largest admissible loss bound)

and writes b_i = S_i rounded down to 24 decimals, so b_i <= S_i exactly.

Usage: python3 solve_pc763.py <verifier_dir> <submission_dir>
"""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

N_SHELLS = 256
K_FORCE = F(4)
ETA = F("0.00003")          # magnetic diffusivity (task.md)
CHI_LO, CHI_HI = F("0.55"), F("0.65")
MARGIN = F("0.02")
DIGITS = 24


def tokens(path):
    return Path(path).read_text(encoding="ascii").split()


def spectrum_blocks(path):
    """Each block: one time token followed by N_SHELLS shell values."""
    tok = tokens(path)
    step = 1 + N_SHELLS
    assert len(tok) % step == 0, f"{path}: token count {len(tok)} not a multiple of {step}"
    return [(F(tok[i]), [F(x) for x in tok[i + 1:i + step]]) for i in range(0, len(tok), step)]


def volume_series(path):
    """Columns found by name from the Pencil Code header line (#--it--t--...--abm--jbm--...)."""
    lines = Path(path).read_text(encoding="ascii").splitlines()
    header = [name for name in lines[0].lstrip("#").split("-") if name]
    it, ia, ij = header.index("t"), header.index("abm"), header.index("jbm")
    rows = []
    for line in lines[1:]:
        if not line.strip() or line.startswith("#"):
            continue
        c = line.split()
        row = (F(c[it]), F(c[ia]), F(c[ij]))
        if rows and row == rows[-1]:
            continue                      # duplicate restart output contributes once
        assert not rows or row[0] > rows[-1][0], f"non-increasing time at {c[it]}"
        rows.append(row)
    assert rows[0][0] == 0, "volume series must start at t = 0"
    return rows


def volume_at(t, rows):
    """Return (H_v(t), L_j(t)) from the piecewise-linear interpolants of abm and jbm."""
    assert rows[0][0] <= t <= rows[-1][0]
    loss = F(0)
    for (t0, a0, j0), (t1, a1, j1) in zip(rows, rows[1:]):
        if t <= t1:
            w = (t - t0) / (t1 - t0)
            a_t = a0 + w * (a1 - a0)
            j_t = j0 + w * (j1 - j0)
            loss += 2 * ETA * (t - t0) * (j0 + j_t) / 2
            return a_t, loss
        loss += 2 * ETA * (t1 - t0) * (j0 + j1) / 2
    raise AssertionError("unreachable")


def floor_decimal(x, digits=DIGITS):
    """Largest decimal with `digits` places that is <= x, formatted as d.ddd...; x must be in [0, 10)."""
    assert 0 <= x < 10
    scaled = (x.numerator * 10**digits) // x.denominator
    s = str(scaled).rjust(digits + 1, "0")
    return s[:-digits] + "." + s[-digits:]


def replay(vdir):
    ref = Path(vdir) / "reference"
    k = [F(x) for x in tokens(ref / "power_krms.dat")[:N_SHELLS]]
    large = [j for j in range(N_SHELLS) if k[j] < K_FORCE]
    small = [j for j in range(N_SHELLS) if k[j] >= K_FORCE]
    rows = volume_series(ref / "time_series.dat")
    h0 = rows[0][1]
    kin = spectrum_blocks(ref / "power_kin.dat")
    mag = spectrum_blocks(ref / "powerhel_mag.dat")
    assert len(kin) == len(mag)
    out = []
    for (t, ek), (tm, hk) in zip(kin, mag):
        assert t == tm
        if not rows[0][0] <= t <= rows[-1][0]:
            continue
        u2 = 2 * sum(ek)
        chi2 = sum(k[j] * hk[j] for j in small) / u2
        if not CHI_LO**2 <= chi2 <= CHI_HI**2:
            continue
        hl = sum(hk[j] for j in large)
        hs = sum(hk[j] for j in small)
        assert hl < 0 < hs, f"sign condition fails at t={float(t)}"
        el = sum(k[j] * abs(hk[j]) for j in large) / u2
        hv, lj = volume_at(t, rows)
        ls, lv = h0 - hl - hs, h0 - hv
        spread = max(ls, lv, lj) - min(ls, lv, lj)
        assert spread <= MARGIN * abs(hl), f"budget audit fails at t={float(t)}"
        support = min(ls, lv, lj) - MARGIN * abs(hl)
        el_replay = el * (h0 - lj - hs) / hl
        out.append(dict(t=t, chi2=chi2, u2=u2, HL=hl, HS=hs, Ls=ls, Lv=lv, Lj=lj,
                        spread=spread, support=support, EL=el, EL_replay=el_replay))
    return out


def main():
    vdir, sdir = sys.argv[1], Path(sys.argv[2])
    rows = replay(vdir)
    bounds = [floor_decimal(r["support"]) for r in rows]
    sdir.mkdir(parents=True, exist_ok=True)
    (sdir / "bounds.json").write_text(json.dumps({"loss_lower_bounds": bounds}, indent=2) + "\n")

    print(f"eligible outputs: {len(rows)}")
    hdr = ("i", "t", "chi", "|H_L|", "L_s", "L_v", "L_j", "argmin", "spread/|H_L|", "S/|H_L|", "b/|H_L|")
    print("{:>2} {:>10} {:>7} {:>11} {:>11} {:>11} {:>11} {:>6} {:>12} {:>9} {:>9}".format(*hdr))
    ratios = []
    for i, (r, b) in enumerate(zip(rows, bounds), 1):
        names = {"L_s": r["Ls"], "L_v": r["Lv"], "L_j": r["Lj"]}
        argmin = min(names, key=lambda n: names[n])
        ratio = F(b) / abs(r["HL"])
        ratios.append(ratio)
        print(f"{i:>2} {float(r['t']):>10.4f} {float(r['chi2'])**0.5:>7.4f} {float(abs(r['HL'])):>11.4e} "
              f"{float(r['Ls']):>11.4e} {float(r['Lv']):>11.4e} {float(r['Lj']):>11.4e} {argmin:>6} "
              f"{float(r['spread'] / abs(r['HL'])):>12.5f} {float(r['support'] / abs(r['HL'])):>9.6f} "
              f"{float(ratio):>9.6f}")
    obj = min(ratios)
    worst = ratios.index(obj) + 1
    print(f"objective min_i b_i/|H_L| = {float(obj):.15f} (output {worst}, t = {float(rows[worst-1]['t'])})")
    print(f"objective exact = {obj}")
    print(f"max support ratio (before rounding) = {float(min(r['support'] / abs(r['HL']) for r in rows)):.15f}")
    print(f"mean spectral E_L = {float(sum(r['EL'] for r in rows) / len(rows)):.6e}; "
          f"mean replayed E_L = {float(sum(r['EL_replay'] for r in rows) / len(rows)):.6e}")
    print(f"max spread/|H_L| = {float(max(r['spread'] / abs(r['HL']) for r in rows)):.6f}")
    print(f"wrote {sdir / 'bounds.json'}")


if __name__ == "__main__":
    main()
