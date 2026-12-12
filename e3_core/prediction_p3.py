"""Prediction P3 (draft): lattice-capacity crossing in free metal nanoparticles.

Implements every quantity used by docs/PREREGISTRATION_P3.md. P3 applies the
framework of P1 and P2 unchanged to isolated nanoparticles of a normal
(non-superconducting, non-magnetic) elemental metal, where A/V = 6/d32 is
large and the crossing moves to tens of kelvin.

- Active entropy: electrons gamma*T plus the full Debye phonon entropy (the
  T^3 law of P2 is not valid at these temperatures).
- Threshold: s_th = a * (A/V), a = n^(-1/3), exactly as in P1.
- Baseline: the bulk reference heat capacity plus KNOWN_SURFACE_FACTOR times
  the exact lattice surface heat capacity (e3_core.area_law, free faces).
- Observable: the P1 departure rule, reused unchanged.

Molar quantities are SI (J mol^-1 K^-n). "Per atom" quantities are in k_B.
"""

from __future__ import annotations

import math
from typing import Callable, Sequence

from . import area_law
from .constants import AVOGADRO_CONSTANT_PER_MOL, BOLTZMANN_CONSTANT_J_PER_K
from .prediction_p1 import PREFACTOR_BAND, departure_temperature, lattice_threshold_per_atom  # noqa: F401

GAS_CONSTANT_J_PER_MOL_K = AVOGADRO_CONSTANT_PER_MOL * BOLTZMANN_CONSTANT_J_PER_K
KNOWN_SURFACE_FACTOR = 2.0   # proposed R3-P3: upper allowance on the known surface term
PAIR_RATIO_MIN = 4.0         # proposed R3-P3: smallest A/V ratio for the two-sample test
KUBO_MARGIN = 3.0            # window must start at least 3 Kubo spacings above zero
MAX_ALLOWANCE_FRACTION = 0.3  # proposed R3-P3: allowance at T*(0.25) at most 30% of bulk C


def _positive(value: float, name: str) -> float:
    value = float(value)
    if not math.isfinite(value) or value <= 0.0:
        raise ValueError(f"{name} must be finite and greater than zero")
    return value


# ---------------------------------------------------------------------------
# Full Debye functions, per atom, in k_B
# ---------------------------------------------------------------------------

def _integrate(func: Callable[[float], float], upper: float, pieces: int = 16, order: int = 8) -> float:
    """Return the integral of func over (0, upper) with composite Gauss-Legendre."""
    total = 0.0
    step = upper / pieces
    for i in range(pieces):
        lo = i * step
        mid, half = lo + 0.5 * step, 0.5 * step
        total += half * sum(w * func(mid + half * x) for x, w in area_law.gauss_legendre(order))
    return total


def debye_entropy_per_atom(temperature_k: float, debye_k: float) -> float:
    """Return the full Debye entropy per atom: 3[(4/x^3) int_0^x u^3/(e^u-1) du - ln(1-e^-x)]."""
    x = _positive(debye_k, "debye_k") / _positive(temperature_k, "temperature_k")
    if x > 60.0:
        return 0.8 * math.pi**4 / x**3
    integral = _integrate(lambda u: u**3 / math.expm1(u), x)
    return 3.0 * (4.0 * integral / x**3 - math.log(-math.expm1(-x)))


def debye_heat_capacity_per_atom(temperature_k: float, debye_k: float) -> float:
    """Return the full Debye heat capacity per atom: (9/x^3) int_0^x u^4 e^u/(e^u-1)^2 du."""
    x = _positive(debye_k, "debye_k") / _positive(temperature_k, "temperature_k")
    if x > 60.0:
        return 2.4 * math.pi**4 / x**3
    integral = _integrate(lambda u: u**4 / (4.0 * math.sinh(0.5 * u) ** 2), x)
    return 9.0 * integral / x**3


def active_entropy_per_atom(temperature_k: float, gamma: float, debye_k: float) -> float:
    """Return S_act/(N k_B) of the bulk metal: gamma*T/R plus the full Debye entropy."""
    t = _positive(temperature_k, "temperature_k")
    return _positive(gamma, "gamma") * t / GAS_CONSTANT_J_PER_MOL_K + debye_entropy_per_atom(t, debye_k)


def bulk_heat_capacity_per_atom(temperature_k: float, gamma: float, debye_k: float) -> float:
    """Return the model bulk heat capacity per atom: gamma*T/R plus the full Debye term."""
    t = _positive(temperature_k, "temperature_k")
    return _positive(gamma, "gamma") * t / GAS_CONSTANT_J_PER_MOL_K + debye_heat_capacity_per_atom(t, debye_k)


