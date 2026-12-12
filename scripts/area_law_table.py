#!/usr/bin/env python3
"""Can the crystal's own area-law entropy supply E3's f * k_B per surface atom?

At each registered P1 and P2 predicted temperature T*(f), compares the exact
surface entropy per surface atom of a harmonic crystal (e3_core.area_law, free
faces) with the entropy E3 needs there, f * k_B per surface atom. Also reports
the electronic surface (Weyl) correction for the P1 aluminium samples.

Reuses the sample and material planning values of scripts/surface_baseline_table.py.
Opens no measured heat-capacity data (P1 and P2 stay blind).
Writes docs/area_law_table.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from e3_core import area_law as al  # noqa: E402
from e3_core import constants as k  # noqa: E402
from e3_core import prediction_p1 as p1  # noqa: E402
from e3_core import prediction_p2 as p2  # noqa: E402
from e3_core import scales  # noqa: E402
from surface_baseline_table import (  # noqa: E402
    AL_DENSITY, AL_MOLAR, P1_PLANNING, P1_SAMPLES, P2_CUBE_EDGES_M, P2_MATERIALS)

PREFACTORS = (0.25, 1.0, 4.0)
AL_VALENCE = 3


def compare(temperature_k: float, debye_k: float, prefactor: float) -> dict:
    t = al.reduced_temperature(temperature_k, debye_k)
    lattice = al.surface_entropy_per_site(t, "free")
    return {"T_K": temperature_k, "reduced_t": t, "required_per_surface_atom": prefactor,
            "lattice_surface_entropy_per_surface_atom": lattice,
            "lattice_over_required": lattice / prefactor}


def p1_rows() -> list:
    rows = []
    for name, (length, width, thick) in P1_SAMPLES.items():
        volume = length * width * thick
        area = 2.0 * (length * width + length * thick + width * thick)
        n = AL_DENSITY / AL_MOLAR * k.AVOGADRO_CONSTANT_PER_MOL
        threshold = p1.lattice_threshold_per_atom(scales.mean_atomic_spacing(n), area / volume)
        band = p1.predicted_band(threshold, **P1_PLANNING)
        k_f = al.fermi_wavevector(AL_VALENCE * n)
        rows.append({
            "sample": name, "area_over_volume_per_m": area / volume,
            "at_predicted_T": {f"prefactor_{f:g}": compare(t, P1_PLANNING["debye_k"], f) for f, t in zip(PREFACTORS, band)},
            "electron_surface_dos_fraction_hard_wall": al.electron_surface_dos_fraction(area / volume, k_f),
        })
    return rows


def p2_rows() -> list:
    rows = []
    for name, (rho, molar, atoms, theta) in P2_MATERIALS.items():
        n = rho / molar * k.AVOGADRO_CONSTANT_PER_MOL * atoms
        spacing = scales.mean_atomic_spacing(n)
        for edge in P2_CUBE_EDGES_M:
            band = p2.predicted_band(p2.lattice_threshold_per_atom(spacing, 6.0 / edge), theta)
            rows.append({"material": name, "cube_edge_m": edge,
                         "at_predicted_T": {f"prefactor_{f:g}": compare(t, theta, f) for f, t in zip(PREFACTORS, band)}})
    return rows


def model_summary() -> dict:
    t_peak, c_peak = al.peak_surface_heat_capacity("free")
    t_quarter = al.temperature_for_surface_entropy(0.25)
    return {
        "classical_surface_entropy_free": al.classical_surface_entropy_per_site("free"),
        "classical_surface_entropy_clamped": al.classical_surface_entropy_per_site("clamped"),
        "low_T_coefficient_free": al.LOW_T_FREE_COEFFICIENT,
        "peak_surface_heat_capacity_free": c_peak,
        "peak_at_T_over_Theta": t_peak / al.DEBYE_TO_LATTICE,
        "surface_entropy_reaches_0.25_at_T_over_Theta": t_quarter / al.DEBYE_TO_LATTICE,
        "aluminium_T_for_0.25_K": t_quarter / al.DEBYE_TO_LATTICE * P1_PLANNING["debye_k"],
    }


def main() -> None:
    result = {
        "generated_by": "scripts/area_law_table.py",
        "model": "simple-cubic nearest-neighbour harmonic lattice, exact slab surface term, Debye-matched omega_0",
        "units": "entropies per surface atom of one face, in k_B",
        "model_summary": model_summary(),
        "P1": p1_rows(),
        "P2": p2_rows(),
    }
    out = ROOT / "docs" / "area_law_table.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    m = result["model_summary"]
    print(f"Largest surface entropy (free faces): {m['classical_surface_entropy_free']:.3f} k_B per surface atom")
    print(f"Largest surface heat capacity: {m['peak_surface_heat_capacity_free']:.3f} k_B at T = {m['peak_at_T_over_Theta']:.2f} Theta_D")
    print(f"Aluminium reaches 0.25 k_B per surface atom only at {m['aluminium_T_for_0.25_K']:.0f} K")
    print("Lattice surface entropy / E3 requirement at T* (prefactor 0.25 / 1 / 4)")
    for r in result["P1"] + result["P2"]:
        label = r.get("sample") or f"{r['material']} {r['cube_edge_m'] * 1e3:.0f} mm"
        ratios = [r["at_predicted_T"][f"prefactor_{f:g}"]["lattice_over_required"] for f in PREFACTORS]
        print(f"{label:14} {ratios[0]:.1e} / {ratios[1]:.1e} / {ratios[2]:.1e}")
    for r in result["P1"]:
        print(f"P1 {r['sample']:9} electron surface DOS change {r['electron_surface_dos_fraction_hard_wall']:.1e}")


if __name__ == "__main__":
    main()
