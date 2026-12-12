# Pre-registration P3: lattice-capacity crossing in free metal nanoparticles

**Status: REGISTERED, 2026-12-12.** The researcher confirmed R1-P3 to R5-P3 on
2026-12-12 ("Register as written"). The registration time is the timestamp of
the commit that set this status line (find it with
`git log -S "REGISTERED, 2026-12-12" -- docs/PREREGISTRATION_P3.md`). **This file
is not edited after registration.** Corrections go in dated addenda
(`docs/PREREGISTRATION_P3_ADDENDUM_<n>.md`), which may not change the
hypothesis, the criteria or the falsifiers.

**Why P3.** P1 and P2 need a new sub-kelvin measurement. In nanoparticles,
A/V = 6/d is about a million times larger, so the same framework puts the
crossing at tens of kelvin, where heat capacity is routine to measure and
published data may already exist. P3 can therefore be decided from the
literature without a new experiment. docs/AREA_LAW_DERIVATION.md showed that
the crystal's own surface entropy cannot supply E3's f k_B per surface atom; P3
is built so that this known surface term cannot pass for E3 either.

**Blindness statement.**

- No nanoparticle or nanocrystalline heat-capacity dataset has been searched
  for, opened or analysed for P3. Aluminium is excluded from P3 so that P1
  stays blind; P2 materials are not involved.
- The assistant that drafted P3 holds a general prior from its training:
  published work reports that metal nanoparticles and nanocrystalline metals
  often show more low-temperature heat capacity than the bulk, usually
  attributed to softer surface and grain-boundary vibrations. It recalls no
  specific values that would place where such an excess sets in. This prior is
  stated so that it cannot be mistaken for a test. It is the reason for the
  known-surface allowance (criterion 5) and falsifier F4.
- The researcher declares previously seen nanoparticle heat-capacity data in
  addendum 1, before any screening.
- The planning values in `scripts/p3_prediction_table.py` (bulk gamma,
  Theta_D, density) are approximate bulk handbook values, not nanoparticle data.

Code: `e3_core/prediction_p3.py` (tested in `e3_core/tests/test_prediction_p3.py`),
using `e3_core/area_law.py` for the known surface term. Numbers:
`scripts/p3_prediction_table.py` writes `docs/p3_prediction_table.json`
(illustrative inputs only).

---

## 1. Hypothesis

P3 applies the P1 framework unchanged: `sigma_crit = k_B/a^2`, `a = n^(-1/3)`,
threshold `s_th = a (A/V)`, and `eta_S = 1` where the active entropy per atom
equals `f s_th`. For a free nanoparticle ensemble `A/V = 6/d32`, with
`d32 = sum(n d^3)/sum(n d^2)` (`sauter_diameter`). So `s_th` is also the
fraction of atoms on the surface.

In a normal, non-magnetic metal the active entropy is the bulk electronic plus
phonon entropy, `S_act/(N k_B) = gamma T/R + S_Debye(T/Theta_D)`. At these
temperatures the full Debye function is used, not the `T^3` law of P2
(`debye_entropy_per_atom`); with a bulk reference table, `S_act` is the
integral of `C/T` (`active_entropy_from_table`).

**Claim P3.** Below the crossing `T*`, the nanoparticles' heat capacity exceeds
the registered baseline of section 3, which already contains the known surface
term.

- **[confirmed R1-P3, 2026-12-12]** The sign is an **excess** below `T*`, the same as P1 and P2.
- **[confirmed R4-P3, 2026-12-12] Scope commitment.** P3 uses the same threshold rule and
  the same active entropy as P1 (bulk electrons plus phonons). **A
  falsification of P3 counts against the lattice-capacity framework as
  registered,** as for P2.

## 2. Data selection

**Inclusion (all required):**

1. **Metal.** One elemental metal other than aluminium, purity at least 99.9%
   (metal basis), magnetic impurities at most 10 ppm stated. Non-magnetic (no
   Fe, Co, Ni, Cr, Mn, or rare earths with 4f moments). Normal state over the
   whole window (window start at least 1.5 times the bulk Tc).
2. **Free particles.** Loose powder, or particles on a support whose heat
   capacity was measured separately and subtracted. Not allowed: pressed or
   sintered compacts, nanocrystalline bulk, particles embedded in a solid
   matrix. (Grain boundaries and embedded interfaces are internal surfaces
   whose role in `A` is undecided, as in P2.)
