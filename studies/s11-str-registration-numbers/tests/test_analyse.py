"""Tests for the diagnostics helpers of scripts/analyse.py (run: python3 -m unittest discover -s tests).
The numbers are synthetic, built like those of tests/test_strnum.py."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
from analyse import pct, series_of, NATIONAL_RE, EMBEDDED_HUT_RE

NAT_TU = "ESFCTU" + "0000" + "08" + "0" * 30 + "HUTB-0246801"


class ChanceSeries(unittest.TestCase):
    def test_gva_numbers_each_province_apart(self):
        # the same number exists in the -V and the -CS series: two series, not one
        self.assertEqual(series_of("valencia", "CV-VUT0012345-V"), ("CV-VUT-V", 12345))
        self.assertEqual(series_of("valencia", "CV-VUT0012345-CS"), ("CV-VUT-CS", 12345))
        self.assertEqual(series_of("catalonia", "HUTB-024680"), ("HUTB", 24680))


class Rounding(unittest.TestCase):
    def test_pct_rounds_half_up(self):
        self.assertEqual((pct(52, 64), pct(9, 144), pct(1, 9)), (81.3, 6.3, None))


class NationalNumberCase(unittest.TestCase):
    def test_lower_case_national_number_is_read(self):
        for raw in (NAT_TU, NAT_TU.lower()):
            m = NATIONAL_RE.search(raw)
            self.assertIsNotNone(m)
            self.assertRegex(m.group(0)[6:], "[A-Za-z]")
            e = EMBEDDED_HUT_RE.search(raw)
            self.assertEqual(f"{e.group(1).upper()}-{int(e.group(2)[:6]):06d}", "HUTB-024680")


if __name__ == "__main__":
    unittest.main()
