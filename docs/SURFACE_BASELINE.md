# Surface baseline: what known physics adds at E3's predicted temperatures

**Status:** exploratory, 2026-12-12. Not part of P1 or P2; changes no frozen file
(the SHA-256 values in both registrations still match). Opens no measured
heat-capacity data, so P1 and P2 stay blind.

Code: `e3_core/surface_baseline.py` (tested in `e3_core/tests/test_surface_baseline.py`).
Numbers: `scripts/surface_baseline_table.py` writes `docs/surface_baseline_table.json`.

## Question

E3 predicts that a sample's heat capacity departs from the textbook value below
`T*`, and that `T*` moves with the sample's shape (A/V). Every real surface also
adds heat capacity under established physics. How large is that known surface
term at `T*`? If it is comparable to what a calorimeter resolves, P1 and P2
cannot separate E3 from ordinary surface physics.

## Terms included (all proportional to area A)

| Term | Formula | Source or assumption |
|---|---|---|
| Surface vibrations of a free elastic surface | `C_s = 12 zeta(3) b A k_B (k_B T/hbar)^2`, `b = (2 alpha^2 - 3 alpha + 3)/(16 pi (1 - alpha) c_t^2)` | Two-term Weyl law for linear elasticity, Capoferri, Friedlander, Levitin, Vassiliev, arXiv:2207.13636, Table 2 (d = 3, free). The table's `mu^1` is read as `1/mu`, as dimensional analysis requires (tested). `c_t` from each material's planning Theta_D; `alpha = (c_t/c_l)^2` scanned 0.15-0.5 and the largest value kept. |
| Two-level systems in a surface oxide | `(pi^2/6) P k_B^2 T A d` | Assumed `d = 5 nm`, `P` up to `1e47 J^-1 m^-3` (generous). |
| Unpaired surface spins | Schottky in 1 mT, plus a bound `min(k_B (T_f/2T)^2, 0.439 k_B)` per spin, `T_f = 0.1 K` | Spin density `5e17 m^-2` measured on Al and Nb SQUID surfaces, Sendelbach et al., arXiv:0802.1518. |

Checks in the tests: the bulk term of the same elastic count reproduces the
Debye `T^3` law exactly; the Rayleigh root reproduces `c_R/c_t = 0.9194` at
Poisson ratio 1/4, fixing the `alpha` convention; the paper's two forms of `b`
agree; the Bose integral equals `6 zeta(3)`.

## Result

Known surface physics at E3's predicted temperatures, as a fraction of the
no-E3 baseline (prefactor 0.25 / 1 / 4):

| Case | Largest fraction | At prefactor 1 |
|---|---|---|
| P1 aluminium, S1-S3 | 8.9e-4 | 1.7e-4 to 1.9e-4 |
| P2 Si, Ge, diamond (1-50 mm cubes) | 4.4e-3 | 1.8e-4 to 6.8e-4 |
| P2 TeO2 50 mm cube | 9.2e-3 | 9.5e-4 |

The largest values come from the generous surface-spin bound, not from surface
vibrations, which stay below 1e-5 of the P1 baseline.

**Reading.** Established surface physics adds at most about 0.1% at E3's
predicted temperatures in P1, and at most about 1% in P2. The P1 design targets
5% per point. So:

1. An excess of several percent that appears below `T*` cannot be explained by
   the known surface terms above.
2. The test therefore separates E3 from known surface physics. What remains is
   unknown surface artefacts, which falsifier F4 (excess per unit area equal
   across samples) is designed to catch.
3. E3 still does not say how large its excess is. This baseline says only what
   "beyond known physics" means numerically.

## Not included

Edge and corner terms of the Weyl law (smaller by about thermal wavelength over
sample size), nuclear terms (bounded in P1 section 5), impurity Schottky terms
(bulk, per mole, not per area), and trapped flux.
