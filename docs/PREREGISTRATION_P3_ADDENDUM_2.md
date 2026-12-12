# Pre-registration P3, addendum 2: first blinded data screening

**Date:** 2026-12-12. This addendum applies section 2 of the registered
`docs/PREREGISTRATION_P3.md` (registration commit `ca74821`, see addendum 1).
It does not change the hypothesis, the criteria or the falsifiers.

**Tag.** As addendum 1 announced, a move of `p3-registered` is recorded here:
on 2026-12-12 the researcher moved the tag from the draft commit `3c3dd16` to
`bd0b38c` (addendum 1), one commit past the registration commit `ca74821`.
The commit hash `ca74821` remains the authoritative identifier.

## Outcome

**No qualifying dataset was found.** About 35 studies were identified. None
passes every criterion that could be checked. Seven could not be screened
(paywalled or not retrievable); one of them, Comsa et al. (1977) on Pd, is the
most likely free-powder study. P3 cannot be tested on the literature screened so
far.

The main obstacle is the temperature range. The registered window
`[0.8 T*(0.25), 1.1 T*(4)]` runs from about 10 K to 40-150 K for qualifying
sizes. Classic small-particle calorimetry stops near 15-25 K, so it never reaches
`1.1 T*(4)`. Modern 2-300 K studies cover the range but compact their powders
into discs or pellets (criterion 2).

## Procedure

- Screening was done by the assistant at the researcher's request, after the
  registration and addendum 1 were on `main` (`bd0b38c`, 2026-12-12).
- **Discovery and methods-only reading:** two agents (Cu/Ag/Au; Pd/Pt and other
  non-magnetic metals, aluminium excluded) ran 74 neutrally worded web searches
  in English, Russian, German and Japanese, and dozens of page reads. Every page
  read asked for bibliographic and method content only. They answered the
  inclusion checklist and were told to report no values, fits or conclusions.
- **Rule-based triage (no data):** `scripts/p3_screening_triage.py` computes,
  with the frozen `prediction_p3` code and handbook planning values, the window
  and criteria 5, 6 and 10 for each candidate with a stated metal, size and
  range. The stated mean size stands in for `d32`, so a pass there is necessary,
  not sufficient. Output: `docs/p3_screening_triage.json`.
- Paywalls and bot checks were not circumvented; no sign-ins.

## Triage numbers (`scripts/p3_screening_triage.py`)

| Candidate | Metal, stated size | Stated range | Registered window | 5 | 6 | 10 |
|---|---|---|---|---|---|---|
| P1 Chen 1995 | Pd, 8.4 nm | 0.7-20 K | 14.6-67.7 K | yes | yes | **no** |
| P2 Chen 1996 | Pd, 3.2 / 4.8 nm | 0.3-25 K | 22.5-123 / 18.9-93 K | **no** | yes | **no** |
| P10 Rupp 1987 | Pd, 6 nm | 150-300 K | 17.1-81.0 K | **no** | yes | **no** |
| P13 Novotny 1973 | Pb, 6.0 nm | 1.5-15 K | 8.3-37.5 K | **no** | yes | **no** |
| P13 Novotny 1973 | In, 2.2 nm | 1.5-15 K | 12.0-87.6 K | **no** | **no** | **no** |
| C1 Chen 1994 | Cu, about 50 nm (nominal) | 0.3-20 K | 11.4-42.1 K | yes | yes | **no** |
| C2 Chen 1995 | Cu, about 50 nm (nominal) | 1-20 K | 11.4-42.1 K | yes | yes | **no** |

## Candidates

Criteria numbers refer to section 2 of the registration. "Not screened" means
the methods could not be read from here.

