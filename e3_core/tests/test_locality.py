"""Tests for e3_core.locality and the locality table (no measured data)."""

import json
import math
import subprocess
import sys
import unittest
from pathlib import Path

from e3_core import area_law as al
from e3_core import constants as k
from e3_core import locality as loc
from e3_core import prediction_p2 as p2
from e3_core import scales

ROOT = Path(__file__).resolve().parents[2]


class ScalingExponent(unittest.TestCase):
    def test_power_law_exponent_recovered(self):
        for power in (-3.0, -1.0, -1.0 / 3.0, 0.0, 0.5):
            got = loc.scaling_exponent(lambda length, p=power: 2.0 * length**p, 3e-3)
            self.assertAlmostEqual(got, power, places=7)

    def test_p2_crossing_scales_as_minus_one_third(self):
        n = 2330.0 / 28.086e-3 * k.AVOGADRO_CONSTANT_PER_MOL
        a = scales.mean_atomic_spacing(n)

        def crossing(length):
            return p2.predicted_crossing_temperature(p2.lattice_threshold_per_atom(a, 6.0 / length), 645.0, 1.0)

        for edge in (1e-3, 1e-2, 5e-2):
            self.assertAlmostEqual(loc.scaling_exponent(crossing, edge), -1.0 / 3.0, places=6)

    def test_rejects_bad_length(self):
        with self.assertRaises(ValueError):
            loc.scaling_exponent(lambda x: x, 0.0)


class LengthScales(unittest.TestCase):
    def test_debye_speed_round_trip(self):
        n = 6.0e28
        v = loc.debye_sound_speed(400.0, n)
        self.assertAlmostEqual(p2.debye_temperature_from_sound_velocities(n, v, v) / 400.0, 1.0, places=9)

    def test_wien_constant_is_peak_of_phonon_energy_spectrum(self):
        def g(x):
            return x**3 / math.expm1(x)
        x0, h = loc.WIEN_PHONON_PEAK, 1e-5
        self.assertAlmostEqual((g(x0 + h) - g(x0 - h)) / (2 * h), 0.0, places=8)

    def test_wavelengths_scale_as_inverse_temperature(self):
        self.assertAlmostEqual(loc.dominant_phonon_wavelength(0.5, 3e3) / loc.dominant_phonon_wavelength(1.0, 3e3), 2.0)
        self.assertAlmostEqual(loc.electron_thermal_length(0.5, 1e6) / loc.electron_thermal_length(1.0, 1e6), 2.0)

    def test_orbit_temperature_is_where_thermal_length_reaches_size(self):
        length, vf = 30e-9, 1.4e6
        t = loc.electron_orbit_temperature(length, vf)
        self.assertAlmostEqual(loc.electron_thermal_length(t, vf) / length, 1.0, places=12)

    def test_bcs_coherence_length_of_aluminium_is_micrometres(self):
        xi = loc.bcs_coherence_length(2.03e6, 1.163)
        self.assertTrue(1e-6 < xi < 3e-6)

    def test_lowest_mode_moves_as_inverse_size(self):
        exponent = loc.scaling_exponent(lambda length: loc.lowest_mode_temperature(length, 3e3), 1e-3)
        self.assertAlmostEqual(exponent, -1.0, places=9)

    def test_gapped_factor(self):
        self.assertAlmostEqual(loc.gapped_finite_size_factor(10.0, 1.0), math.exp(-10.0))
        with self.assertRaises(ValueError):
            loc.gapped_finite_size_factor(-1.0, 1.0)


class LocalExcessIsSizeIndependent(unittest.TestCase):
    """The harmonic slab: the excess per surface site is one function of T for every thickness."""

    def excess_per_surface_site(self, t, layers):
        slab = al.slab_value_per_area(al.oscillator_heat_capacity, t, layers, "free")
        bulk = al.bulk_per_site(al.oscillator_heat_capacity, t)
        return al.COMPONENTS * (slab - layers * bulk) / 2.0

    def test_same_function_of_temperature_for_every_thickness(self):
        for t in (0.1, 0.2, 0.4, 0.8):
            values = [self.excess_per_surface_site(t, layers) for layers in (12, 24, 48)]
            for value in values:
                self.assertAlmostEqual(value, values[0], delta=1e-6)
                self.assertAlmostEqual(value, al.surface_heat_capacity_per_site(t, "free"), delta=1e-6)


class Table(unittest.TestCase):
    def test_table_reproduces(self):
        path = ROOT / "docs" / "locality_table.json"
        before = path.read_bytes()
        subprocess.run([sys.executable, str(ROOT / "scripts" / "locality_table.py")], check=True)
        self.assertEqual(before, path.read_bytes())

    def test_table_findings(self):
        table = json.loads((ROOT / "docs" / "locality_table.json").read_text())
        for row in table["P2"]:
            self.assertAlmostEqual(row["scaling_exponent"], -1.0 / 3.0, places=6)
            self.assertLess(row["phonon_wavelength_over_L"], 1e-4)
        for row in table["P1"]:
            self.assertTrue(-0.5 < row["scaling_exponent"] < -0.05)
            self.assertLess(row["coherence_length_over_Lmin"], 0.1)
        for row in table["P3"]:
            self.assertTrue(-0.6 < row["scaling_exponent"] < -0.3)
            if "electron_thermal_length_over_d" in row:
                self.assertGreater(row["electron_thermal_length_over_d"], 1.0)


if __name__ == "__main__":
    unittest.main()
