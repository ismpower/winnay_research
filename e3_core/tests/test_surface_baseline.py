"""Tests for e3_core.surface_baseline (known-physics surface competitor)."""

import math
import unittest

from e3_core import constants as k
from e3_core import prediction_p2 as p2
from e3_core import surface_baseline as sb

KB = k.BOLTZMANN_CONSTANT_J_PER_K
HBAR = k.REDUCED_PLANCK_CONSTANT_J_S


class ElasticCountingTests(unittest.TestCase):
    def test_rayleigh_root_matches_classical_value(self):
        # Poisson ratio 1/4 gives c_R/c_t = sqrt(2 - 2/sqrt(3)) (Rayleigh); this pins the alpha convention.
        alpha = sb.alpha_from_poisson_ratio(0.25)
        self.assertAlmostEqual(alpha, 1.0 / 3.0, places=12)
        self.assertAlmostEqual(sb.rayleigh_speed_ratio(alpha), math.sqrt(2 - 2 / math.sqrt(3)), places=9)

    def test_shape_factor_matches_lame_form(self):
        # Paper's equivalent form: (3 l^2 + 9 l m + 8 m^2)/((l + m)(l + 2m)), alpha = m/(l + 2m).
        for lam, mu in ((1.0, 1.0), (2.5, 0.7), (0.1, 3.0)):
            alpha = mu / (lam + 2 * mu)
            lame = (3 * lam**2 + 9 * lam * mu + 8 * mu**2) / ((lam + mu) * (lam + 2 * mu))
            self.assertAlmostEqual(sb.surface_shape_factor(alpha), lame, places=12)

    def test_surface_coefficient_has_units_of_one_over_speed_squared(self):
        # b A w^2 must be a pure number: doubling all speeds divides b by 4.
        self.assertAlmostEqual(sb.surface_mode_coefficient(2000.0, 0.3) / sb.surface_mode_coefficient(4000.0, 0.3), 4.0, places=12)

    def test_unstable_alpha_rejected(self):
        with self.assertRaises(ValueError):
            sb.surface_shape_factor(0.8)


class PhononHeatCapacityTests(unittest.TestCase):
    def test_bose_integral_is_six_zeta3(self):
        numeric, exact = sb.phonon_integral_check()
        self.assertAlmostEqual(numeric / exact, 1.0, places=10)

    def test_bulk_term_equals_debye_law(self):
        # Same solid two ways: elastic mode count vs (12 pi^4/5) N k_B (T/Theta)^3.
        n, theta, alpha, t, volume = 6.03e28, 427.7, 0.22, 0.3, 1.0e-6
        c_t = sb.transverse_speed_from_debye(theta, n, alpha)
        elastic = sb.bulk_phonon_heat_capacity(t, volume, c_t, alpha)
        debye = n * volume * KB * p2.DEBYE_HEAT_CAPACITY_COEFFICIENT * (t / theta) ** 3
        self.assertAlmostEqual(elastic / debye, 1.0, places=10)

    def test_ratio_equals_ratio_of_heat_capacities(self):
        t, c_t, alpha, area, volume = 0.4, 3100.0, 0.25, 2.0e-4, 2.5e-9
        direct = sb.surface_phonon_heat_capacity(t, area, c_t, alpha) / sb.bulk_phonon_heat_capacity(t, volume, c_t, alpha)
        self.assertAlmostEqual(sb.surface_to_bulk_phonon_ratio(t, area / volume, c_t, alpha) / direct, 1.0, places=10)

    def test_surface_ratio_scales_as_area_over_volume_over_temperature(self):
        r = sb.surface_to_bulk_phonon_ratio(0.5, 1000.0, 3000.0, 0.3)
        self.assertAlmostEqual(sb.surface_to_bulk_phonon_ratio(0.5, 2000.0, 3000.0, 0.3) / r, 2.0, places=12)
        self.assertAlmostEqual(sb.surface_to_bulk_phonon_ratio(0.25, 1000.0, 3000.0, 0.3) / r, 2.0, places=12)

    def test_surface_heat_capacity_is_t_squared(self):
        c1 = sb.surface_phonon_heat_capacity(0.2, 1e-4, 3000.0, 0.3)
        c2 = sb.surface_phonon_heat_capacity(0.4, 1e-4, 3000.0, 0.3)
        self.assertAlmostEqual(c2 / c1, 4.0, places=12)


class OtherSurfaceTermTests(unittest.TestCase):
    def test_schottky_peak(self):
        # Two-level Schottky maximum: 0.43922 k_B near x = 2.3994.
        delta = 2.3994 * KB * 1.0
        self.assertAlmostEqual(sb.schottky_heat_capacity_per_spin(delta, 1.0) / KB, 0.43922, places=4)

    def test_schottky_high_t_limit(self):
        delta, t = 1e-3 * KB, 1.0
        self.assertAlmostEqual(sb.schottky_heat_capacity_per_spin(delta, t) / (KB * (1e-3 / 2) ** 2), 1.0, places=5)

    def test_tls_linear_in_t_and_area(self):
        c = sb.tls_oxide_heat_capacity(0.5, 1e-4, 4e-9, 1e45)
        self.assertAlmostEqual(sb.tls_oxide_heat_capacity(1.0, 2e-4, 4e-9, 1e45) / c, 4.0, places=12)

    def test_spin_capacity_fraction(self):
        # sigma_s a^2 ln 2 for sigma_s = 1/a^2 is ln 2.
        a = 2.5e-10
        self.assertAlmostEqual(sb.surface_spin_capacity_fraction(1 / a**2, a), math.log(2), places=12)

    def test_interaction_bound_capped_at_schottky_maximum(self):
        low_t = sb.surface_spin_interaction_bound(0.01, 1e-4, 5e17, 0.1)
        self.assertAlmostEqual(low_t / (5e17 * 1e-4 * KB), sb.SCHOTTKY_MAX_PER_KB, places=12)
        # and the cap is the true two-level maximum
        best = max(sb.schottky_heat_capacity_per_spin(x / 1000 * KB, 1.0) for x in range(1, 10000)) / KB
        self.assertAlmostEqual(best, sb.SCHOTTKY_MAX_PER_KB, places=4)


if __name__ == "__main__":
    unittest.main()
