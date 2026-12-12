import math
import unittest

from e3_core import prediction_p2 as p2
from e3_core import prediction_p3 as p3
from e3_core import scales

AVOGADRO = 6.02214076e23
PD = {"gamma": 9.42e-3, "debye_k": 274.0}
PD_DENSITY = 12020.0 / 106.42e-3 * AVOGADRO
PD_SPACING = scales.mean_atomic_spacing(PD_DENSITY)


def pd_sample(diameter_m):
    return dict(PD, spacing_m=PD_SPACING, area_over_volume_per_m=p3.area_over_volume_sphere(diameter_m))


class DebyeTests(unittest.TestCase):
    def test_low_temperature_matches_registered_t3_law(self):
        for t in (0.5, 2.0, 5.0):
            self.assertAlmostEqual(p3.debye_entropy_per_atom(t, 300.0) / p2.phonon_entropy_per_atom(t, 300.0), 1.0, places=9)
            self.assertAlmostEqual(p3.debye_heat_capacity_per_atom(t, 300.0) / p2.phonon_heat_capacity_per_atom(t, 300.0), 1.0, places=9)

    def test_high_temperature_limits(self):
        self.assertAlmostEqual(p3.debye_heat_capacity_per_atom(3000.0, 300.0), 3.0, delta=2e-3)
        self.assertAlmostEqual(p3.debye_entropy_per_atom(3000.0, 300.0), 3.0 * (4.0 / 3.0 + math.log(10.0)), delta=2e-3)

    def test_heat_capacity_is_t_ds_dt(self):
        t, h = 40.0, 1e-4
        ds = (p3.debye_entropy_per_atom(t * (1 + h), 274.0) - p3.debye_entropy_per_atom(t * (1 - h), 274.0)) / (2 * h)
        self.assertAlmostEqual(ds, p3.debye_heat_capacity_per_atom(t, 274.0), delta=1e-6)

    def test_entropy_from_table_matches_model(self):
        temps = [0.5 + 0.5 * i for i in range(200)]
        molar = [p3.bulk_heat_capacity_per_atom(t, **PD) * p3.GAS_CONSTANT_J_PER_MOL_K for t in temps]
        got = p3.active_entropy_from_table(60.0, temps, molar, PD["gamma"])
        self.assertAlmostEqual(got / p3.active_entropy_per_atom(60.0, **PD), 1.0, delta=1e-3)
        with self.assertRaises(ValueError):
            p3.active_entropy_from_table(200.0, temps, molar, PD["gamma"])

    def test_entropy_from_table_extrapolates_below_first_point(self):
        temps = [4.0 + 0.25 * i for i in range(10)]
        molar = [p3.bulk_heat_capacity_per_atom(t, **PD) * p3.GAS_CONSTANT_J_PER_MOL_K for t in temps]
        got = p3.active_entropy_from_table(4.0, temps, molar, PD["gamma"])
        self.assertAlmostEqual(got / p3.active_entropy_per_atom(4.0, **PD), 1.0, delta=1e-6)


class GeometryTests(unittest.TestCase):
    def test_sauter_diameter(self):
        self.assertAlmostEqual(p3.sauter_diameter([10e-9], [5]), 10e-9, places=20)
        self.assertAlmostEqual(p3.sauter_diameter([1.0, 2.0], [1, 1]), 9.0 / 5.0, places=12)
        self.assertAlmostEqual(p3.area_over_volume_sphere(6.0), 1.0, places=12)

    def test_kubo_spacing(self):
        cu_density = 8960.0 / 63.546e-3 * AVOGADRO
        self.assertAlmostEqual(p3.kubo_spacing_k(5e-9, cu_density, 0.695e-3), 7.1, delta=0.1)
        self.assertAlmostEqual(p3.kubo_spacing_k(5e-9, cu_density, 0.695e-3) / p3.kubo_spacing_k(10e-9, cu_density, 0.695e-3), 8.0, places=9)
        self.assertFalse(p3.window_starts_above_kubo(20.0, 5e-9, cu_density, 0.695e-3))
        self.assertTrue(p3.window_starts_above_kubo(22.0, 5e-9, cu_density, 0.695e-3))