| # | Study | Decision | Reason |
|---|---|---|---|
| C1 | Y.Y. Chen, Y.D. Yao, B.T. Lin, S.G. Shyu, H.M. Lin, Chin. J. Phys. 32, 479 (1994) (Cu) | fails | 2: powder pressed into a piece; 4: nominal size, no microscopy count; 10 |
| C2 | Y.Y. Chen et al., Nanostruct. Mater. 6, 597 (1995) (Cu) | fails | 4: nominal size; 7: fitted coefficients only, no point table; 10 |
| C3 | H. Lei, J. Li, J. Luo, Nanoscale 7, 6762 (2015), DOI 10.1039/C5NR00056D (Cu) | fails | 2: compacted into a disc; 4: no count |
| C4 | H.-L. Zhang et al., Acta Phys. Sin. 59, 471 (2010), DOI 10.7498/aps.59.471 (Cu) | **not screened** | open access but not retrievable from here; probably the C3 route |
| C5 | H. Oya, N. Wada, J. Phys. Soc. Jpn. 54, 3228 (1985), DOI 10.1143/JPSJ.54.3228 (Ag) | fails | 10: scanning calorimetry 323-473 K, above every window |
| C6 | G. Goll, H. v. Löhneysen, Nanostruct. Mater. 6, 559 (1995) (Au, Ag) | **not screened** | paywalled; "nanocrystalline and colloidal" samples put 2 at risk |
| C7 | J. Rupp, R. Birringer, Phys. Rev. B 36, 7888 (1987) (Cu, Pd) | fails | 10 (150-300 K); 5 for Pd at 6 nm; 2 probably (consolidated) |
| C8 | X. Wu et al., MRS Proc. 286, 149 (1992), DOI 10.1557/PROC-286-149 (Ag) | fails | 2: in-situ compaction at 0.2-1.5 GPa |
| C9 | G. Goll, U. Kreibig, G. Schmid, H. v. Löhneysen, Z. Phys. D 20, 329 (1991) (Au55 cluster compound) | fails | 1 and 3: ligated compound |
| C10 | R.C. Thiel et al., Z. Phys. D 26, 162 (1993) (Au55 cluster compound) | fails | 1 and 3 |
| C11 | K.L. Viisanen, J.P. Pekola, arXiv:1606.02985 (Cu, Ag) | fails | 2: lithographic wires on a substrate |
| C12 | K. Ohshima, T. Fujita, T. Kuroishi, J. Phys. Soc. Jpn. 41, 1234 (1976) (Ag; also Al) | **not screened** | record not found; its aluminium part is outside P3 in any case |
| C13 | G. Jura, K.S. Pitzer, J. Am. Chem. Soc. 74, 6030 (1952) | **not screened** | metal and type not determined |
| P1 | Y.Y. Chen et al., Phys. Rev. B 52, 9364 (1995), DOI 10.1103/PhysRevB.52.9364 (Pd) | fails | 2: pressed pellets; 10; 1 and 3 not stated |
| P2 | Y.Y. Chen et al., Czech. J. Phys. 46 S4, 2369 (1996) (Pd) | fails | 7: figures only; 5; 10 |
| P3 | Y.Y. Chen et al., Nanostruct. Mater. 6, 605 (1995) (Pd) | **not screened** | paywalled; probably the P1 samples |
| P4 | Y. Volokitin et al., Czech. J. Phys. 46 S4, 2373 (1996) (Pd) | **not screened** | not retrievable |
| P5 | Y. Volokitin et al., Nature 384, 621 (1996) (Pd) | **not screened**, likely fails | paywalled; related records point to ligand-stabilised clusters (3) |
| P6 | Y. Volokitin et al., Z. Phys. D 40, 136 (1997), DOI 10.1007/s004600050177 (Pd) | **not screened**, likely fails | paywalled; chemical synthesis (3 at risk) |
| P7 | J. Baak et al., NATO ASI Ser. 374 (1992) (Pd561 cluster compound) | fails | 3: phenanthroline and oxygen shell |
| P8 | G.H. Comsa, D. Heitkamp, H.S. Räde, Solid State Commun. 24, 547 (1977), DOI 10.1016/0038-1098(77)90160-0 (Pd) | **not screened** | paywalled; highest priority |
| P9 | A. Tschöpe, R. Birringer, Phil. Mag. B 68, 223 and Acta Metall. Mater. 41, 2791 (1993) (Pt) | **not screened**, likely fails | 2: nanocrystalline, usually compacted |
| P10 | (as C7) | | |
| P11 | G.R. Stewart, Phys. Rev. B 15, 1143 (1977) (Pt) | fails | 2: embedded in silica |
| P12 | V. Novotny, P.P.M. Meincke, J.H.P. Watson, Phys. Rev. Lett. 28, 901 (1972) (Pb) | **not screened** | paywalled; sizes as P13 likely |
| P13 | V. Novotny, P.M. Meincke, Phys. Rev. B 8, 4186 (1973) (Pb, In) | fails | 5, 10 (both metals); 6 (In) |
| P14 | T. Tsuboi, T. Suzuki, J. Phys. Soc. Jpn. 42, 437 (1977) (Sn) | fails | 1: measured below 1.5 Tc |
| P15 | A.A. Shikov et al., Phys. Solid State 53, 2515 (2011) (Sn) | fails | 2: in porous glass |
| P16 | G.Kh. Panova et al., Phys. Solid State 50, 1370 (2008) (Pb) | fails | 2: in porous glass |
| P17 | Tech. Phys. Lett. 38, 509 (2012), DOI 10.1134/S1063785012060107 (W) | fails, probably | 2: ball-milled powder; 4 |

