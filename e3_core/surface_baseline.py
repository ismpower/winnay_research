"""Known-physics surface contributions to low-temperature heat capacity.

This is the "textbook competitor" for P1 and P2: everything a sample's surface
adds to its heat capacity under established physics, with no E3 input. It is
not part of either registration and changes no frozen file.

Three contributions, each proportional to the surface area A:

1. Surface vibrations of a traction-free elastic body (two-term Weyl law).
   Mode count below angular frequency w:
       N(w) = a V w^3 + b A w^2 + ...
   with, for an isotropic solid of transverse speed c_t, longitudinal speed c_l
   and alpha = (c_t/c_l)^2,
       a = (2/c_t^3 + 1/c_l^3) / (6 pi^2)
       b = (2 alpha^2 - 3 alpha + 3) / (16 pi (1 - alpha) c_t^2)
   Source: Capoferri, Friedlander, Levitin, Vassiliev, "Two-term spectral
   asymptotics in linear elasticity", arXiv:2207.13636, Table 2 (d = 3, free
   boundary). The table prints the factor as mu^1; dimensional analysis requires
   1/mu = 1/c_t^2 (unit density), which is used here and tested.
   Heat capacity from the b-term: C_s = 12 zeta(3) b A k_B (k_B T/hbar)^2.

2. Two-level systems (TLS) in an amorphous surface oxide of thickness d:
       C_tls = (pi^2/6) P k_B^2 T A d,
   with P the TLS density of states per energy per volume (an assumption,
   scanned over decades by the caller).

3. Unpaired surface spins of areal density sigma_s (spin 1/2):
   Schottky heat capacity in a field B, and an interaction-broadened bound
   min(k_B (T_f/2T)^2, 0.439 k_B) per spin.

All quantities are SI. "Per atom" quantities are in units of k_B.
"""

from __future__ import annotations

import math

from . import bcs
from .constants import BOLTZMANN_CONSTANT_J_PER_K, REDUCED_PLANCK_CONSTANT_J_S

_K_B = BOLTZMANN_CONSTANT_J_PER_K
_HBAR = REDUCED_PLANCK_CONSTANT_J_S
APERY_ZETA3 = 1.2020569031595942853997
BOHR_MAGNETON_J_PER_T = 9.2740100783e-24  # CODATA 2018
ELECTRON_G_FACTOR = 2.00231930436256      # CODATA 2018, magnitude
SCHOTTKY_MAX_PER_KB = 0.43922             # maximum of x^2 e^x/(1+e^x)^2, at x = 2.3994


def _positive(value: float, name: str) -> float:
    value = float(value)
    if not math.isfinite(value) or value <= 0.0:
        raise ValueError(f"{name} must be finite and greater than zero")
    return value


def _alpha(alpha: float) -> float:
    alpha = _positive(alpha, "alpha")
    if alpha >= 0.75:
        # c_l^2 = c_t^2 (4/3 + K/mu) > (4/3) c_t^2 for any stable isotropic solid
        raise ValueError("alpha = (c_t/c_l)^2 must be below 3/4 for a stable isotropic solid")
    return alpha


# ---------------------------------------------------------------------------
# Elastic mode counting
# ---------------------------------------------------------------------------

def alpha_from_poisson_ratio(nu: float) -> float:
    """Return alpha = (c_t/c_l)^2 = (1 - 2 nu)/(2 (1 - nu)) for Poisson ratio nu."""
    nu = float(nu)
    if not -1.0 < nu < 0.5:
        raise ValueError("Poisson ratio must lie in (-1, 0.5)")
    return (1.0 - 2.0 * nu) / (2.0 * (1.0 - nu))


def rayleigh_speed_ratio(alpha: float) -> float:
    """Return c_R/c_t: sqrt of the root in (0, 1) of w^3 - 8w^2 + 8(3 - 2 alpha) w + 16(alpha - 1)."""
    alpha = _alpha(alpha)

    def cubic(w: float) -> float:
        return w**3 - 8.0 * w**2 + 8.0 * (3.0 - 2.0 * alpha) * w + 16.0 * (alpha - 1.0)

    lo, hi = 0.0, 1.0
    if cubic(lo) >= 0.0 or cubic(hi) <= 0.0:
        raise ValueError("no Rayleigh root in (0, 1)")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if cubic(mid) < 0.0:
            lo = mid
        else:
            hi = mid
    return math.sqrt(0.5 * (lo + hi))


def surface_shape_factor(alpha: float) -> float:
    """Return beta = (2 alpha^2 - 3 alpha + 3)/(1 - alpha), so that b = beta/(16 pi c_t^2)."""
    alpha = _alpha(alpha)
    return (2.0 * alpha**2 - 3.0 * alpha + 3.0) / (1.0 - alpha)


def bulk_mode_coefficient(c_t: float, alpha: float) -> float:
    """Return a in N = a V w^3: (2/c_t^3 + 1/c_l^3)/(6 pi^2), with c_l = c_t/sqrt(alpha)."""
    c_t = _positive(c_t, "c_t")
    alpha = _alpha(alpha)
    return (2.0 + alpha**1.5) / (6.0 * math.pi**2 * c_t**3)


def surface_mode_coefficient(c_t: float, alpha: float) -> float:
    """Return b in N = ... + b A w^2 for a traction-free surface."""
    return surface_shape_factor(alpha) / (16.0 * math.pi * _positive(c_t, "c_t") ** 2)


