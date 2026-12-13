# Locality proof: what any local surface mechanism can and cannot do

Status: exploratory analysis (no-lab check, follows docs/AREA_LAW_DERIVATION.md).
Not part of P1, P2 or P3. No frozen file changed, and no measured heat-capacity
data were opened (P1, P2 and P3 stay blind).

## 1. Question and result

The area-law step showed that E3's rule cannot come from the crystal's own
phonons or electrons, and left one way open: an unknown degree of freedom on
each surface atom, carrying about f k_B of entropy, released near T*.

This step asks a sharper question that does not depend on what that degree of
freedom is: **can any local physics produce E3's size scaling?**

**Result: no.** For any local mechanism, the excess per surface atom is the
same function of temperature in every sample, so its onset temperature does
not move with size (scaling exponent 0). E3's crossing moves with size, with
exponent -1/3 for P2, -0.14 to -0.26 for P1 and -0.34 to -0.54 for P3. The
known finite-size effects of ordinary physics move with exponent -1 or -3, and
a size-limited phase transition with about -1.5. None of them is near E3.

So the whole E3-versus-known-physics question reduces to one number that has
no free parameter: `d ln T_onset / d ln L`, measured on a size series of the
same material made the same way.

## 2. The additivity statement

**Conditions.** A sample described by a Hamiltonian with short-range
interactions (bounded terms, range of a few atoms), in thermal equilibrium, at
a temperature away from any phase transition, so that every correlation length
xi of the system is much shorter than the smallest sample dimension L.

**Statement.** The heat capacity splits into extensive pieces:

`C(T) = N c_bulk(T) + N_s c_surf(T) + (edge length) c_edge(T) + (corner count) c_corner(T) + O(exp(-L/xi))`

Here `c_bulk`, `c_surf`, `c_edge` and `c_corner` depend on the material, the
surface condition and T, and **not** on the sample size or shape.

**Sketch.** The free energy is a sum over local contributions. With
correlations decaying on the scale xi, an atom more than a few xi from every
boundary cannot tell it is in a finite sample, so it contributes the bulk value.
Atoms within a few xi of one face contribute the bulk value plus a correction
fixed by that face alone, and so on for edges and corners. Contributions that
feel two faces at once are suppressed by `exp(-L/xi)`. C = -T d2F/dT2 inherits
the same split. This is the standard result on the thermodynamic limit and its
surface terms (Fisher 1964, Arch. Ration. Mech. Anal. 17, 377; Fisher and
Caginalp 1977, Commun. Math. Phys. 56, 11; for the free-wave version, Balian
and Bloch 1970, Ann. Phys. 60, 401). These three references are cited from
memory and were not re-read for this note.

**Demonstration in this repository.** `e3_core/tests/test_locality.py` takes
the exact harmonic slab of `e3_core/area_law.py`, removes `layers x bulk`, and
halves the rest to get the excess per surface site. At reduced temperatures
0.1, 0.2, 0.4 and 0.8 it is the same for 12, 24 and 48 layers (to 1e-6) and
equals the area-law module's own surface term. That is the statement holding
exactly in the one model where everything can be solved.

## 3. Corollary 1: a local mechanism has size exponent 0

Take any local surface degree of freedom, known or unknown: spins, two-level
systems, adsorbates, oxide, a surface phonon branch, or E3's hypothetical
surface entropy. Its contribution is `N_s c_surf(T)`. Per surface atom it is
`c_surf(T)`, the same curve for every sample with the same surface. So:

- its onset, peak or any other feature sits at the same temperature in every
  sample (exponent 0);
- the excess per surface atom collapses onto one curve across sizes.

That collapse is exactly falsifier F4 in P1 and P3 (and the surface confound
in P2). This proof shows F4 is not only "oxide or adsorbed films": **F4
captures every local mechanism at once.** A result that passes F3 (shift with
size) and fails F4 (no collapse) cannot be explained by any local surface
physics with the same surface in each sample.

## 4. Corollary 2: the exponent table

From `scripts/locality_table.py` (`docs/locality_table.json`), with the
planning values of the registered tables:

| Mechanism | `d ln T / d ln L` |
| --- | --- |
| Any local surface or bulk mechanism | 0 |
| Lowest sound mode, electron shell and orbit effects | -1 |
| Kubo level spacing | -3 |
| Phase transition shifted by size | -1/nu, about -1.4 to -1.6 |
| **E3, P2 (Debye insulators, all cubes)** | **-1/3 exactly** |
| **E3, P1 (Al: block, plate, foil)** | **-0.137, -0.174, -0.262** |
| **E3, P3 (Cu, Ag, Au at 10-50 nm)** | **-0.34 to -0.36** |
| **E3, P3 (Pd, Pt at 10-50 nm)** | **-0.39 to -0.54** |