Not candidates: molecular-dynamics and theory papers; gas-phase cluster
calorimetry (no microscopy size distribution, no bulk reference by design);
studies without calorimetry; thin films; alloys; magnetic metals (Ni, Fe, Ni-Fe);
Ag2O (UCRL-9723, an oxide).

## Exposure log

**Assistant (analysis side):** saw bibliographic identity, materials, stated
sizes, stated temperature ranges, sample descriptions and access status. It also
saw titles that state a qualitative direction for P5 (that a size effect exists),
C11 (an anomaly at sub-kelvin temperatures, outside every P3 window), a
nanocrystalline-Pt record (that the heat capacity is enhanced; compacted sample,
probably P9), C3 (that a surface contribution is discussed) and C1 (an interpretive claim about dimensionality). No number from
any candidate reached the assistant.

**Agents (screening side):** recorded by kind only.

1. P1: the qualitative outcome of a run after deliberate hydrogen exposure; that a
   Curie-tail impurity analysis was done.
2. P2: that a phonon term was fitted and a spherical-particle model used.
3. C1: one interpretive remark about an impurity contribution.
4. C2, C3: that a fitted-parameter table or model fit exists.
5. C3, C5, C8: abstracts processed by the reading tool; method fields only passed on.
6. Titles stating a qualitative result: P5, P9, C7, C11, the Pt record above, a
   Ni nanolattice record (out of scope).

Every exposed candidate fails or is a likely fail on a methods criterion, except
P5, which is not screened. If P5 is ever screened and qualifies, its exposure is
noted here.

## Coverage limits

Seventy-four web searches; no library access. The 1970s-1990s small-particle
literature (Solid State Commun., J. Phys. Soc. Jpn., Z. Phys. B and D, Phys. Rev.
B) is mostly paywalled. Theses from the groups of Comsa, v. Löhneysen and de
Jongh were not reached. Modern PPMS studies on loose, ligand-free noble-metal
powders were not found.

## Still required

1. **Full texts of P8 (Comsa 1977) and C6 (Goll and v. Löhneysen 1995)**, through
   library access. A methods-only reader answers criteria 1-10. If one
   qualifies, the researcher is shown its reference only and declares whether it
   is recognised (addendum 1, rule E-a) before any data are opened.
2. C4, P3, P4, P12 to close them formally.
3. If no published dataset qualifies, P3 needs a new measurement: loose,
   ligand-free particles of about 10-50 nm, degassed, with a microscopy size
   distribution and a bulk reference, from about 5 K to 150 K. That is a standard
   2-300 K relaxation-calorimetry run, not a sub-kelvin one.
