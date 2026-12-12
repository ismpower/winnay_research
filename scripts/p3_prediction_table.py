#!/usr/bin/env python3
"""Illustrative P3 predicted bands for free metal nanoparticles.

For each metal and Sauter diameter d32, computes the predicted crossing band
T*(0.25), T*(1), T*(4); the Kubo spacing; and how large the known lattice
surface term is next to what E3 needs at T*. Inputs are approximate bulk
handbook planning values (gamma, Theta_D, density), used only for this table.
A real analysis takes them from inclusion criterion 9 of the pre-registration.
Opens no nanoparticle heat-capacity data. Writes docs/p3_prediction_table.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from e3_core import constants as k  # noqa: E402
from e3_core import prediction_p3 as p3  # noqa: E402
from e3_core import scales  # noqa: E402

# name: (density kg/m^3, molar mass kg/mol, gamma J/(mol K^2), Theta_D K); approximate bulk values
METALS = {
    "Cu": (8960.0, 63.546e-3, 0.695e-3, 343.5),
    "Ag": (10490.0, 107.868e-3, 0.646e-3, 225.0),
    "Au": (19300.0, 196.967e-3, 0.729e-3, 165.0),
    "Pd": (12020.0, 106.42e-3, 9.42e-3, 274.0),
    "Pt": (21450.0, 195.084e-3, 6.8e-3, 240.0),
}
DIAMETERS_M = (3e-9, 5e-9, 10e-9, 20e-9, 50e-9)
PREFACTORS = (0.25, 1.0, 4.0)


def row(metal: str, d32: float) -> dict:
    rho, molar, gamma, theta = METALS[metal]
    n = rho / molar * k.AVOGADRO_CONSTANT_PER_MOL
    a = scales.mean_atomic_spacing(n)
    av = p3.area_over_volume_sphere(d32)
    threshold = p3.lattice_threshold_per_atom(a, av)
    band = p3.predicted_band(threshold, gamma, theta)
    kubo = p3.kubo_spacing_k(d32, n, gamma)
    at = {}
    for f, t in zip(PREFACTORS, band):
        known_c = p3.known_surface_heat_capacity_per_atom(t, theta, a, av)
        at[f"prefactor_{f:g}"] = {
            "T_K": t,
            "known_surface_entropy_over_required": p3.known_surface_entropy_per_surface_atom(t, theta) / f,
            "allowance_over_bulk_C": p3.KNOWN_SURFACE_FACTOR * known_c / p3.bulk_heat_capacity_per_atom(t, gamma, theta),
        }
    return {"metal": metal, "d32_m": d32, "surface_atom_fraction": threshold,
            "kubo_spacing_K": kubo,
            "window_K": [0.8 * band[0], 1.1 * band[2]],
            "window_clears_kubo": p3.window_starts_above_kubo(0.8 * band[0], d32, n, gamma),
            "discriminates": p3.discriminates(band[0], p3.bulk_heat_capacity_per_atom(band[0], gamma, theta), theta, a, av),
            "at_predicted_T": at}


def main() -> None:
    rows = [row(m, d) for m in METALS for d in DIAMETERS_M]
    result = {"generated_by": "scripts/p3_prediction_table.py",
              "inputs": "approximate bulk handbook planning values; see script docstring",
              "known_surface_factor": p3.KNOWN_SURFACE_FACTOR, "rows": rows}
    out = ROOT / "docs" / "p3_prediction_table.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("metal d32   T*(0.25)/T*(1)/T*(4) K   Kubo K  known/required (f=0.25)  allowance/bulk C (f=0.25)")
    for r in rows:
        ts = [r["at_predicted_T"][f"prefactor_{f:g}"]["T_K"] for f in PREFACTORS]
        low = r["at_predicted_T"]["prefactor_0.25"]
        flag = "" if r["window_clears_kubo"] else "  (fails Kubo rule)"
        flag += "" if r["discriminates"] else "  (fails discrimination rule)"
        print(f"{r['metal']:3} {r['d32_m'] * 1e9:3.0f} nm  {ts[0]:5.1f}/{ts[1]:5.1f}/{ts[2]:5.1f}   "
              f"{r['kubo_spacing_K']:7.3f}  {low['known_surface_entropy_over_required']:.2f}"
              f"                   {low['allowance_over_bulk_C']:.2f}{flag}")


if __name__ == "__main__":
    main()