3. **Clean surfaces.** Organic ligands or capping agents at most 1% of sample
   mass, stated. Oxide shell at most 1 nm, stated, or a noble metal. Degassed
   under vacuum, with no exchange gas at the measured temperatures.
   Hydrogen-absorbing metals (such as Pd) with hydrogen content at most
   0.1 at.%, stated.
4. **Size.** A size distribution from electron microscopy of at least 100
   particles, or an equivalent method, giving `d32` within 20% (so `A/V`
   within 20%). Near-spherical particles (aspect ratio at most 1.5), or `A/V`
   computed from a reported shape.
5. **Discrimination rule.** At `T*(0.25)`, the known-surface allowance
   (`KNOWN_SURFACE_FACTOR` times the lattice surface heat capacity) is at most
   30% of the bulk heat capacity (`discriminates`). With the planning values
   this keeps `d32` of about 8-10 nm and above.
6. **Kubo rule.** The window starts at least 3 mean electronic level spacings
   above zero, `0.8 T*(0.25) >= 3 delta/k_B` with
   `delta/k_B = pi^2 R/(3 gamma N)` (`window_starts_above_kubo`). Below a few
   `delta` the `gamma T` law fails.
7. Numerical point values (a table or a data file), with stated relative
   uncertainty per point or per range.
8. Addenda and container subtracted, and the correction stated.
9. **Bulk reference, independent of the nanoparticle data.** The bulk heat
   capacity of the same metal over the whole window: measured in the same study
   or apparatus (preferred), or a published bulk dataset with stated
   uncertainty of at most 2%. `T*` is computed from this table
   (`predicted_crossing_from_table`). `Theta_D` for the surface term comes
   from elastic constants or the bulk table's low-temperature limit.
10. Temperature window covering `[0.8 T*(0.25), 1.1 T*(4)]`.

**Exclusion:** any dataset the researcher has already seen (declared in
addendum 1); any aluminium dataset.

**Procedure:** as in P1 and P2. Studies are screened on their methods only
(`docs/P1_SEARCH_BRIEF.md`, extended to nanoparticle calorimetry). The
qualifying list is committed as an addendum before analysis, and every
qualifying dataset is analysed.

## 3. Prediction and observable

**Baseline (no E3):**

```text
C_base(T) = C_bulk(T) + K * C_surf(T)
```

`C_bulk` is the bulk reference (criterion 9). `C_surf` is the exact lattice
surface heat capacity per surface atom, free faces (`e3_core/area_law.py`),
times the surface fraction `a (A/V)`. `K` is the known-surface allowance.

- **[confirmed R5-P3, 2026-12-12]** `K = 2`. At low T the full elastic surface term
  (`docs/SURFACE_BASELINE.md`, with Rayleigh waves) is 1.3 to 1.6 times this
  lattice term over the scanned Poisson ratios. `K = 2` covers that, with room
  for the difference between the simple-cubic model and real lattices.

**Observable:** the departure temperature `T_dep`, using the P1 rule and code
unchanged (`prediction_p1.departure_temperature`) against `C_base`.

**Single-sample prediction:** the `T_dep` bracket overlaps
`[T*(0.25), T*(4)]` for that sample's own `a`, `A/V` and bulk reference.

Illustrative scale (`docs/p3_prediction_table.json`, approximate bulk inputs;
rows that pass criteria 5 and 6):

| Metal | d32 = 10 nm | 20 nm | 50 nm |
|---|---|---|---|
| Cu | 25.5-71.7 K | 20.0-53.6 K | 14.3-38.3 K |
| Ag | 17.6-49.9 K | 13.9-36.9 K | 10.0-26.3 K |
| Au | 12.9-36.6 K | 10.2-27.1 K | 7.4-19.3 K |
| Pd | 16.7-56.4 K | 11.3-41.4 K | 5.8-28.4 K |
| Pt | 16.2-50.6 K | 11.7-37.3 K | 6.9-26.0 K |

At `T*(0.25)` the known lattice surface entropy is 1% to 18% of the entropy
E3 needs (f k_B per surface atom). Particles of 5 nm and below fail criterion 5.

**Two-sample prediction (prefactor-free):** for two qualifying ensembles of
the same metal, made by the same method, whose `A/V` differ by a factor of at
least 4, `T2` follows from `T1` with no `f` (`partner_crossing_temperature`;
with tables, the same relation through `active_entropy_from_table`).

