"""Locality: what a local surface mechanism can do, and how E3's crossing scales.

Background (see docs/LOCALITY_PROOF.md). For a Hamiltonian with short-range
interactions, away from phase transitions, and with every equilibrium
correlation length much shorter than the sample, the heat capacity splits into
size-independent densities:

    C = N c_bulk(T) + N_s c_surface(T) + (edge and corner terms) + O(exp(-L/xi))

So any local surface mechanism adds an excess per surface atom that is the same
function of T for every sample size: its onset temperature does not move with
size (scaling exponent 0). E3 instead places its crossing where the bulk active
entropy per atom equals f N_s/N, which moves with A/V. This module computes:

- the local scaling exponent d ln T*/d ln L of E3's crossing (L a sample length,
  A/V proportional to 1/L), from the frozen P1, P2 and P3 prediction code;
- the equilibrium length scales of known physics at T*, to compare with the
  smallest sample dimension (the condition under which additivity holds);
- the temperature scales of known finite-size effects, which move as 1/L or
  1/L^3, not as E3 does.

No measured heat-capacity data are used. Standard library only, plus e3_core.
"""

from __future__ import annotations

import math
from typing import Callable

from e3_core import constants as k

HBAR = k.REDUCED_PLANCK_CONSTANT_J_S
K_B = k.BOLTZMANN_CONSTANT_J_PER_K
BCS_COHERENCE_PREFACTOR = 0.18          # xi_0 = 0.18 hbar v_F / (k_B T_c)
WIEN_PHONON_PEAK = 2.821439372122079     # x where x^3/(e^x - 1) peaks: dominant phonon energy / k_B T


def _positive(value: float, name: str) -> float:
    if not (value > 0.0 and math.isfinite(value)):
        raise ValueError(f"{name} must be positive and finite, got {value!r}")
    return value


def scaling_exponent(crossing: Callable[[float], float], length_m: float, step: float = 1.0e-3) -> float:
    """d ln T*/d ln L at length L, by a central difference in ln L.

    `crossing(L)` returns the predicted crossing temperature for a sample whose
    lengths are all scaled by L (so A/V is proportional to 1/L).
    """
    _positive(length_m, "length_m")
    up, down = length_m * math.exp(step), length_m * math.exp(-step)
    return (math.log(crossing(up)) - math.log(crossing(down))) / (2.0 * step)


def debye_sound_speed(debye_k: float, atom_density_per_m3: float) -> float:
    """Mean Debye sound speed v_D = k_B Theta_D / (hbar (6 pi^2 n)^(1/3))."""
    _positive(debye_k, "debye_k")
    _positive(atom_density_per_m3, "atom_density_per_m3")
    return K_B * debye_k / (HBAR * (6.0 * math.pi**2 * atom_density_per_m3) ** (1.0 / 3.0))


def dominant_phonon_wavelength(temperature_k: float, sound_speed_m_s: float) -> float:
    """Wavelength of the phonons that carry most of the heat: h v / (2.82 k_B T)."""
    _positive(temperature_k, "temperature_k")
    _positive(sound_speed_m_s, "sound_speed_m_s")
    return 2.0 * math.pi * HBAR * sound_speed_m_s / (WIEN_PHONON_PEAK * K_B * temperature_k)


def electron_thermal_length(temperature_k: float, fermi_velocity_m_s: float) -> float:
    """Normal-metal thermal length hbar v_F / (2 pi k_B T); shell effects decay on this scale."""
    _positive(temperature_k, "temperature_k")
    _positive(fermi_velocity_m_s, "fermi_velocity_m_s")
    return HBAR * fermi_velocity_m_s / (2.0 * math.pi * K_B * temperature_k)


def bcs_coherence_length(fermi_velocity_m_s: float, tc_k: float) -> float:
    """BCS coherence length xi_0 = 0.18 hbar v_F / (k_B T_c)."""
    _positive(fermi_velocity_m_s, "fermi_velocity_m_s")
    _positive(tc_k, "tc_k")
    return BCS_COHERENCE_PREFACTOR * HBAR * fermi_velocity_m_s / (K_B * tc_k)


def gapped_finite_size_factor(length_m: float, correlation_length_m: float) -> float:
    """exp(-L/xi): size of non-additive corrections in a gapped (short-correlated) state."""
    _positive(length_m, "length_m")
    _positive(correlation_length_m, "correlation_length_m")
    return math.exp(-length_m / correlation_length_m)


def lowest_mode_temperature(length_m: float, sound_speed_m_s: float) -> float:
    """Temperature scale of the lowest standing sound wave across L: pi hbar v / (k_B L).

    Known finite-size phonon effects (spectrum cut-off, mode discreteness) set in
    near this temperature, which moves as 1/L.
    """
    _positive(length_m, "length_m")
    _positive(sound_speed_m_s, "sound_speed_m_s")
    return math.pi * HBAR * sound_speed_m_s / (K_B * length_m)


def electron_orbit_temperature(length_m: float, fermi_velocity_m_s: float) -> float:
    """Temperature below which shell (periodic-orbit) effects survive: hbar v_F / (2 pi k_B L).

    Equal to the temperature at which the electron thermal length reaches L;
    it moves as 1/L.
    """
    _positive(length_m, "length_m")
    _positive(fermi_velocity_m_s, "fermi_velocity_m_s")
    return HBAR * fermi_velocity_m_s / (2.0 * math.pi * K_B * length_m)


# Scaling exponents d ln T / d ln L of known temperature scales, for comparison.
KNOWN_EXPONENTS = {
    "local surface mechanism (any)": 0.0,
    "lowest sound mode, shell effects": -1.0,
    "Kubo level spacing": -3.0,
}
