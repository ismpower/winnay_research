#!/usr/bin/env python3
"""Rule-based triage for the P3 screening (criteria 5, 6 and 10), with no data.

For each candidate whose metal, stated particle size and stated temperature
range are known from its methods section, computes with the frozen
prediction_p3 code the registered window [0.8 T*(0.25), 1.1 T*(4)], the
discrimination rule (criterion 5) and the Kubo rule (criterion 6). The stated
mean size stands in for d32, and handbook bulk planning values stand in for
the criterion-9 reference, so a pass here is necessary, not sufficient.
Opens no nanoparticle heat-capacity data. Writes docs/p3_screening_triage.json.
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
from scripts.p3_prediction_table import METALS as PLANNING  # noqa: E402

# Extra planning values (density kg/m^3, molar mass kg/mol, gamma J/(mol K^2), Theta_D K)
METALS = dict(PLANNING)
METALS.update({
    "Pb": (11340.0, 207.2e-3, 2.98e-3, 105.0),
    "In": (7310.0, 114.818e-3, 1.69e-3, 108.0),
})

# id: (metal, stated mean diameter m, stated range K (low, high)); from methods sections only
CANDIDATES = {
    "P-A Chen 1995 PRB 52 9364": ("Pd", 8.4e-9, (0.7, 20.0)),
    "P-B Chen 1996 Czech JP 46 (3.2 nm)": ("Pd", 3.2e-9, (0.3, 25.0)),
    "P-B Chen 1996 Czech JP 46 (4.8 nm)": ("Pd", 4.8e-9, (0.3, 25.0)),
    "P-K Rupp 1987 PRB 36 7888": ("Pd", 6.0e-9, (150.0, 300.0)),
    "P-N Novotny 1973 PRB 8 4186 (Pb 6.0 nm)": ("Pb", 6.0e-9, (1.5, 15.0)),
    "P-N Novotny 1973 PRB 8 4186 (In 2.2 nm)": ("In", 2.2e-9, (1.5, 15.0)),
    "C-A Chen 1994 CJP 32 479": ("Cu", 50e-9, (0.3, 20.0)),
    "C-B Chen 1995 NSM 6 597": ("Cu", 50e-9, (1.0, 20.0)),
}


def triage(metal: str, d32: float, stated: tuple[float, float]) -> dict:
    rho, molar, gamma, theta = METALS[metal]
    n = rho / molar * k.AVOGADRO_CONSTANT_PER_MOL
    a = scales.mean_atomic_spacing(n)
    av = p3.area_over_volume_sphere(d32)
    band = p3.predicted_band(p3.lattice_threshold_per_atom(a, av), gamma, theta)
    low, high = 0.8 * band[0], 1.1 * band[2]
    return {
        "metal": metal, "stated_d_m": d32, "stated_range_K": list(stated),
        "window_K": [low, high],
        "c5_discriminates": p3.discriminates(band[0], p3.bulk_heat_capacity_per_atom(band[0], gamma, theta), theta, a, av),
        "c6_clears_kubo": p3.window_starts_above_kubo(low, d32, n, gamma),
        "c10_range_covers_window": stated[0] <= low and stated[1] >= high,
    }


def main() -> None:
    out = {"generated_by": "scripts/p3_screening_triage.py",
           "note": "stated mean size used as d32; handbook planning values; necessary, not sufficient",
           "candidates": {name: triage(*spec) for name, spec in CANDIDATES.items()}}
    (ROOT / "docs" / "p3_screening_triage.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    for name, r in out["candidates"].items():
        print(f"{name:42s} window {r['window_K'][0]:6.1f}-{r['window_K'][1]:6.1f} K  "
              f"c5 {r['c5_discriminates']!s:5s} c6 {r['c6_clears_kubo']!s:5s} c10 {r['c10_range_covers_window']}")


if __name__ == "__main__":
    main()
