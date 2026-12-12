# Area-law derivation: can the surface rule come from the crystal itself?

Status: exploratory analysis (no-lab step 2). Not part of P1 or P2; no frozen
file changed, and no measured heat-capacity data were opened.

## 1. Question

The E3 lab prediction rests on one rule: at the crossing, the active entropy
equals f * k_B per surface atom (S_act = f k_B N a (A/V) = f k_B N_s, with
a = n^(-1/3) and f in 0.25-4). TASK7 option (iii) adopted it because it was the
only option that gave a lab crossing, not because it was derived. This step
asks whether ordinary area-law physics of the sample can produce it, and with
which sign.

## 2. Which area law can reach a heat capacity

A calorimeter measures C = T dS/dT of the sample's Gibbs state, with the sample
weakly coupled to its holder. Two area laws are candidates.

1. **Mutual information across a cut.** For any split of the sample into A and
   B, S_A + S_B = S_AB + I(A:B). Here S_AB is the Gibbs entropy that the
   calorimeter sees, and I(A:B) is the part counted twice when the pieces are
   added up. At temperature T, I(A:B) <= 2 beta ||h|| |dA| for bounded local
   terms (Wolf, Verstraete, Hastings, Cirac, arXiv:0704.3906), so it obeys an
   area law. But it is not extra entropy of the sample. It enters only the sum
   of the parts, and with a minus sign. Between sample and holder the same
   bound involves only the contact interaction, which calorimetry already
   assumes is weak. **So mutual information cannot appear in a measured heat
   capacity.**
2. **The surface term of the Gibbs entropy itself.** A finite crystal has
   S = s_bulk N + s_surf N_s + (edge and corner terms). This is the only area
   law that a calorimeter can see, so it is the one to compute.

## 3. The exact surface term

Model (e3_core/area_law.py, standard library only): simple-cubic lattice,
nearest-neighbour springs, each Cartesian component an independent scalar
field with omega^2 = omega_0^2 (lambda_x + lambda_y + lambda_z),
lambda = 2 - 2 cos(theta). A slab with (001) faces is solved exactly.

- **Free face.** A free chain of L layers has theta_k = pi k / L, k = 0..L-1.
  The trapezoid rule gives sum_k F = (L/pi) integral F + (F(0) - F(pi))/2, so
  each free face carries (F(0) - F(pi))/4 per component.
- **Clamped face** (bonded to an immovable wall): theta_k = pi k/(L+1),
  k = 1..L, so each face carries mean(F)/2 - (F(0) + F(pi))/4.
- F(theta_z) is the in-plane average of the single-oscillator entropy or heat
  capacity at omega^2 = omega_0^2 (Lambda + lambda(theta_z)).
- Temperatures map through the low-T sound speed: t = k_B T/(hbar omega_0) =
  (6 pi^2)^(1/3) T/Theta_D.

Checks (e3_core/tests/test_area_law.py, 15 tests):

- The surface heat capacity equals a direct sum over finite slabs to 1e-9,
  for both faces. The surface entropy converges to it as 1/L^2.
- At low T the free face gives +(9 zeta(3)/(8 pi)) t^2 and the clamped face
  the same with a minus sign. This is the two-term Weyl law for a scalar
  field with Neumann or Dirichlet faces, b = +/- 1/(16 pi c^2) per component.
- The heat capacity equals t dS/dt, and the high-T limit equals the closed
  classical formula.
- Six deliberately introduced errors (wrong face weight, wrong clamped weight,
  shifted eigen-angles, wrong Weyl coefficient, a 1% stiffness change, wrong
  electron sign) were each caught.

## 4. Results

From scripts/area_law_table.py (docs/area_law_table.json):

| Quantity | Value |
| --- | --- |
| Largest surface entropy, free faces (T much larger than Theta_D) | +0.330 k_B per surface atom |
| Largest surface entropy, clamped faces | -0.051 k_B per surface atom |
| Largest surface heat capacity, free faces | 0.188 k_B per surface atom, at 0.16 Theta_D (69 K for Al) |
| Temperature where free-face entropy reaches 0.25 k_B | 0.29 Theta_D (123 K for Al) |
| Lattice surface entropy / E3 requirement at P1 T* | 9e-7 to 2.3e-5 |
| Same at P2 T* (Si, Ge, diamond, TeO2; 1-50 mm cubes) | 2e-6 to 8e-5 |
| Electron surface (Weyl) change of the Al density of states | -7e-8 (S1) to -4e-6 (S3) |

## 5. What this shows

1. **The size is right, the place is wrong.** A free crystal surface carries
   about one third of k_B per surface atom of extra entropy. That is the low
   end of E3's band, and it may be why "one k_B per surface site" feels
   natural. But this entropy is built up between about 0.05 Theta_D and
   Theta_D, and is constant above that. At E3's sub-kelvin crossings the
   lattice supplies a millionth of what E3 needs.
2. **The sign is not universal.** It follows the boundary condition: free
   faces give an excess, a face bonded to a stiffer body gives a deficit. E3's
   chosen sign (excess, P1 R1) matches free faces but is not forced.
3. **Electrons do not help.** Their surface term is a few parts per million
   at most, and negative for a hard wall.
4. **So the rule cannot be derived from the crystal's own area law.** For P1
   or P2 to see E3, each surface atom would need a further degree of freedom
   carrying about f k_B of entropy that is released near T*, an energy scale
   of tens of micro-electronvolts. Phonons and conduction electrons are ruled
   out above. Of the known candidates, surface spins on aluminium are measured
   at about 3% of sites (docs/SURFACE_BASELINE.md).

This does not weaken P1 or P2 as tests. It sharpens them: a shape-dependent
excess of the registered size could not be area-law physics of the crystal,
and would point to that new surface degree of freedom.

## 6. Limits

- Scalar separable model, not full elasticity. Real free surfaces also carry
  Rayleigh waves. The low-T coefficient then changes by a factor of order one
  (docs/SURFACE_BASELINE.md has the elastic value). The gap to E3 is five to
  six orders of magnitude.
- Monatomic simple-cubic lattice, one (001) face; no surface relaxation or
  reconstruction; edges and corners left out (they scale with length and
  count, so they are smaller still).
- TeO2 has three atoms per formula unit. Here it is treated as monatomic with
  the same Debye temperature.
- The Wolf et al. bound needs bounded local terms. For phonons the argument
  in section 2 rests on the identity S_A + S_B = S_AB + I, which holds for
  any state.
