import csv
import sys
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import aviator_odds as ao  # noqa: E402

N = ao.N


def m_of(h):
    return ao.multiplier(f"{h:013x}" + "0" * 115)


def read(name):
    with open(ROOT / "data" / name, newline="") as f:
        return list(csv.DictReader(f))


class Formula(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(m_of(0), 100)
        self.assertEqual(m_of(N // 2), 194)
        self.assertEqual(m_of(N - 1), 97 * N)

    def test_count_is_the_exact_boundary(self):
        """The smallest h that reaches k sits exactly count_reach(k) below 2**52."""
        for k in ao.grid():
            first = N - ao.count_reach(k)
            self.assertGreaterEqual(m_of(first), k)
            self.assertLess(m_of(first - 1), k)

    def test_floor_matches_rational_arithmetic(self):
        for h in range(0, N, N // 997):
            exact = Fraction(97, 1) / (1 - Fraction(h, N))
            self.assertEqual(m_of(h), max(100, exact.numerator // exact.denominator))

    def test_known_values(self):
        self.assertEqual(ao.count_reach(194), N // 2)
        self.assertAlmostEqual(ao.count_reach(200) / N, 0.485, places=12)
        self.assertAlmostEqual(1 - ao.count_reach(101) / N, 1 - 97 / 101, places=12)


class Files(unittest.TestCase):
    def test_grid(self):
        g = ao.grid()
        self.assertEqual(len(g), 2000)
        self.assertEqual((g[0], g[-1]), (101, 100000))
        self.assertEqual(g, sorted(set(g)))

    def test_odds_csv_matches_code(self):
        self.assertEqual(read("aviator_odds.csv"),
                         [{k: str(v) for k, v in r.items()} for r in ao.odds_rows()])

    def test_return_never_exceeds_97_percent(self):
        for r in read("aviator_odds.csv"):
            k = int(r["multiplier"].replace(".", ""))
            self.assertLessEqual(k * int(r["count_reach"]), 97 * N)
            self.assertLess(int(r["count_above"]), int(r["count_reach"]))

    def test_simulation_csv_is_reproducible(self):
        rows = [{k: str(v) for k, v in r.items()}
                for r in ao.comparison_rows(ao.simulate())]
        self.assertEqual(read("simulation_comparison.csv"), rows)


if __name__ == "__main__":
    unittest.main()
