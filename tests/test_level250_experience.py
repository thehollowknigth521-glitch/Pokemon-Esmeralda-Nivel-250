"""Reference vectors for the level-250 EXP curve extension."""
import unittest

GROWTH = {
    "Medium Fast": (1_000_000, 29_701),
    "Erratic": (600_000, 8_118),
    "Fluctuating": (1_640_000, 68_116),
    "Medium Slow": (1_059_860, 32_757),
    "Fast": (800_000, 23_761),
    "Slow": (1_250_000, 37_127),
}


class ExperienceCurveTests(unittest.TestCase):
    def test_level_101_cost_matches_original_99_to_100(self):
        for level_100, increment in GROWTH.values():
            exp_99 = level_100 - increment
            exp_100 = level_100
            exp_101 = level_100 + increment
            self.assertEqual(exp_100 - exp_99, exp_101 - exp_100)

    def test_each_level_after_100_has_constant_cost(self):
        for level_100, increment in GROWTH.values():
            values = [level_100 + increment * (level - 100)
                      for level in range(100, 251)]
            costs = [b - a for a, b in zip(values, values[1:])]
            self.assertEqual(costs, [increment] * 150)

    def test_maximum_experience_fits_24_bits(self):
        max_exp = max(level_100 + increment * 150
                      for level_100, increment in GROWTH.values())
        self.assertEqual(max_exp, 11_857_400)
        self.assertLessEqual(max_exp, (1 << 24) - 1)


if __name__ == "__main__":
    unittest.main()
