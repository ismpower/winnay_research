"""Exact surface entropy of a harmonic crystal: can an area law reach heat capacity?

The E3 lab prediction needs an excess entropy of f * k_B per surface atom
(f in 0.25-4), because S_act = f k_B N a (A/V) = f k_B N_s with a = n^(-1/3).
This module asks whether the ordinary area-law (surface) term of a crystal's
own Gibbs entropy can supply it.

Model (exact, no fitting): simple-cubic lattice, one atom per site, nearest-
neighbour springs, each Cartesian component an independent scalar field with
dynamical matrix (K/m) * (lambda_x + lambda_y + lambda_z), lambda = 2 - 2 cos(theta).
A slab with (001) faces is solved exactly. For a free chain of L layers the
eigen-angles are theta_k = pi k / L, k = 0..L-1, so by the trapezoid rule

    sum_k F(theta_k) = (L/pi) * integral_0^pi F + (F(0) - F(pi)) / 2,

and each free face carries (F(0) - F(pi)) / 4. A face bonded to an immovable
wall ("clamped") has theta_k = pi k / (L + 1), k = 1..L, and carries
mean(F) / 2 - (F(0) + F(pi)) / 4. Here F(theta_z) is the in-plane average of a
single-oscillator function (entropy or heat capacity) at
omega^2 = omega_0^2 * (Lambda + lambda(theta_z)), Lambda = lambda_x + lambda_y.

Temperatures are reduced: t = k_B T / (hbar omega_0). Matching the low-T sound
speed c = omega_0 a to a Debye temperature gives t = (6 pi^2)^(1/3) T / Theta_D.

Results are per surface atom of one (001) face, all three components, in k_B.
Standard library only.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Callable

APERY_ZETA3 = 1.2020569031595942
DEBYE_TO_LATTICE = (6.0 * math.pi**2) ** (1.0 / 3.0)
LOW_T_FREE_COEFFICIENT = 9.0 * APERY_ZETA3 / (8.0 * math.pi)
COMPONENTS = 3
BOUNDARIES = ("free", "clamped")


def _positive(value: float, name: str) -> float:
    value = float(value)
    if not math.isfinite(value) or value <= 0.0:
        raise ValueError(f"{name} must be finite and greater than zero")
    return value


def _boundary(boundary: str) -> str:
    if boundary not in BOUNDARIES:
        raise ValueError(f"boundary must be one of {BOUNDARIES}")
    return boundary


# ---------------------------------------------------------------------------
# Quadrature on (0, pi), graded toward theta = 0 where the integrand is sharp
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def gauss_legendre(order: int) -> tuple[tuple[float, float], ...]:
    """Return Gauss-Legendre (node, weight) pairs on (-1, 1)."""
    if order < 1:
        raise ValueError("order must be at least 1")
    pairs = []
    for i in range(1, order + 1):
        x = math.cos(math.pi * (i - 0.25) / (order + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(2, order + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = order * (x * p1 - p0) / (x * x - 1.0) if order > 1 else 1.0
            step = p1 / dp
            x -= step
            if abs(step) < 1e-15:
                break
        p0, p1 = 1.0, x
        for k in range(2, order + 1):
            p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
        dp = order * (x * p1 - p0) / (x * x - 1.0) if order > 1 else 1.0
        pairs.append((x, 2.0 / ((1.0 - x * x) * dp * dp)))
    return tuple(pairs)


@lru_cache(maxsize=None)
def angle_nodes(levels: int = 24, order: int = 8) -> tuple[tuple[float, float], ...]:
    """Return (theta, weight) on (0, pi) with weights summing to 1 (mean over theta).

    Intervals [pi 2^-(k+1), pi 2^-k] for k < levels, plus [0, pi 2^-levels],
    each with `order` Gauss-Legendre nodes, resolve any scale near theta = 0.
    """
    edges = [0.0] + [math.pi * 2.0 ** (-k) for k in range(levels, -1, -1)]
    nodes = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        half = 0.5 * (hi - lo)
        mid = 0.5 * (hi + lo)
        for x, w in gauss_legendre(order):
            nodes.append((mid + half * x, w * half / math.pi))
    return tuple(nodes)


def lattice_lambda(theta: float) -> float:
    """Return 2 - 2 cos(theta) = 4 sin^2(theta/2), the 1D nearest-neighbour factor.

    The sine form keeps full precision for tiny theta, where 2 - 2 cos underflows to 0.
    """
    return 4.0 * math.sin(0.5 * theta) ** 2


@lru_cache(maxsize=None)
def _in_plane(levels: int, order: int) -> tuple[tuple[float, float], ...]:
    """Return (Lambda, weight) over the square Brillouin quarter-zone."""
    nodes = angle_nodes(levels, order)
    return tuple(
        (lattice_lambda(tx) + lattice_lambda(ty), wx * wy)
        for tx, wx in nodes
        for ty, wy in nodes
    )


# ---------------------------------------------------------------------------
# Single oscillator, in k_B, x = hbar omega / (k_B T)
# ---------------------------------------------------------------------------

def oscillator_entropy(x: float) -> float:
    """Return S/k_B of one quantum oscillator: x/(e^x - 1) - ln(1 - e^-x)."""
    x = _positive(x, "x")
    if x > 700.0:
        return 0.0
    return x / math.expm1(x) - math.log(-math.expm1(-x))


def oscillator_heat_capacity(x: float) -> float:
    """Return C/k_B of one quantum oscillator: x^2 e^x / (e^x - 1)^2."""
    x = _positive(x, "x")
    if x > 700.0:
        return 0.0
    half = 0.5 * x
    return (half / math.sinh(half)) ** 2


def reduced_temperature(temperature_k: float, debye_k: float) -> float:
    """Return t = k_B T / (hbar omega_0) with omega_0 matched to the Debye sound speed."""
    return DEBYE_TO_LATTICE * _positive(temperature_k, "temperature_k") / _positive(debye_k, "debye_k")


# ---------------------------------------------------------------------------
# Plane-averaged functions and the exact surface terms
# ---------------------------------------------------------------------------

def plane_average(func: Callable[[float], float], t: float, lambda_z: float,
                  levels: int = 24, order: int = 8) -> float:
    """Return F(theta_z): mean over (theta_x, theta_y) of func(hbar omega/k_B T)."""
    t = _positive(t, "t")
    total = 0.0
    for big_lambda, w in _in_plane(levels, order):
        total += w * func(math.sqrt(big_lambda + lambda_z) / t)
    return total


def bulk_per_site(func: Callable[[float], float], t: float, levels: int = 24, order: int = 8,
                  z_levels: int = 6, z_order: int = 6) -> float:
    """Return the bulk value per site of one component: mean over theta_z of F(theta_z)."""
    return sum(
        w * plane_average(func, t, lattice_lambda(tz), levels, order)
        for tz, w in angle_nodes(z_levels, z_order)
    )


def _surface(func: Callable[[float], float], t: float, boundary: str,
             levels: int, order: int) -> float:
    boundary = _boundary(boundary)
    at_zero = plane_average(func, t, 0.0, levels, order)
    at_pi = plane_average(func, t, 4.0, levels, order)
    if boundary == "free":
        per_component = 0.25 * (at_zero - at_pi)
    else:
        bulk = bulk_per_site(func, t, min(levels, 10), min(order, 6))
        per_component = 0.5 * bulk - 0.25 * (at_zero + at_pi)
    return COMPONENTS * per_component


def surface_entropy_per_site(t: float, boundary: str = "free", levels: int = 24, order: int = 8) -> float:
    """Return the exact surface entropy per surface atom (k_B) at reduced temperature t."""
    return _surface(oscillator_entropy, t, boundary, levels, order)


def surface_heat_capacity_per_site(t: float, boundary: str = "free", levels: int = 24, order: int = 8) -> float:
    """Return the exact surface heat capacity per surface atom (k_B) at reduced temperature t."""
    return _surface(oscillator_heat_capacity, t, boundary, levels, order)


def classical_surface_entropy_per_site(boundary: str = "free", levels: int = 24, order: int = 8) -> float:
    """Return the t -> infinity limit of the surface entropy per surface atom (k_B).

    Classically S = 1 + ln(t) - ln(omega/omega_0) per mode; the t-dependent parts
    cancel in both surface formulas, leaving only -1/2 ln(Lambda + lambda_z).
    """
    boundary = _boundary(boundary)
    plane = _in_plane(levels, order)

    def f(lambda_z: float) -> float:
        return sum(w * -0.5 * math.log(big + lambda_z) for big, w in plane)

    if boundary == "free":
        return COMPONENTS * 0.25 * (f(0.0) - f(4.0))
    small = _in_plane(min(levels, 10), min(order, 6))
    bulk = sum(
        wz * sum(w * -0.5 * math.log(big + lattice_lambda(tz)) for big, w in small)
        for tz, wz in angle_nodes(6, 6)
    )
    return COMPONENTS * (0.5 * bulk - 0.25 * (f(0.0) + f(4.0)))


def low_temperature_surface_entropy(t: float, boundary: str = "free") -> float:
    """Return the leading low-t term, +/- (9 zeta(3) / 8 pi) t^2 (Weyl, Neumann/Dirichlet)."""
    sign = 1.0 if _boundary(boundary) == "free" else -1.0
    return sign * LOW_T_FREE_COEFFICIENT * _positive(t, "t") ** 2


def peak_surface_heat_capacity(boundary: str = "free", t_low: float = 0.01, t_high: float = 10.0,
                               points: int = 41) -> tuple[float, float]:
    """Return (t_peak, c_peak) of |surface heat capacity| on a log grid."""
    best = (t_low, 0.0)
    for i in range(points):
        t = t_low * (t_high / t_low) ** (i / (points - 1))
        c = abs(surface_heat_capacity_per_site(t, boundary, levels=16, order=6))
        if c > best[1]:
            best = (t, c)
    return best


# ---------------------------------------------------------------------------
# Direct finite-slab sums, used to check the exact surface formulas
# ---------------------------------------------------------------------------

def slab_eigen_angles(layers: int, boundary: str = "free") -> list[float]:
    """Return the z eigen-angles of a chain of `layers` sites with the given faces."""
    if layers < 1:
        raise ValueError("layers must be at least 1")
    if _boundary(boundary) == "free":
        return [math.pi * k / layers for k in range(layers)]
    return [math.pi * k / (layers + 1) for k in range(1, layers + 1)]


def slab_value_per_area(func: Callable[[float], float], t: float, layers: int, boundary: str = "free",
                        levels: int = 12, order: int = 6) -> float:
    """Return the slab total per in-plane site for one component, by direct summation.

    The theta_z = 0 mode of a free slab has omega = 0 at Lambda = 0, which the
    in-plane nodes never hit, so every term is finite.
    """
    return sum(plane_average(func, t, lattice_lambda(tz), levels, order)
               for tz in slab_eigen_angles(layers, boundary))


# ---------------------------------------------------------------------------
# Comparison with the E3 threshold, and the electronic surface term
# ---------------------------------------------------------------------------

def temperature_for_surface_entropy(target_per_site: float, boundary: str = "free",
                                    t_low: float = 1e-3, t_high: float = 1e3) -> float | None:
    """Return the reduced t where the surface entropy per site reaches `target_per_site` (k_B).

    Returns None when the target exceeds the classical (t -> infinity) limit, which
    is the largest value this surface entropy ever takes (it rises monotonically).
    """
    target = _positive(target_per_site, "target_per_site")
    if _boundary(boundary) == "clamped" or target >= classical_surface_entropy_per_site(boundary, 16, 6):
        return None
    lo, hi = t_low, t_high
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        if surface_entropy_per_site(mid, boundary, 16, 6) < target:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def fermi_wavevector(electron_density_per_m3: float) -> float:
    """Return the free-electron k_F = (3 pi^2 n_e)^(1/3), in m^-1."""
    return (3.0 * math.pi**2 * _positive(electron_density_per_m3, "electron_density_per_m3")) ** (1.0 / 3.0)


def electron_surface_dos_fraction(area_over_volume_per_m: float, fermi_wavevector_per_m: float,
                                  boundary: str = "clamped") -> float:
    """Return the relative surface change of the free-electron density of states at E_F.

    Two-term Weyl law for the Laplacian: dN/dk = V k^2/pi^2 -/+ A k/(4 pi), so the
    fraction is -/+ (pi/4) (A/V)/k_F. A hard wall (electrons confined, "clamped")
    gives the minus sign. The electronic heat capacity scales with this density of
    states, so the same fraction applies to it at leading order.
    """
    sign = -1.0 if _boundary(boundary) == "clamped" else 1.0
    return sign * 0.25 * math.pi * _positive(area_over_volume_per_m, "area_over_volume_per_m") \
        / _positive(fermi_wavevector_per_m, "fermi_wavevector_per_m")
