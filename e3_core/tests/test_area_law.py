import math
import unittest

from e3_core import area_law as al


class QuadratureTests(unittest.TestCase):
    def test_gauss_legendre_exact_for_polynomials(self):
        nodes = al.gauss_legendre(6)
        self.assertAlmostEqual(sum(w for _, w in nodes), 2.0, places=13)
        self.assertAlmostEqual(sum(w * x**10 for x, w in nodes), 2.0 / 11.0, places=13)

    def test_angle_nodes_average(self):
        nodes = al.angle_nodes()
        self.assertAlmostEqual(sum(w for _, w in nodes), 1.0, places=13)
        self.assertAlmostEqual(sum(w * al.lattice_lambda(t) for t, w in nodes), 2.0, places=12)

    def test_lattice_lambda_keeps_precision_at_small_angle(self):
        self.assertAlmostEqual(al.lattice_lambda(1e-9) / 1e-18, 1.0, places=9)


class OscillatorTests(unittest.TestCase):
    def test_classical_limits(self):
        x = 1e-4
        self.assertAlmostEqual(al.oscillator_entropy(x), 1.0 - math.log(x), places=6)
        self.assertAlmostEqual(al.oscillator_heat_capacity(x), 1.0, places=8)

    def test_frozen_limit(self):
        self.assertLess(al.oscillator_entropy(50.0), 1e-19)
        self.assertLess(al.oscillator_heat_capacity(50.0), 1e-18)


class SurfaceTermTests(unittest.TestCase):
    def _slab_surface(self, func, t, boundary, l1, l2):
        s1 = al.slab_value_per_area(func, t, l1, boundary)
        s2 = al.slab_value_per_area(func, t, l2, boundary)
        bulk = (s2 - s1) / (l2 - l1)
        return al.COMPONENTS * 0.5 * (s1 - l1 * bulk)

    def test_heat_capacity_formula_equals_direct_slab_sum(self):
        for boundary in al.BOUNDARIES:
            direct = self._slab_surface(al.oscillator_heat_capacity, 0.5, boundary, 20, 30)
            exact = al.surface_heat_capacity_per_site(0.5, boundary, levels=12, order=6)
            self.assertAlmostEqual(direct, exact, delta=1e-9)

    def test_entropy_formula_converges_to_direct_slab_sum(self):
        exact = al.surface_entropy_per_site(0.5, "free", levels=12, order=6)
        gaps = [abs(self._slab_surface(al.oscillator_entropy, 0.5, "free", n, 3 * n // 2) - exact) for n in (10, 20)]
        self.assertLess(gaps[1], 1e-3)
        self.assertLess(gaps[1], 0.5 * gaps[0])

    def test_low_temperature_matches_weyl_term_with_opposite_signs(self):
        t = 0.01
        free = al.surface_entropy_per_site(t, "free")
        self.assertAlmostEqual(free / al.low_temperature_surface_entropy(t, "free"), 1.0, delta=1e-3)
        clamped = al.surface_entropy_per_site(t, "clamped")
        self.assertLess(clamped, 0.0)
        self.assertAlmostEqual(clamped / al.low_temperature_surface_entropy(t, "clamped"), 1.0, delta=0.03)

    def test_low_temperature_heat_capacity_is_twice_entropy(self):
        t = 0.01
        self.assertAlmostEqual(al.surface_heat_capacity_per_site(t) / (2.0 * al.LOW_T_FREE_COEFFICIENT * t**2),
                               1.0, delta=2e-3)

    def test_heat_capacity_is_t_ds_dt(self):
        t, h = 0.5, 1e-4
        ds = (al.surface_entropy_per_site(t * (1 + h)) - al.surface_entropy_per_site(t * (1 - h))) / (2 * h)
        self.assertAlmostEqual(ds, al.surface_heat_capacity_per_site(t), delta=1e-6)

    def test_classical_limit_is_largest_and_order_one_third(self):
        classical = al.classical_surface_entropy_per_site("free")
        self.assertAlmostEqual(classical, 0.3298, delta=5e-4)
        self.assertAlmostEqual(al.surface_entropy_per_site(30.0), classical, delta=1e-3)
        self.assertLess(al.classical_surface_entropy_per_site("clamped"), 0.0)

    def test_surface_heat_capacity_peak_below_one_fifth(self):
        t_peak, c_peak = al.peak_surface_heat_capacity("free")
        self.assertLess(c_peak, 0.2)
        self.assertTrue(0.3 < t_peak < 1.5)

    def test_temperature_for_surface_entropy(self):
        t = al.temperature_for_surface_entropy(0.25)
        self.assertAlmostEqual(al.surface_entropy_per_site(t, "free", 16, 6), 0.25, delta=1e-6)
        self.assertIsNone(al.temperature_for_surface_entropy(0.5))
        self.assertIsNone(al.temperature_for_surface_entropy(0.1, "clamped"))


class ElectronTests(unittest.TestCase):
    def test_fermi_wavevector_aluminium(self):
        n_atoms = 2700.0 / 26.9815e-3 * 6.02214076e23
        self.assertAlmostEqual(al.fermi_wavevector(3 * n_atoms) / 1.75e10, 1.0, delta=0.01)

    def test_electron_surface_fraction_sign_and_scale(self):
        self.assertAlmostEqual(al.electron_surface_dos_fraction(4.0 / math.pi, 1.0), -1.0, places=12)
        self.assertGreater(al.electron_surface_dos_fraction(1.0, 1.0, "free"), 0.0)


if __name__ == "__main__":
    unittest.main()