- **[confirmed R3-P3, 2026-12-12]** Significance threshold `3u`, prefactor band 0.25-4,
  allowance limit 30% (criterion 5), pair ratio at least 4.

## 4. Falsification and support

P3 is **falsified** by any of:

- **F1 (absent).** A qualifying dataset with `u <= 0.2` at every point below
  `T*(0.25)` shows no departure from `C_base` down to `0.8 T*(0.25)`.
- **F2 (misplaced).** A `T_dep` bracket lies entirely outside `[T*(0.25), T*(4)]`.
- **F3 (no size scaling).** For a qualifying pair, sample 2's bracket does not
  overlap the bracket predicted from sample 1.
- **F4 (surface explanation).** The excess per surface atom,
  `(C - C_bulk)/(a A/V)` (`excess_per_surface_atom`), coincides as a function
  of temperature, within uncertainties, across ensembles of different `A/V`.
  A plain surface term does this; E3 predicts the excess shifts with size
  through `T*`.

- **[confirmed R2-P3, 2026-12-12]** F1 assumes the E3 excess, if real, is at least about
  60% of the baseline (seen at `3u <= 0.6`), the same assumption as P1 and P2.

**Supported, not proven,** if every qualifying dataset meets the single-sample
prediction, at least one pair meets the two-sample prediction, and F4 does not
hold. Adsorbates, residual ligands, oxide, interparticle contacts and
quantum-size effects must then still be examined.

## 5. Caveats

| Caveat | Treatment |
|---|---|
| Known surface softening | In the baseline, with allowance `K` (R5-P3); criterion 5; F4 |
| Debye model at tens of kelvin | `T*` and `C_bulk` from the bulk reference table (criterion 9); the Debye model only for illustration |
| Adsorbed gas, hydrogen, ligands, oxide | Criterion 3; examined before any support claim |
| Grain boundaries and embedded interfaces | Excluded (criterion 2) |
| Quantum size effects | Kubo rule (criterion 6) |
| Size distribution | `A/V` from `d32` (criterion 4) |
| Simple-cubic lattice model for fcc metals | Allowance `K = 2` (R5-P3) |
| Assistant's prior | Declared in the blindness statement |

## 6. Frozen inputs (SHA-256 at registration)

| File | SHA-256 |
|---|---|
| `e3_core/prediction_p3.py` | `23cdec0759dc5194d2644a1ff606d6d226e66086e0888f073208d3f56357ea1a` |
| `e3_core/area_law.py` | `2bc11fa21056156e3793b976b3f5e6109f38a0611962abf97ceecebad06019b4` |
| `e3_core/prediction_p1.py` (departure rule, threshold) | `5d1d68fa152471f7eb1ed2bb9a3724ad461f5d5ef4c26b7534b723feba9651d5` |
| `e3_core/constants.py` | `be9de8f89b9c6b0d2c377c20b959826aee45fad2c3f8807c8dba1a3019659798` |
| `e3_core/scales.py` | `e25a96c8bfb8ae16359ab0dd97b935b5db9590b180c4aa97d029bbfcd852fc1f` |
| `e3_core/geometry.py` | `4683d9962bcd41218c45f17a4383b3d534f532b810738738d8770643f836d235` |
| `e3_core/bcs.py` (imported via prediction_p1) | `fb3778260c9b61212f2a6f905e5c142378b5b69a4795c981b1010e584f92ec93` |
| `e3_core/tests/test_prediction_p3.py` | `cc9fe65a02277ea058148565de4da7d2dc1cd4a8a32abb7bc79777ef043caaae` |
| `scripts/p3_prediction_table.py` | `6fc2a58e3f9bf34b75ad35b0973121144f5058bf1a8adb72a40676f89b8f1c5b` |
| `docs/p3_prediction_table.json` | `cfca5e4b3b070d5a7fd34746eab6fc062c5733f45497d390a728ef75c69e66ea` |

At registration all 137 tests in `e3_core/tests` passed and the prediction
table reproduced byte for byte. Each of nine deliberately introduced errors in
`prediction_p3.py` was caught by the tests while drafting. The P1 and P2 files
listed carry their registration hashes.

## 7. Next steps

1. The researcher declares previously seen nanoparticle heat-capacity data in
   `docs/PREREGISTRATION_P3_ADDENDUM_1.md`.
2. Blind, methods-only screening, with the qualifying list committed in an
   addendum before analysis.