class PredictionTests(unittest.TestCase):
    def test_crossing_meets_threshold(self):
        s = pd_sample(10e-9)
        th = p3.lattice_threshold_per_atom(s["spacing_m"], s["area_over_volume_per_m"])
        for f in (0.25, 1.0, 4.0):
            t = p3.predicted_crossing_temperature(th, PD["gamma"], PD["debye_k"], f)
            self.assertAlmostEqual(p3.active_entropy_per_atom(t, **PD) / (f * th), 1.0, places=9)
        low, mid, high = p3.predicted_band(th, PD["gamma"], PD["debye_k"])
        self.assertTrue(low < mid < high)

    def test_crossing_from_table_matches_model(self):
        s = pd_sample(10e-9)
        th = p3.lattice_threshold_per_atom(s["spacing_m"], s["area_over_volume_per_m"])
        temps = [2.0 + 0.5 * i for i in range(240)]
        molar = [p3.bulk_heat_capacity_per_atom(t, **PD) * p3.GAS_CONSTANT_J_PER_MOL_K for t in temps]
        got = p3.predicted_crossing_from_table(th, temps, molar, PD["gamma"], 1.0)
        want = p3.predicted_crossing_temperature(th, PD["gamma"], PD["debye_k"], 1.0)
        self.assertAlmostEqual(got / want, 1.0, delta=1e-3)

    def test_discrimination_rule(self):
        small, large = pd_sample(5e-9), pd_sample(20e-9)
        t = 15.0
        bulk = p3.bulk_heat_capacity_per_atom(t, **PD)
        frac = p3.known_allowance_fraction(t, bulk, PD["debye_k"], large["spacing_m"], large["area_over_volume_per_m"])
        known = p3.known_surface_heat_capacity_per_atom(t, PD["debye_k"], large["spacing_m"], large["area_over_volume_per_m"])
        self.assertAlmostEqual(frac, 2.0 * known / bulk, places=12)
        self.assertTrue(p3.discriminates(t, bulk, PD["debye_k"], large["spacing_m"], large["area_over_volume_per_m"]))
        self.assertFalse(p3.discriminates(t, bulk, PD["debye_k"], small["spacing_m"], small["area_over_volume_per_m"]))

    def test_partner_relation_is_prefactor_free(self):
        s1, s2 = pd_sample(5e-9), pd_sample(20e-9)
        th1 = p3.lattice_threshold_per_atom(s1["spacing_m"], s1["area_over_volume_per_m"])
        th2 = p3.lattice_threshold_per_atom(s2["spacing_m"], s2["area_over_volume_per_m"])
        for f in (0.4, 2.5):
            t1 = p3.predicted_crossing_temperature(th1, PD["gamma"], PD["debye_k"], f)
            t2 = p3.predicted_crossing_temperature(th2, PD["gamma"], PD["debye_k"], f)
            self.assertAlmostEqual(p3.partner_crossing_temperature(t1, s1, s2) / t2, 1.0, places=8)

    def test_surface_fraction_and_known_entropy_scale(self):
        self.assertAlmostEqual(p3.surface_atom_fraction(0.25e-9, 0.6e9), 0.15, places=12)
        self.assertLess(p3.known_surface_entropy_per_surface_atom(30.0, 274.0), 0.25)


class BaselineAndObservableTests(unittest.TestCase):
    def setUp(self):
        self.s = pd_sample(10e-9)
        self.bulk = lambda t: p3.bulk_heat_capacity_per_atom(t, **PD)
        self.base = p3.registered_baseline(self.bulk, PD["debye_k"], self.s["spacing_m"], self.s["area_over_volume_per_m"])
        self.temps = [4.0 + 2.0 * i for i in range(20)]

    def test_baseline_is_bulk_plus_twice_known_surface(self):
        t = 20.0
        known = p3.known_surface_heat_capacity_per_atom(t, PD["debye_k"], self.s["spacing_m"], self.s["area_over_volume_per_m"])
        self.assertAlmostEqual(self.base(t), self.bulk(t) + 2.0 * known, places=12)
        bulk_only = p3.registered_baseline(self.bulk, PD["debye_k"], self.s["spacing_m"], self.s["area_over_volume_per_m"], 0.0)
        self.assertAlmostEqual(bulk_only(t), self.bulk(t), places=12)
        with self.assertRaises(ValueError):
            p3.registered_baseline(self.bulk, PD["debye_k"], 1e-10, 1e9, -1.0)

    def test_known_surface_physics_alone_gives_no_departure(self):
        known = [self.bulk(t) + 1.5 * p3.known_surface_heat_capacity_per_atom(
            t, PD["debye_k"], self.s["spacing_m"], self.s["area_over_volume_per_m"]) for t in self.temps]
        self.assertIsNone(p3.departure_temperature(self.temps, known, [0.01] * len(self.temps), self.base))

    def test_e3_like_excess_departs_at_the_last_point_below_t_star(self):
        data = [self.base(t) * (1.8 if t < 25.0 else 1.0) for t in self.temps]
        self.assertEqual(p3.departure_temperature(self.temps, data, [0.02] * len(self.temps), self.base), 24.0)

    def test_excess_per_surface_atom_equal_for_a_pure_surface_term(self):
        values = []
        for d in (5e-9, 20e-9):
            s = pd_sample(d)
            frac = p3.surface_atom_fraction(s["spacing_m"], s["area_over_volume_per_m"])
            measured = self.bulk(15.0) + 0.05 * frac
            values.append(p3.excess_per_surface_atom(15.0, measured, self.bulk, s["spacing_m"], s["area_over_volume_per_m"]))
        self.assertAlmostEqual(values[0], values[1], places=12)
        self.assertAlmostEqual(values[0], 0.05, places=12)


if __name__ == "__main__":
    unittest.main()
