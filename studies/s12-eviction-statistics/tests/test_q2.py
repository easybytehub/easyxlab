"""Tests of scripts/q2.py (PROTOCOL.md §7) without the real Q2-2026 release.

The synthetic Q2-2026 province series is built from the locked panel: Q1-2026 is revised in two
provinces, and 2026Q2 is set so that Δg_p(2026Q2) = 0.1 + the frozen transient prediction, exactly.
"""
import math
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import q2  # noqa: E402
from s12lib import DATA, SERIES_SHEETS, WORK, read_csv  # noqa: E402

UTC = timezone.utc
RELEASE = datetime(2026, 10, 16, 6, 30, tzinfo=UTC)
HAVE_PANEL = (WORK / "panel.json").exists()


def write_series(path: Path, values: dict, labels: dict) -> None:
    """A CGPJ-like series workbook: one sheet per series, quarter header '13-T1' …, a TOTAL row."""
    import openpyxl
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for sid, data in values.items():
        ws = wb.create_sheet(SERIES_SHEETS[sid])
        quarters = sorted(data["TOTAL"])
        ws.append([None, "Provincia", *[f"{q[2:4]}-T{q[-1]}" for q in quarters]])
        for p in [*sorted(k for k in data if k != "TOTAL"), "TOTAL"]:
            ws.append([None, labels.get(p, p), *[data[p].get(q) for q in quarters]])
    wb.save(path)


class Rules(unittest.TestCase):
    def test_release_not_after_freeze_is_labelled_not_refused(self):
        self.assertEqual(q2.sample_status(RELEASE), (True, []))
        for when in (q2.FREEZE_UTC, datetime(2026, 10, 4, 12, 0, tzinfo=UTC)):
            ok, why = q2.sample_status(when)
            self.assertFalse(ok)
            self.assertIn("not later than the §7 freeze", why[0])

    def test_a_file_older_than_the_freeze_with_published(self):
        ok, why = q2.sample_status(RELEASE, [RELEASE, q2.FREEZE_UTC])
        self.assertFalse(ok)
        self.assertEqual(len(why), 1)
        self.assertIn("a file was last modified", why[0])
        self.assertTrue(q2.sample_status(RELEASE, [RELEASE])[0])

    def test_classify_has_no_precedence(self):
        self.assertEqual(q2.classify(True, False), "transient")
        self.assertEqual(q2.classify(False, True), "persistent")
        self.assertEqual(q2.classify(False, False), "undetermined")
        self.assertTrue(q2.classify(True, True).startswith("transient and persistent"))

    def test_file_kinds(self):
        base = "Datos sobre el efecto de la crisis en los organos judiciales"
        cases = {
            "Series - Efecto de la crisis en los organos judiciales por provincias 2T-2026.xlsx": "series_provincias_2T2026.xlsx",
            "Series - Efecto de la crisis en los organos judiciales por TSJ 2T-2026_revisado.xlsx": "series_tsj_2T2026.xlsx",
            f"{base} 2T-2026- con Microempresas.xlsx": "release_2026T2.xlsx",
            f"{base} 2T 2026- con Microempresas.xlsx": "release_2026T2.xlsx",
            "Series - Efecto de la crisis en los organos judiciales por provincias 1T-2026_revisado.xlsx": None,
            "Datos sobre el efecto de la crisis en los juzgados de lo mercantil 2T 2026.xlsx": None,
        }
        for name, kind in cases.items():
            self.assertEqual(q2.kind_of(name), kind, name)

    def test_revision_thresholds(self):
        old = {"TOTAL": {"2026Q1": 1000}, "A": {"2026Q1": 100}, "B": {"2026Q1": 90}, "C": {"2026Q1": 1010},
               "D": {"2026Q1": 0}}
        new = {"TOTAL": {"2026Q1": 1050}, "A": {"2026Q1": 110}, "B": {"2026Q1": 99}, "C": {"2026Q1": 1110},
               "D": {"2026Q1": 12}}
        r = q2.revisions(old, new, ["A", "B", "C", "D"])
        self.assertTrue(r["national"]["flag"])  # +5.0% is reported
        self.assertEqual(r["provinces_flagged"], ["A", "D"])  # B: +10% but 9; C: +100 but 9.9%
        new["TOTAL"]["2026Q1"] = 1049
        self.assertFalse(q2.revisions(old, new, ["A"])["national"]["flag"])