def active_entropy_from_table(temperature_k: float, temperatures_k: Sequence[float],
                              molar_heat_capacities: Sequence[float], gamma: float) -> float:
    """Return S_act/(N k_B) at temperature_k by integrating a bulk reference table of C/T.

    Below the first point T0, C = gamma*T + (C0 - gamma*T0)(T/T0)^3 is assumed,
    which contributes gamma*T0 + (C0 - gamma*T0)/3. Above it, trapezoid in T.
    """
    rows = sorted(zip(temperatures_k, molar_heat_capacities))
    target = _positive(temperature_k, "temperature_k")
    t0, c0 = rows[0]
    if not t0 <= target <= rows[-1][0]:
        raise ValueError("temperature outside the reference table")
    entropy = gamma * t0 + (c0 - gamma * t0) / 3.0
    for (ta, ca), (tb, cb) in zip(rows[:-1], rows[1:]):
        if ta >= target:
            break
        if tb > target:
            cb = ca + (cb - ca) * (target - ta) / (tb - ta)
            tb = target
        entropy += 0.5 * (ca / ta + cb / tb) * (tb - ta)
    return entropy / GAS_CONSTANT_J_PER_MOL_K


# ---------------------------------------------------------------------------
# Particle geometry and size limits
# ---------------------------------------------------------------------------

def sauter_diameter(diameters_m: Sequence[float], counts: Sequence[float]) -> float:
    """Return d32 = sum(n d^3)/sum(n d^2), the diameter that gives the ensemble's A/V."""
    num = math.fsum(n * _positive(d, "diameter") ** 3 for d, n in zip(diameters_m, counts))
    den = math.fsum(n * d**2 for d, n in zip(diameters_m, counts))
    return num / den


def area_over_volume_sphere(sauter_diameter_m: float) -> float:
    """Return A/V = 6/d32 for an ensemble of spheres."""
    return 6.0 / _positive(sauter_diameter_m, "sauter_diameter_m")


def atoms_in_sphere(diameter_m: float, atom_density_per_m3: float) -> float:
    """Return the number of atoms in a sphere of the given diameter."""
    return math.pi / 6.0 * _positive(diameter_m, "diameter_m") ** 3 * _positive(atom_density_per_m3, "atom_density")


def kubo_spacing_k(diameter_m: float, atom_density_per_m3: float, gamma: float) -> float:
    """Return the mean electronic level spacing delta/k_B = pi^2 R / (3 gamma N), in kelvin.

    Uses the bulk density of states from gamma = (pi^2/3) k_B^2 g N_A, so no
    free-electron Fermi energy is needed. Below a few delta the gamma*T law fails.
    """
    n_atoms = atoms_in_sphere(diameter_m, atom_density_per_m3)
    return math.pi**2 * GAS_CONSTANT_J_PER_MOL_K / (3.0 * _positive(gamma, "gamma") * n_atoms)


# ---------------------------------------------------------------------------
# Prediction
# ---------------------------------------------------------------------------

def predicted_crossing_temperature(threshold_per_atom: float, gamma: float, debye_k: float,
                                   prefactor: float = 1.0) -> float:
    """Return T* where the active entropy per atom equals prefactor * threshold (bisection)."""
    target = _positive(prefactor, "prefactor") * _positive(threshold_per_atom, "threshold_per_atom")
    lo, hi = 1e-4 * debye_k, 2.0 * debye_k
    if not active_entropy_per_atom(lo, gamma, debye_k) < target < active_entropy_per_atom(hi, gamma, debye_k):
        raise ValueError("crossing not inside (1e-4 Theta_D, 2 Theta_D)")
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        lo, hi = (mid, hi) if active_entropy_per_atom(mid, gamma, debye_k) < target else (lo, mid)
    return math.sqrt(lo * hi)


def predicted_crossing_from_table(threshold_per_atom: float, temperatures_k: Sequence[float],
                                  molar_heat_capacities: Sequence[float], gamma: float,
                                  prefactor: float = 1.0) -> float:
    """Return T* from a bulk reference table (active_entropy_from_table), by bisection."""
    target = _positive(prefactor, "prefactor") * _positive(threshold_per_atom, "threshold_per_atom")
    lo, hi = min(temperatures_k), max(temperatures_k)

    def s(t: float) -> float:
        return active_entropy_from_table(t, temperatures_k, molar_heat_capacities, gamma)

    if not s(lo) < target < s(hi):
        raise ValueError("crossing not inside the reference table")
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if s(mid) < target else (lo, mid)
    return 0.5 * (lo + hi)


