#!/usr/bin/env python3
"""Known-physics surface excess at the P1 and P2 predicted temperatures.

For each registered sample geometry, computes what established surface physics
adds to the heat capacity at E3's predicted crossing temperatures, as a fraction
of the no-E3 baseline. Uses e3_core.surface_baseline; P1/P2 code is read, never
changed. Opens no measured heat-capacity data (P1 and P2 stay blind).

Assumptions (stated, scanned where uncertain):
- alpha = (c_t/c_l)^2 scanned over ALPHA_BAND (Poisson ratio about 0.14 to 0.41);
  the largest surface term in the band is reported.
- c_t derived from each material's planning Theta_D, not looked up.
- Oxide: thickness 5 nm, TLS density up to 1e47 J^-1 m^-3 (generous upper end).
- Surface spins: 5e17 m^-2 (Sendelbach et al., arXiv:0802.1518), field 1 mT
  (P1 criterion 3), and an interaction bound with splittings up to k_B x 0.1 K.
Writes docs/surface_baseline_table.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from e3_core import constants as k  # noqa: E402
from e3_core import prediction_p1 as p1  # noqa: E402
from e3_core import prediction_p2 as p2  # noqa: E402
from e3_core import scales  # noqa: E402
from e3_core import surface_baseline as sb  # noqa: E402

ALPHA_BAND = (0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5)
OXIDE_THICKNESS_M = 5.0e-9
TLS_DENSITY_MAX = 1.0e47
SPIN_DENSITY_PER_M2 = 5.0e17
FIELD_T = 1.0e-3
FREEZING_K = 0.1

# P1: same planning values and samples as scripts/p1_measurement_design.py
P1_PLANNING = {"gamma": 1.350e-3, "tc_k": 1.163, "debye_k": 427.7}   # Phillips (1959)
AL_DENSITY, AL_MOLAR = 2700.0, 26.9815e-3
P1_SAMPLES = {
    "S1_block": (4.0e-3, 4.0e-3, 4.0e-3),
    "S2_plate": (10.0e-3, 10.0e-3, 0.25e-3),
    "S3_foil": (10.0e-3, 10.0e-3, 0.025e-3),
}

# P2: same approximate values as scripts/p2_prediction_table.py
P2_MATERIALS = {
    "Si": (2330.0, 28.086e-3, 1, 645.0),
    "Ge": (5323.0, 72.63e-3, 1, 374.0),
    "diamond": (3515.0, 12.011e-3, 1, 2230.0),
    "TeO2": (6020.0, 159.6e-3, 3, 230.0),
}
P2_CUBE_EDGES_M = (1.0e-3, 1.0e-2, 5.0e-2)


def surface_terms(t: float, area: float, volume: float, debye_k: float, atom_density: float) -> dict:
    phonon = max(
        sb.surface_phonon_heat_capacity(t, area, sb.transverse_speed_from_debye(debye_k, atom_density, a), a)
        for a in ALPHA_BAND)
    tls = sb.tls_oxide_heat_capacity(t, area, OXIDE_THICKNESS_M, TLS_DENSITY_MAX)
    spins_field = sb.surface_spin_heat_capacity(t, area, SPIN_DENSITY_PER_M2, FIELD_T)
    spins_bound = sb.surface_spin_interaction_bound(t, area, SPIN_DENSITY_PER_M2, FREEZING_K)
    total = phonon + tls + spins_field + spins_bound
    return {"surface_phonon": phonon, "oxide_tls_max": tls, "surface_spins_1mT": spins_field,
            "surface_spins_interaction_bound": spins_bound, "total": total}


def as_fractions(terms: dict, baseline: float) -> dict:
    return {name: value / baseline for name, value in terms.items()}


def p1_rows() -> list:
    rows = []
    for name, (length, width, thick) in P1_SAMPLES.items():
        volume = length * width * thick
        area = 2.0 * (length * width + length * thick + width * thick)
        moles = AL_DENSITY * volume / AL_MOLAR
        n = moles * k.AVOGADRO_CONSTANT_PER_MOL / volume
        spacing = scales.mean_atomic_spacing(n)
        threshold = p1.lattice_threshold_per_atom(spacing, area / volume)
        band = dict(zip(("prefactor_0.25", "prefactor_1", "prefactor_4"), p1.predicted_band(threshold, **P1_PLANNING)))
        at = {}
        for label, t in band.items():
            baseline = moles * p1.baseline_molar_heat_capacity(t, **P1_PLANNING)
            at[label] = {"T_K": t, "baseline_J_per_K": baseline,
                         "fraction_of_baseline": as_fractions(surface_terms(t, area, volume, P1_PLANNING["debye_k"], n), baseline)}
        rows.append({"sample": name, "area_over_volume_per_m": area / volume, "at_predicted_T": at,
                     "spin_entropy_fraction_of_E3_capacity": sb.surface_spin_capacity_fraction(SPIN_DENSITY_PER_M2, spacing)})
    return rows


def p2_rows() -> list:
    rows = []
    for name, (rho, molar, atoms, theta) in P2_MATERIALS.items():
        n = rho / molar * k.AVOGADRO_CONSTANT_PER_MOL * atoms
        spacing = scales.mean_atomic_spacing(n)
        for edge in P2_CUBE_EDGES_M:
            volume, area = edge**3, 6.0 * edge**2
            threshold = p2.lattice_threshold_per_atom(spacing, area / volume)
            band = dict(zip(("prefactor_0.25", "prefactor_1", "prefactor_4"), p2.predicted_band(threshold, theta)))
            at = {}
            for label, t in band.items():
                baseline = n * volume * k.BOLTZMANN_CONSTANT_J_PER_K * p2.phonon_heat_capacity_per_atom(t, theta)
                at[label] = {"T_K": t, "baseline_J_per_K": baseline,
                             "fraction_of_baseline": as_fractions(surface_terms(t, area, volume, theta, n), baseline)}
            rows.append({"material": name, "cube_edge_m": edge, "at_predicted_T": at})
    return rows


def main() -> None:
    result = {
        "generated_by": "scripts/surface_baseline_table.py",
        "inputs": "P1: Phillips (1959) planning values; P2: approximate handbook values; see script docstring",
        "assumptions": {"alpha_band": list(ALPHA_BAND), "oxide_thickness_m": OXIDE_THICKNESS_M,
                        "tls_density_max_per_J_m3": TLS_DENSITY_MAX, "spin_density_per_m2": SPIN_DENSITY_PER_M2,
                        "field_T": FIELD_T, "spin_freezing_K": FREEZING_K},
        "P1": p1_rows(),
        "P2": p2_rows(),
    }
    out = ROOT / "docs" / "surface_baseline_table.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Known-physics surface excess at E3's predicted T, as a fraction of the baseline")
    print("(prefactor 0.25 / 1 / 4)")
    for r in result["P1"]:
        fr = [r["at_predicted_T"][key]["fraction_of_baseline"]["total"] for key in ("prefactor_0.25", "prefactor_1", "prefactor_4")]
        ts = [r["at_predicted_T"][key]["T_K"] for key in ("prefactor_0.25", "prefactor_1", "prefactor_4")]
        print(f"P1 {r['sample']:9} T* {ts[0]:.3f}/{ts[1]:.3f}/{ts[2]:.3f} K   surface {fr[0]:.1e}/{fr[1]:.1e}/{fr[2]:.1e}")
    for r in result["P2"]:
        fr = [r["at_predicted_T"][key]["fraction_of_baseline"]["total"] for key in ("prefactor_0.25", "prefactor_1", "prefactor_4")]
        ts = [r["at_predicted_T"][key]["T_K"] for key in ("prefactor_0.25", "prefactor_1", "prefactor_4")]
        print(f"P2 {r['material']:7} {r['cube_edge_m']*1e3:3.0f} mm  T* {ts[0]:.3f}/{ts[1]:.3f}/{ts[2]:.3f} K   surface {fr[0]:.1e}/{fr[1]:.1e}/{fr[2]:.1e}")


if __name__ == "__main__":
    main()