@unittest.skipUnless(HAVE_PANEL, "locked panel not built (run scripts/run.sh)")
class SyntheticRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import analyse as A
        cls.A = A
        preds = {r["province"]: r for r in read_csv(DATA / "predictions_q2_2026.csv")}
        labels = {p: A.EXPO[p]["label"] for p in A.PROVS}
        vals = {sid: {p: dict(v) for p, v in A.S[sid].items()} for sid in ("P-TOT", "SC-REC", "SC-POS")}
        t = vals["P-TOT"]
        # Q1-2026 revisions: Gipuzkoa +50 (over the rule); a mid-size province +11% but under 10 evictions.
        cls.small = next(p for p in A.PROVS if 20 <= t[p]["2026Q1"] <= 80 and p not in q2.WATCHED)
        cls.small_diff = 0.11 * t[cls.small]["2026Q1"]
        t["GIPUZKOA"]["2026Q1"] += 50
        t[cls.small]["2026Q1"] += cls.small_diff
        t["TOTAL"]["2026Q1"] += 50 + cls.small_diff
        cls.dg_true = {p: 0.1 + float(preds[p]["pred_dev_transient"]) for p in A.PROVS}
        for p in A.PROVS:
            t[p]["2026Q2"] = t[p]["2025Q2"] * t[p]["2026Q1"] / t[p]["2025Q1"] * math.exp(cls.dg_true[p])
        t["TOTAL"]["2026Q2"] = sum(t[p]["2026Q2"] for p in A.PROVS)
        for sid in ("SC-REC", "SC-POS"):
            for v in vals[sid].values():
                v["2026Q2"] = v.get("2026Q1")
        cls.vals, cls.labels, cls.preds = vals, labels, preds
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.tmp.name) / "series_provincias_2T2026.xlsx"
        write_series(cls.path, vals, labels)
        cls.result, cls.rows = q2.score(cls.path, RELEASE, {"series_provincias_2T2026.xlsx": cls.path})

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_dg(self):
        t = self.vals["P-TOT"]
        sample = [p for p in self.A.PROVS if all(t[p][q] >= 10 for q in q2.QUARTERS)]
        scored = [r for r in self.rows if r["scored"]]
        self.assertEqual([r["province"] for r in scored], sample)
        self.assertGreater(len(sample), 35)
        for r in scored:
            self.assertAlmostEqual(r["dg_2026Q2"], self.dg_true[r["province"]], places=9)

    def test_slope_and_reading(self):
        scored = [r for r in self.rows if r["scored"]]
        X = np.array([[1.0, r["W3"], r["W2"]] for r in scored])
        y = np.array([self.dg_true[r["province"]] for r in scored])
        sw = np.sqrt([r["B_2024"] for r in scored])
        b = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
        res = self.result
        self.assertAlmostEqual(res["test"]["b"], b[1], places=9)
        self.assertEqual(res["test"]["n"], len(scored))
        # Built from the transient reading, whose b3' (about +0.40) is also below -b3_H1a/2 (0.61): with
        # this precision both conditions hold, and §7 sets no precedence, so both are reported.
        both = "transient and persistent (both conditions met; §7 sets no precedence)"
        self.assertEqual(res["classification"], both)
        self.assertEqual(res["classification_spec"], both)
        c = res["conditions"]
        self.assertEqual(c["transient_spec_met"], res["test"]["b"] > 0 and res["test"]["p_one_sided"] <= 0.05)
        self.assertEqual(c["transient_met"], c["transient_spec_met"] and res["test"]["p_perm"] <= 0.05)
        self.assertEqual(c["persistent_met"], res["test"]["ci95_high"] < 1.2292612528528353 / 2)
        self.assertTrue(res["out_of_sample"])
        self.assertIn("series_provincias_2T2026.xlsx", res["release_notes"])
        self.assertEqual(res["h1a_verdict"], "inconclusive")
        self.assertTrue(res["reading"].startswith("H1a is inconclusive"))

    def test_rmse(self):
        scored = [r for r in self.rows if r["scored"]]
        B = np.array([r["B_2024"] for r in scored])
        pt = np.array([r["pred_dev_transient"] for r in scored])
        dg = np.array([self.dg_true[r["province"]] for r in scored])
        dev = dg - (B @ dg) / B.sum()
        # observed deviation = transient prediction re-centred on the scored provinces
        self.assertAlmostEqual(self.result["rmse"]["pred_dev_transient"], abs((B @ pt) / B.sum()), places=9)
        self.assertAlmostEqual(self.result["rmse"]["pred_dev_persistent"], math.sqrt((B @ dev ** 2) / B.sum()), places=9)
        self.assertLess(self.result["rmse"]["pred_dev_transient"], self.result["rmse"]["pred_dev_persistent"])

    def test_revisions(self):
        rv = self.result["revisions"]
        self.assertEqual(rv["provinces_flagged"], ["GIPUZKOA"])
        self.assertAlmostEqual(rv["watched"]["GIPUZKOA"]["change"], 50)
        self.assertEqual(rv["watched"]["ASTURIAS"]["change"], 0)
        self.assertFalse(rv["national"]["flag"])
        self.assertAlmostEqual(rv["national"]["q2_release"] - rv["national"]["locked"], 50 + self.small_diff)
        small = next(r for r in self.rows if r["province"] == self.small)
        self.assertFalse(small["Q1_revision_flag"])
        self.assertIn("b", self.result["h1a_q2_vintage"])

    def _score(self, vals, name, published=RELEASE, sheets=("P-TOT", "SC-REC", "SC-POS")):
        path = Path(self.tmp.name) / name
        write_series(path, {sid: vals[sid] for sid in sheets}, self.labels)
        return q2.score(path, published)

    def test_early_release_is_scored_as_exploratory(self):
        res, _ = self._score(self.vals, "early.xlsx", published=datetime(2026, 10, 4, 12, 0, tzinfo=UTC))
        self.assertFalse(res["out_of_sample"])
        self.assertEqual(res["label"], "not out-of-sample, exploratory")
        self.assertAlmostEqual(res["test"]["b"], self.result["test"]["b"], places=12)

    def test_a_province_without_a_value_is_excluded_not_refused(self):
        vals = {sid: {p: dict(v) for p, v in d.items()} for sid, d in self.vals.items()}
        scored = [r["province"] for r in self.rows if r["scored"]]
        gone, blank = scored[0], scored[1]
        del vals["P-TOT"][gone]
        vals["P-TOT"][blank]["2026Q2"] = None
        res, rows = self._score(vals, "holes.xlsx")
        self.assertEqual(res["missing_in_release"], sorted([gone, blank]))
        self.assertIn(gone, res["not_scored"])
        self.assertIn(blank, res["not_scored"])
        self.assertEqual(res["n_scored"], self.result["n_scored"] - 2)
        self.assertIn(gone, res["revisions"]["provinces_without_q1_value"])

    def test_sc_sheets_are_optional(self):
        res, _ = self._score(self.vals, "ptot_only.xlsx", sheets=("P-TOT",))
        self.assertEqual(res["missing_sheets"], ["SC-REC", "SC-POS"])
        self.assertEqual(list(res["national_level"]), ["P-TOT"])

    def test_refuses_if_exposure_differs_from_frozen_predictions(self):
        p = self.A.PROVS[0]
        old = self.A.EXPO[p]["W3"]
        self.A.EXPO[p]["W3"] = old + 1e-6
        try:
            with self.assertRaises(SystemExit) as cm:
                q2.score(self.path, RELEASE)
        finally:
            self.A.EXPO[p]["W3"] = old
        self.assertIn("differ from the frozen predictions", str(cm.exception))

    def test_refuses_without_q2_column(self):
        vals = {sid: {p: {q: x for q, x in v.items() if q != "2026Q2"} for p, v in d.items()}
                for sid, d in self.vals.items()}
        path = Path(self.tmp.name) / "no_q2.xlsx"
        write_series(path, vals, self.labels)
        with self.assertRaises(SystemExit) as cm:
            q2.score(path, RELEASE)
        self.assertIn("missing", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