def predicted_band(threshold_per_atom: float, gamma: float, debye_k: float) -> tuple[float, float, float]:
    """Return (T*(0.25), T*(1), T*(4)) for the registered prefactor band."""
    low, high = PREFACTOR_BAND
    return tuple(predicted_crossing_temperature(threshold_per_atom, gamma, debye_k, f) for f in (low, 1.0, high))


def partner_crossing_temperature(measured_t1_k: float, sample1: dict, sample2: dict) -> float:
    """Prefactor-free two-sample prediction for two particle sizes of one metal.

    Each sample dict needs: spacing_m, area_over_volume_per_m, gamma, debye_k.
    """
    th1 = lattice_threshold_per_atom(sample1["spacing_m"], sample1["area_over_volume_per_m"])
    th2 = lattice_threshold_per_atom(sample2["spacing_m"], sample2["area_over_volume_per_m"])
    implied = active_entropy_per_atom(measured_t1_k, sample1["gamma"], sample1["debye_k"]) / th1
    return predicted_crossing_temperature(th2, sample2["gamma"], sample2["debye_k"], implied)


# ---------------------------------------------------------------------------
# Known surface physics and the registered baseline
# ---------------------------------------------------------------------------

def surface_atom_fraction(spacing_m: float, area_over_volume_per_m: float) -> float:
    """Return N_s/N = a (A/V), the fraction of atoms on the surface."""
    return lattice_threshold_per_atom(spacing_m, area_over_volume_per_m)


def known_surface_heat_capacity_per_atom(temperature_k: float, debye_k: float, spacing_m: float,
                                         area_over_volume_per_m: float) -> float:
    """Return the exact lattice surface heat capacity (free faces) per atom of the particle."""
    t = area_law.reduced_temperature(temperature_k, debye_k)
    return area_law.surface_heat_capacity_per_site(t, "free", levels=16, order=6) \
        * surface_atom_fraction(spacing_m, area_over_volume_per_m)


def known_surface_entropy_per_surface_atom(temperature_k: float, debye_k: float) -> float:
    """Return the exact lattice surface entropy per surface atom (free faces) at T."""
    return area_law.surface_entropy_per_site(area_law.reduced_temperature(temperature_k, debye_k),
                                             "free", levels=16, order=6)


def registered_baseline(bulk_per_atom: Callable[[float], float], debye_k: float, spacing_m: float,
                        area_over_volume_per_m: float,
                        factor: float = KNOWN_SURFACE_FACTOR) -> Callable[[float], float]:
    """Return C_base(T) per atom: bulk reference plus `factor` times the known surface term."""
    factor = float(factor)
    if factor < 0.0:
        raise ValueError("factor must be at least zero")

    def baseline(temperature_k: float) -> float:
        return bulk_per_atom(temperature_k) + factor * known_surface_heat_capacity_per_atom(
            temperature_k, debye_k, spacing_m, area_over_volume_per_m)

    return baseline


def known_allowance_fraction(temperature_k: float, bulk_per_atom_value: float, debye_k: float, spacing_m: float,
                             area_over_volume_per_m: float, factor: float = KNOWN_SURFACE_FACTOR) -> float:
    """Return factor * known surface heat capacity / bulk heat capacity at one temperature."""
    known = known_surface_heat_capacity_per_atom(temperature_k, debye_k, spacing_m, area_over_volume_per_m)
    return factor * known / _positive(bulk_per_atom_value, "bulk_per_atom_value")


def discriminates(temperature_k: float, bulk_per_atom_value: float, debye_k: float, spacing_m: float,
                  area_over_volume_per_m: float) -> bool:
    """Return True when the known-surface allowance at T*(0.25) is at most MAX_ALLOWANCE_FRACTION."""
    return known_allowance_fraction(temperature_k, bulk_per_atom_value, debye_k, spacing_m,
                                    area_over_volume_per_m) <= MAX_ALLOWANCE_FRACTION


def excess_per_surface_atom(temperature_k: float, measured_per_atom: float,
                            bulk_per_atom: Callable[[float], float], spacing_m: float,
                            area_over_volume_per_m: float) -> float:
    """Return (C - C_bulk) per surface atom (k_B), the quantity compared across sizes in F4."""
    return (measured_per_atom - bulk_per_atom(temperature_k)) / surface_atom_fraction(spacing_m, area_over_volume_per_m)


def window_starts_above_kubo(window_low_k: float, diameter_m: float, atom_density_per_m3: float,
                             gamma: float, margin: float = KUBO_MARGIN) -> bool:
    """Return True when the window starts at least `margin` Kubo spacings above zero."""
    return _positive(window_low_k, "window_low_k") >= margin * kubo_spacing_k(diameter_m, atom_density_per_m3, gamma)