Why E3 is different in kind: its rule sets the **whole sample's** active
entropy equal to f k_B times the **surface** atom count. The bulk entropy grows
with N, the surface count with N_s, so the crossing moves as N_s/N changes. A
local surface degree of freedom only knows its own entropy per surface atom; it
cannot know N.

What this means for each test, in sizes:

- **P1:** across the registered block, plate and foil, E3's T*(1) goes from
  0.263 K to 0.555 K, a factor 2.1, while the smallest dimension changes 160
  times. A local effect would give a factor 1; a 1/L effect a factor 160.
- **P2:** T* follows `L^(-1/3)` exactly (1 mm to 50 mm cube: factor 3.7).
- **P3:** from 10 nm to 50 nm, T*(1) falls by a factor of about 1.75 (Cu
  41.4 K to 23.6 K; Au 20.9 K to 12.0 K).

## 5. Corollary 3: what E3 would have to be

If a size series ever showed E3's exponent with no F4 collapse, one of the
conditions of section 2 must fail. Three ways:

1. **A long correlation length.** Ruled out in P1 and P2 by the table: the
   dominant phonon wavelength at T* is at most 0.45% of the smallest dimension
   (P1 foil) and at most 0.006% (P2). The BCS coherence length of Al is at
   most 9.6% of the foil thickness; the finite-size factor `exp(-L/xi0)` is
   3e-5 for the foil and smaller for the others.
2. **A transition set by size.** Wrong exponent (about -1.5, not -0.14 to
   -0.54), and it would show as a sharp feature, not a smooth crossing.
3. **Non-local, entropy-counting physics.** Entropy is not an operator in the
   Hamiltonian, so no local term can react to "total entropy equals f k_B per
   surface atom". E3 would need a global constraint or effectively infinite-
   range coupling, the same kind of claim as a holographic entropy bound. That
   is new physics in the strict sense, and it is the honest one-line
   description of what E3 asserts.

## 6. Limits

- **P3 electrons.** At P3's crossing temperatures the electron thermal length
  `hbar v_F / (2 pi k_B T)` is 1.6 to 8 times the particle diameter for Cu, Ag
  and Au, and the orbit temperature (where that length equals d) is 34 K to
  191 K, at or above T*. So known mesoscopic electronic effects are active in
  P3's window and are not in the registered baseline. They scale as 1/d
  (exponent -1), so they are separable from E3 by exponent, and their size is
  bounded by the electronic part of C, a few percent for Cu, Ag and Au at
  these temperatures, larger for Pd and Pt (not tabulated: no free-electron
  v_F for d-band metals). This is recorded here as a limitation; P3 stays as
  registered, and any change belongs in a dated addendum.
- **Same surface in each sample.** Corollary 1 assumes the surfaces are
  alike. Different preparation (oxide thickness, roughness, defect density)
  can make a local term differ between samples. The registered pairs already
  require the same metal made the same way; that requirement is what makes F4
  decisive.
- **Equilibrium only.** Slow relaxation (glassy two-level systems, nuclear
  spins) can make a measured C depend on measuring time. That is a protocol
  question for the measurement design, not a breach of locality.
- **Scalar slab model** for the numerical demonstration, as in the area-law
  step. The statement in section 2 does not depend on it.
- The scaling exponents for P1 and P3 come from the registered prediction
  code with planning values; a different material table moves them by a few
  hundredths, not to 0 or -1.

## 7. What it means for the project

This gives one parameter-free, falsifiable number that separates E3 from all
local physics, known or unknown: the size exponent of the onset temperature.
Any size series of one material, made one way, with the excess per surface
atom compared across sizes, decides between three cases:

- collapse (exponent 0): local surface physics, E3 falsified for that system;
- exponent -1 or steeper: known mesoscopic or transition physics;
- exponent -1/3 for an insulator (or the registered P1/P3 values): something
  no local Hamiltonian can do.

## 8. Files

| File | Role |
| --- | --- |
| `e3_core/locality.py` | Length and temperature scales, numerical scaling exponent |
| `scripts/locality_table.py` | Builds `docs/locality_table.json` from the registered planning values |
| `e3_core/tests/test_locality.py` | 13 tests, including the exact slab check |

Checks: power-law exponent recovery, P2 exponent -1/3, Debye sound speed round
trip through `p2.debye_temperature_from_sound_velocities`, Wien peak, 1/T
scaling of both thermal lengths, Al coherence length between 1 and 3 um,
lowest-mode exponent -1, gapped factor, slab excess independent of thickness,
table reproduces byte for byte. Seven deliberately introduced errors (Wien
constant, BCS prefactor, finite-difference step, Debye wavevector, lowest-mode
power, gapped-factor inversion, thermal-length factor) were each caught.
