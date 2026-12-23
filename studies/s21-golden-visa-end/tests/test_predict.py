"""`predict.py evaluate` before and after the release of 2026Q3 (python3 -m unittest discover -s tests).

Reads the published data/province_quarter.csv and the frozen predictions; 2026Q3 is simulated."""
import contextlib
import datetime
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import predict  # noqa: E402

AFTER = datetime.date(2026, 12, 17)
BEFORE = datetime.date(2026, 12, 1)


def run(d, today):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        predict.evaluate(d, today)
    return out.getvalue()


@unittest.skipUnless(os.path.exists(os.path.join(predict.D, "province_quarter.csv")),
                     "data/province_quarter.csv not built yet (scripts/build.py)")
class Evaluate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = {k: v for k, v in predict.load().items() if k[0] != predict.TARGET}

    def test_before_release_waits(self):
        self.assertIn("not in data/province_quarter.csv yet", run(self.d, BEFORE))

    def test_after_release_without_data_fails(self):
        with self.assertRaises(SystemExit) as e:
            run(self.d, AFTER)
        self.assertIn("re-fetch", str(e.exception.code))

    def test_scores_a_simulated_2026q3(self):
        d = dict(self.d)
        d.update({(predict.TARGET, c): v for (q, c), v in self.d.items() if q == "2025Q3"})
        text = run(d, AFTER)
        self.assertIn("test 1: inside the 90% interval:", text)
        self.assertEqual(text.count("test 2 (revised)"), 2)  # Madrid and Barcelona
        self.assertIn("of 19", text)


if __name__ == "__main__":
    unittest.main()
