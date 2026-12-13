#!/usr/bin/env python3
"""E3 crossing scaling and known length scales for P1, P2 and P3 geometries.

For each registered or illustrative geometry: E3's predicted crossing T*(1), its
scaling exponent d ln T*/d ln L (all lengths scaled together), the equilibrium
length scales of known physics at T* against the smallest sample dimension, and
the temperature scales of known finite-size effects. Uses the frozen P1, P2 and
P3 prediction code and the same planning values as the earlier tables. Opens no
measured heat-capacity data. Writes docs/locality_table.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from e3_core import constants as k  # noqa: E402
from e3_core import locality as loc  # noqa: E402
from e3_core import prediction_p1 as p1  # noqa: E402
from e3_core import prediction_p2 as p2  # noqa: E402
from e3_core import prediction_p3 as p3  # noqa: E402
from e3_core import scales  # noqa: E402
from scripts.p3_prediction_table import METALS as P3_METALS  # noqa: E402
from scripts.surface_baseline_table import (  # noqa: E402
    AL_DENSITY, AL_MOLAR, P1_PLANNING, P1_SAMPLES, P2_CUBE_EDGES_M, P2_MATERIALS)

# Free-electron Fermi velocities (m/s), handbook values (Ashcroft and Mermin, table 2.1)
FERMI_VELOCITY = {"Al": 2.03e6, "Cu": 1.57e6, "Ag": 1.39e6, "Au": 1.40e6}
P3_DIAMETERS_M = (10e-9, 20e-9, 50e-9)


def box(dims, scale=1.0):
    a, b, c = (scale * x for x in dims)
    return a * b * c, 2.0 * (a * b + a * c + b * c), min(a, b, c)


def p1_rows() -> list:
    g, tc, theta = P1_PLANNING["gamma"], P1_PLANNING["tc_k"], P1_PLANNING["debye_k"]
    n = AL_DENSITY / AL_MOLAR * k.AVOGADRO_CONSTANT_PER_MOL
    a = scales.mean_atomic_spacing(n)
    v = loc.debye_sound_speed(theta, n)
    xi0 = loc.bcs_coherence_length(FERMI_VELOCITY["Al"], tc)
    rows = []
    for name, dims in P1_SAMPLES.items():
        def crossing(scale, dims=dims):
            vol, area, _ = box(dims, scale)
            return p1.predicted_crossing_temperature(p1.lattice_threshold_per_atom(a, area / vol), g, tc, theta, 1.0)
        t = crossing(1.0)
        lmin = box(dims)[2]
        rows.append({
            "sample": name, "smallest_dimension_m": lmin, "T_star_1_K": t,
            "scaling_exponent": loc.scaling_exponent(crossing, 1.0),
            "phonon_wavelength_over_Lmin": loc.dominant_phonon_wavelength(t, v) / lmin,
            "coherence_length_over_Lmin": xi0 / lmin,
            "gapped_correction_exp_minus_L_over_xi0": loc.gapped_finite_size_factor(lmin, xi0),
            "lowest_mode_T_K": loc.lowest_mode_temperature(lmin, v),
        })
    return rows


def p2_rows() -> list:
    rows = []
    for name, (rho, molar, atoms, theta) in P2_MATERIALS.items():
        n = rho / molar * k.AVOGADRO_CONSTANT_PER_MOL * atoms
        a = scales.mean_atomic_spacing(n)
        v = loc.debye_sound_speed(theta, n)
        for edge in P2_CUBE_EDGES_M:
            def crossing(length):
                return p2.predicted_crossing_temperature(p2.lattice_threshold_per_atom(a, 6.0 / length), theta, 1.0)
            t = crossing(edge)
            rows.append({
                "material": name, "cube_edge_m": edge, "T_star_1_K": t,
                "scaling_exponent": loc.scaling_exponent(crossing, edge),
                "phonon_wavelength_over_L": loc.dominant_phonon_wavelength(t, v) / edge,
                "lowest_mode_T_K": loc.lowest_mode_temperature(edge, v),
            })
    return rows


def p3_rows() -> list:
    rows = []
    for metal, (rho, molar, gamma, theta) in P3_METALS.items():
        n = rho / molar * k.AVOGADRO_CONSTANT_PER_MOL
        a = scales.mean_atomic_spacing(n)
        v = loc.debye_sound_speed(theta, n)
        for d in P3_DIAMETERS_M:
            def crossing(diameter):
                threshold = p3.lattice_threshold_per_atom(a, p3.area_over_volume_sphere(diameter))
                return p3.predicted_crossing_temperature(threshold, gamma, theta, 1.0)
            t = crossing(d)
            row = {
                "metal": metal, "d32_m": d, "T_star_1_K": t,
                "scaling_exponent": loc.scaling_exponent(crossing, d),
                "phonon_wavelength_over_d": loc.dominant_phonon_wavelength(t, v) / d,
                "lowest_mode_T_K": loc.lowest_mode_temperature(d, v),
                "kubo_spacing_K": p3.kubo_spacing_k(d, n, gamma),
            }
            if metal in FERMI_VELOCITY:
                row["electron_thermal_length_over_d"] = loc.electron_thermal_length(t, FERMI_VELOCITY[metal]) / d
                row["electron_orbit_T_K"] = loc.electron_orbit_temperature(d, FERMI_VELOCITY[metal])
            rows.append(row)
    return rows


def main() -> None:
    result = {
        "generated_by": "scripts/locality_table.py",
        "inputs": "planning values as in surface_baseline_table.py and p3_prediction_table.py; free-electron v_F",
        "known_exponents": loc.KNOWN_EXPONENTS,
        "P1": p1_rows(), "P2": p2_rows(), "P3": p3_rows(),
    }
    (ROOT / "docs" / "locality_table.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