def transverse_speed_from_debye(debye_k: float, atom_density_per_m3: float, alpha: float) -> float:
    """Return c_t from Theta_D, using 3/c_D^3 = 2/c_t^3 + 1/c_l^3 and k Theta = hbar c_D (6 pi^2 n)^(1/3)."""
    c_debye = (_K_B * _positive(debye_k, "debye_k")
               / (_HBAR * (6.0 * math.pi**2 * _positive(atom_density_per_m3, "atom_density_per_m3")) ** (1.0 / 3.0)))
    return c_debye * ((2.0 + _alpha(alpha) ** 1.5) / 3.0) ** (1.0 / 3.0)


# ---------------------------------------------------------------------------
# Heat capacities (J/K)
# ---------------------------------------------------------------------------

def bulk_phonon_heat_capacity(temperature_k: float, volume_m3: float, c_t: float, alpha: float) -> float:
    """Return 3 a V k_B (k_B T/hbar)^3 * Gamma(5) zeta(4) = (2 pi^2/15) k_B V (k_B T/hbar)^3 (2/c_t^3 + 1/c_l^3)."""
    x = _K_B * _positive(temperature_k, "temperature_k") / _HBAR
    return 3.0 * bulk_mode_coefficient(c_t, alpha) * _positive(volume_m3, "volume_m3") * _K_B * x**3 * (4.0 * math.pi**4 / 15.0)


def surface_phonon_heat_capacity(temperature_k: float, area_m2: float, c_t: float, alpha: float) -> float:
    """Return C_s = 12 zeta(3) b A k_B (k_B T/hbar)^2 for a traction-free surface."""
    x = _K_B * _positive(temperature_k, "temperature_k") / _HBAR
    return 12.0 * APERY_ZETA3 * surface_mode_coefficient(c_t, alpha) * _positive(area_m2, "area_m2") * _K_B * x**2


def surface_to_bulk_phonon_ratio(temperature_k: float, area_over_volume_per_m: float, c_t: float, alpha: float) -> float:
    """Return C_s/C_bulk(phonon) = 45 zeta(3) beta/(8 pi^3 (2 + alpha^1.5)) * (A/V) * hbar c_t/(k_B T)."""
    alpha = _alpha(alpha)
    length = _HBAR * _positive(c_t, "c_t") / (_K_B * _positive(temperature_k, "temperature_k"))
    prefactor = 45.0 * APERY_ZETA3 * surface_shape_factor(alpha) / (8.0 * math.pi**3 * (2.0 + alpha**1.5))
    return prefactor * _positive(area_over_volume_per_m, "area_over_volume_per_m") * length


def tls_oxide_heat_capacity(temperature_k: float, area_m2: float, oxide_thickness_m: float, tls_density_per_j_m3: float) -> float:
    """Return (pi^2/6) P k_B^2 T A d for a uniform TLS density P in the oxide."""
    return (math.pi**2 / 6.0 * _positive(tls_density_per_j_m3, "tls_density_per_j_m3") * _K_B**2
            * _positive(temperature_k, "temperature_k") * _positive(area_m2, "area_m2")
            * _positive(oxide_thickness_m, "oxide_thickness_m"))


def schottky_heat_capacity_per_spin(splitting_j: float, temperature_k: float) -> float:
    """Return the two-level Schottky heat capacity k_B x^2 e^x/(1 + e^x)^2, x = Delta/(k_B T)."""
    x = _positive(splitting_j, "splitting_j") / (_K_B * _positive(temperature_k, "temperature_k"))
    if x > 700.0:
        return 0.0
    return _K_B * x**2 * math.exp(-x) / (1.0 + math.exp(-x)) ** 2


def surface_spin_heat_capacity(temperature_k: float, area_m2: float, spin_density_per_m2: float, field_t: float) -> float:
    """Return Schottky heat capacity of free spin-1/2 surface spins in field B (Delta = g mu_B B)."""
    splitting = ELECTRON_G_FACTOR * BOHR_MAGNETON_J_PER_T * _positive(field_t, "field_t")
    return (_positive(spin_density_per_m2, "spin_density_per_m2") * _positive(area_m2, "area_m2")
            * schottky_heat_capacity_per_spin(splitting, temperature_k))


def surface_spin_interaction_bound(temperature_k: float, area_m2: float, spin_density_per_m2: float, freezing_k: float) -> float:
    """Return an upper bound on heat capacity of spin-1/2 surface spins whose splittings reach k_B T_f.

    Per spin: k_B (T_f/(2T))^2 (high-T Schottky with the largest splitting), capped
    at the two-level maximum SCHOTTKY_MAX_PER_KB k_B, which no two-level system exceeds.
    """
    ratio = _positive(freezing_k, "freezing_k") / (2.0 * _positive(temperature_k, "temperature_k"))
    per_spin = min(ratio**2, SCHOTTKY_MAX_PER_KB)
    return _positive(spin_density_per_m2, "spin_density_per_m2") * _positive(area_m2, "area_m2") * _K_B * per_spin


def surface_spin_capacity_fraction(spin_density_per_m2: float, spacing_m: float) -> float:
    """Return (sigma_s ln 2)/(1/a^2): maximum spin-1/2 surface entropy as a fraction of one k_B per surface site."""
    return _positive(spin_density_per_m2, "spin_density_per_m2") * math.log(2.0) * _positive(spacing_m, "spacing_m") ** 2


def phonon_integral_check() -> tuple[float, float]:
    """Return (numeric, exact) for int_0^inf x^3 e^x/(e^x-1)^2 dx = 6 zeta(3)."""
    def f(x: float) -> float:
        if x < 1e-8:
            return x
        e = math.exp(-x)
        return x**3 * e / (1.0 - e) ** 2
    return bcs.integrate(f, 0.0, 60.0), 6.0 * APERY_ZETA3
