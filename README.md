# PC-763: resistive share ≥ 0.7626 of the large-scale helical magnetic energy in run k4h1d100 (0.55 ≤ χ ≤ 0.65)

**Result.** We replayed the magnetic-helicity budget of the archived Zhou–Blackman run `k4h1d100`
(run A6, Pm = 100, instantaneous Rm ≈ 478–520) exactly, in rational arithmetic. At every one of the
15 eligible spectral outputs in the dynamical-quenching window 0.55 ≤ χ ≤ 0.65
(t = 1012.5015 … 1127.5015), the helicity loss supported by all three budgets, after the checker's
2% margin, is at least

    min_i b_i / |H_L(t_i)| = 239506440029187266899/314044999994300000000 ≈ 0.762650066

of the large-scale magnetic helicity. The paper's T_D < T_R corresponds to the record value 1/2.

**Checker verdict** (official `tests/verifier/check.py` of the PC-000763 package, run with
`python3 -I` from a separate copy):

    {"valid": true, "level": "A", "milestone": "L3", "score": 0.7626500661801154, "objective": 0.7626500661801154, "objective_exact": "239506440029187266899/314044999994300000000", "improves_record": true, "outputs": 15, "mean_spectral_energy": 0.2871287464331425, "mean_replayed_energy": 0.28482930091375114, "max_relative_budget_residual": 0.00962397996463115, "message": "Resistive share checked against spectral, volume and integrated helicity budgets."}

## What the bound means

Zhou and Blackman split the normalized large-scale energy as Ẽ_L = T_D + T_R (their Eq. (7)).
T_D = −(k₁/s₁) H₂/u²_rms is "purely dynamic", and T_R = k₁ΔH/(s₁u²_rms) "is from the resistive
loss of magnetic helicity". The prefactor k₁/(s₁u²_rms) is the same in both terms, so the ratio
T_R/Ẽ_L equals the share of the large-scale helicity H_L that is supplied by the net helicity
change ΔH rather than by the small-scale helicity H_S. That is the loss L divided by |H_L|, apart
from the archived seed H₀ = −7.6·10⁻¹⁵, which is negligible here and is kept in the replay.

Near χ = 0.6 the paper states that T_D < T_R, i.e. T_R/Ẽ_L > 1/2, and reads this as the reason
the pre-quenched field strength still depends on Rm. This submission puts a pointwise number on
that statement for run A6. At every sampled output in the window, resistive helicity dissipation
accounts for more than 76% of the large-scale helical magnetic energy, even after the
conservative audit below. Without the 2% scoring margin, the smallest loss estimate is 78.3–84.3%
of |H_L| across the window.

## Method

Script: `solve_pc763.py`. It was written from the definitions in task.md and does not import the
checker.

1. Shells k_j are the first 256 entries of `power_krms.dat`. At each spectrum time:
   - U² = 2 Σ_j K_j;
   - H_L = Σ_{k_j<4} H_j and H_S = Σ_{k_j≥4} H_j;
   - χ² = Σ_{k_j≥4} k_j H_j / U².

   A spectrum time is eligible if it lies inside the volume time series and
   0.55² ≤ χ² ≤ 0.65². There are 15 eligible outputs, all with H_L < 0 < H_S.
2. There are three independent estimates of the helicity lost up to t_i:
   - **L_s** = H₀ − H_L − H_S, from the shell sums;
   - **L_v** = H₀ − H_v(t_i), with H_v the linear interpolant of the volume diagnostic `abm`;
   - **L_j** = 2η ∫₀^{t_i} J_v dt, the exact integral of the linear interpolant of the
     current-helicity diagnostic `jbm` (η = 3·10⁻⁵). Four duplicate restart rows are counted once.

   The three estimates agree to within 0.97% of |H_L| everywhere, which passes the checker's 2%
   audit. L_j is the smallest at every output.
3. The largest admissible bound is S_i = min(L_s, L_v, L_j) − 0.02|H_L|. Each b_i is S_i rounded
   **down** to 24 decimals, so b_i ≤ S_i holds exactly and the objective is the attainable maximum
   to within about 10⁻²¹. The binding output is the first one, at t = 1012.5015 (χ = 0.581).
4. Confirmation (`crosscheck_vs_checker.py`, `crosscheck_output.txt`): my replay and the
   checker's `replay()` agree exactly, as rationals, on every quantity at all 15 outputs.

The per-output table is in `solve_output.txt`.

## Limits

- **One run at one finite Rm.** This certifies a single archived simulation (Rm ≈ 500, Pm = 100,
  Re ≈ 5) with the paper's quenching convention and sampled outputs. It says nothing directly
  about the Rm → ∞ scaling asked by PC-763, which remains open. The paper itself argues that
  T_R/Ẽ_L should fall at higher Rm.
- **The 2% margin is the checker's convention**, not a derived error bar on the simulation. The
  three budgets are diagnostics of the same run, so they share the run's discretization error.
- **The record 1/2 is a qualitative comparator.** It is the paper's statement T_D < T_R, made from
  bin averages in Fig. 1(b), and not a sharp bound computed from the archive. Any exact replay of
  the archive exceeds it. The improvement is a narrow benchmark result, not new physics.

## Reproduce

    python3 -I solve_pc763.py <pkg>/tasks/PC-000763/tests/verifier submission   # < 10 s, standard library only
    # official check: copy tests/verifier/ of tasks/PC-000763 from the gated HF dataset
    # OpenPhysics-Bench/physics-commons-tasks into a fresh directory, then from there
    python3 -I check.py /absolute/path/to/submission
    # optional exact comparison with the checker's replay:
    python3 -I crosscheck_vs_checker.py <copy of tests/verifier> .

Requirements: Python ≥ 3.10, standard library only.

## Files

- `submission/bounds.json`: the 15 loss lower bounds.
- `check_output.txt`: checker verdict on the submission, plus the package's
  `borderline_at_one_output` red-team file (the record 1/2, L2) for comparison.
- `solve_pc763.py`, `solve_output.txt`: independent replay and bound construction.
- `crosscheck_vs_checker.py`, `crosscheck_output.txt`: exact comparison with the checker.
- `log.md`: work log. `trace/trajectory.md`: redacted agent trajectory.

## Sources

- H. Zhou and E. G. Blackman, "Helical dynamo growth at modest versus extreme magnetic Reynolds
  numbers", arXiv:2302.06042v2 (2023), https://arxiv.org/abs/2302.06042v2. Used: Eqs. (2)–(7),
  the DQ factor χ defined after Eq. (4), the T_D/T_R discussion at χ = 0.6, and Fig. 1(b).
  Simulation data: doi:10.5281/zenodo.7632994, as cited in that paper. The data files used are
  the copies shipped, with SHA-256 pins, in the checker package; the Zenodo record itself was
  not opened.
- Physics Commons PC-763 task package and checker, Hugging Face dataset
  OpenPhysics-Bench/physics-commons-tasks, `tasks/PC-000763`. The reference `solution/` folder
  was excluded from the download and never opened. The reference data files are not
  republished here.
