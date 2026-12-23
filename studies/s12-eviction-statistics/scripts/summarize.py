"""S12 step 5 (added 2026-10-05, after the freeze): the descriptive numbers the text quotes, into data/summary.json.

The registered results in data/summary.json are written by the frozen scripts/analyse.py and are not
touched: this script appends one block, `descriptive`, at the end of the file, and replaces only that
block when it is run again. Everything above it stays byte for byte what analyse.py wrote (checked
below). Nothing here is a registered test.

Reads the locked series file (data/raw/, as build.py does), data/districts.csv, data/dq_summary.json,
data/h5_years.csv, data/review_checks.json, data/dq1_district_vs_province.csv and data/summary.json.
Dates and the two figures of the CGPJ's activity note are constants, with their source beside them.

Since 2026-10-19 it also appends a second block, `q2_2026`, after `descriptive`, when
data/q2_2026.json exists: the out-of-sample test of PROTOCOL.md §7 as scripts/q2.py wrote it, and the
figures of the Q2-2026 province series the text quotes (read from data/raw/, after checking its
SHA-256 against data/q2_2026_files.json). Everything above it, `descriptive` included, stays byte for
byte (checked below). Run it after scripts/q2.py.
"""
from __future__ import annotations

import csv
import json
import re
from datetime import date, datetime, timedelta

from s12lib import DATA, RAW, SERIES_SHEETS, load_json, read_series, sha256, write_json

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December")


def day_month(d: date) -> str:
    return f"{d.day} {MONTHS[d.month - 1]}"


def long_date(d: date) -> str:
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def rows(name: str) -> list[dict]:
    with open(DATA / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def whole(x: float) -> int:
    assert float(x).is_integer(), x
    return int(x)


def q2_block() -> dict | None:
    """PROTOCOL.md §7 on the Q2-2026 release: data/q2_2026.json (scripts/q2.py) and its province series."""
    series_file = RAW / "series_provincias_2T2026.xlsx"
    if not (DATA / "q2_2026.json").exists():
        return None
    if not series_file.exists():  # e.g. the public package: data/raw/ holds only the files of §3.3
        print(f"WARNING: data/raw/{series_file.name} not found: the q2_2026 block is not written")
        return None
    q2 = load_json(DATA / "q2_2026.json")
    assert sha256(series_file) == q2["files"]["files"][series_file.name]["sha256"], \
        f"{series_file.name} is not the file hashed in data/q2_2026_files.json"
    ptot = {q: whole(v) for q, v in read_series(series_file, SERIES_SHEETS["P-TOT"])["TOTAL"].items()
            if v is not None}
    level = {sid: {q: whole(v) for q, v in d.items()} for sid, d in q2["national_level"].items()}
    assert all(ptot[q] == v for q, v in level["P-TOT"].items()), "Q2 series and q2_2026.json disagree"
    rest = {q: v for q, v in ptot.items() if q not in ("2020Q2", "2026Q1", "2026Q2")}
    rev = q2["revisions"]
    keep = ("b", "se_hc3", "df", "n", "p_one_sided", "p_two_sided", "p_perm", "ci95_low", "ci95_high")
    notes = q2["release_notes"]
    no_data = notes["release_2026T2.xlsx"]["note_sheets"]["Nota falta datos"]
    close = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", no_data[0])
    return {
        "note": ("Added 2026-10-19 by scripts/summarize.py from data/q2_2026.json (scripts/q2.py) and the "
                 "Q2-2026 province series it hashed: the out-of-sample test of PROTOCOL.md §7 and the "
                 "figures the text quotes. The keys above this block are unchanged."),
        "published": long_date(datetime.fromisoformat(q2["published_utc"]).date()),
        "published_utc": q2["published_utc"],
        "fetched": long_date(datetime.fromisoformat(q2["files"]["fetched_utc"]).date()),
        "out_of_sample": q2["out_of_sample"],
        "test": {k: q2["test"][k] for k in keep},
        "persistent_threshold": -load_json(DATA / "predictions_q2_2026_spec.json")["b3_H1a"] / 2,
        "conditions": q2["conditions"],
        "classification": q2["classification"],
        "classification_spec": q2["classification_spec"],
        "h1a_verdict": q2["h1a_verdict"],
        "rmse": q2["rmse"],
        "n_scored": q2["n_scored"],
        "not_scored_n": len(q2["not_scored"]),
        "revisions": {"national_locked": whole(rev["national"]["locked"]),
                      "national_q2_release": whole(rev["national"]["q2_release"]),
                      "national_rel_change": rev["national"]["rel_change"],
                      "provinces_flagged_n": len(rev["provinces_flagged"]),
                      "watched": {p: {k: None if w[k] is None else whole(w[k]) for k in ("locked", "q2_release")}
                                  for p, w in rev["watched"].items()}},
        "h1a_q2_vintage": {k: q2["h1a_q2_vintage"][k] for k in keep},
        "national_level": level,
        "national_yoy_2026Q2": q2["national_yoy_2026Q2"],
        # national P-TOT of the Q2-2026 series, for the ordering of low quarters the text states
        "p_tot_series": {"quarters": len(ptot),
                         "levels": {q: ptot[q] for q in ("2020Q2", "2025Q3", "2026Q1", "2026Q2")},
                         "quarters_below_2026Q2": sum(v < ptot["2026Q2"] for v in ptot.values()),
                         "lowest_excl_2020Q2_2026Q1_2026Q2": min(rest.values()),
                         "lowest_excl_2020Q2_2026Q1_2026Q2_label": min(rest, key=rest.get)},
        "no_data_note": {"close": long_date(date(int(close[3]), int(close[2]), int(close[1]))),
                         "districts": no_data[1:]},
        "keyword_cells": sum(len(n["keyword_cells"]) for n in notes.values()),
    }


def main() -> None:
    path = DATA / "summary.json"
    text = path.read_text(encoding="utf-8")
    summary = json.loads(text)
    summary.pop("q2_2026", None)
    summary.pop("descriptive", None)
    frozen = dict(summary)

    series_file = RAW / "series_provincias_1T2026_revisado.xlsx"
    level = {sid: {q: whole(v) for q, v in read_series(series_file, SERIES_SHEETS[sid])["TOTAL"].items()}
             for sid in ("P-TOT", "SC-REC", "SC-POS")}
    ptot = level["P-TOT"]
    quarters = sorted(ptot)
    q1 = {int(q[:4]): v for q, v in ptot.items() if q.endswith("Q1")}
    earlier_q1 = {y: v for y, v in q1.items() if y < 2026}
    others = {q: v for q, v in ptot.items() if q not in ("2026Q1", "2020Q2")}

    review = load_json(DATA / "review_checks.json")
    dq = load_json(DATA / "dq_summary.json")
    h5_2024 = next(r for r in rows("h5_years.csv") if r["year"] == "2024")
    districts = rows("districts.csv")
    dq1 = [r for r in rows("dq1_district_vs_province.csv") if r["year"] == "2025" and float(r["difference"]) != 0]
    vintage = next(v for v in dq["DQ2"]["national_revisions"] if v["quarter"] == "2025Q3" and v["series"] == "P-TOT")
    rent = None
    for k, v in dq.items():
        if isinstance(v, dict) and "q1_2026_type_split" in v:
            rent = v["q1_2026_type_split"]
    assert rent is not None, "q1_2026_type_split not found in dq_summary.json"
    madrid = review["province_detail"]["MADRID"]["SC-POS"]
    ribadavia = next(r for r in districts if r["district"] == "RIBADAVIA")
    outlier = next(o for o in dq["DQ1"]["outliers"] if o["district"] == "RIBADAVIA" and o["year"] == 2025)

    # Suspension of evictions (RDL 11/2020 art. 1; paper §2.3): in force 1-27 January and 5-27 February 2026.
    q1_days = [date(2026, 1, 1) + timedelta(d) for d in range((date(2026, 4, 1) - date(2026, 1, 1)).days)]
    lapse1, restored, lapse2 = date(2026, 1, 28), date(2026, 2, 5), date(2026, 2, 28)
    in_force = [d for d in q1_days if d < lapse1 or restored <= d < lapse2]
    # Baseline (added 2026-12-22): a lapse of 23-29 January 2025, from the same version history.
    q1_25_days = [date(2025, 1, 1) + timedelta(d) for d in range((date(2025, 4, 1) - date(2025, 1, 1)).days)]
    in_force_25 = [d for d in q1_25_days if not date(2025, 1, 23) <= d < date(2025, 1, 30)]

    descriptive = {
        "note": ("Added 2026-10-05 by scripts/summarize.py, after the freeze: descriptive figures quoted by "
                 "the text. Not registered results; the keys above this block are analyse.py's, unchanged."),
        "series_first_quarter": quarters[0],
        "series_first_year": int(quarters[0][:4]),
        "series_quarters": len(quarters),
        "latest_quarter": quarters[-1],
        "national_level": level,
        "q1_level_P-TOT": {str(y): v for y, v in sorted(q1.items())},
        "lowest_q1_before_2026": min(earlier_q1.values()),
        "lowest_q1_before_2026_year": min(earlier_q1, key=earlier_q1.get),
        "lowest_quarter_level": min(ptot.values()),
        "lowest_quarter": min(ptot, key=ptot.get),
        "quarters_below_2026Q1": sum(v < ptot["2026Q1"] for v in ptot.values()),
        "lowest_quarter_excl_2020Q2_2026Q1": min(others.values()),
        "lowest_quarter_excl_2020Q2_2026Q1_label": min(others, key=others.get),
        "fall_2026Q1": -summary["national_yoy"]["P-TOT"]["2026Q1"],
        "out_of_sample_quarter": "Q2-2026",
        "madrid_sc_pos": {q: whole(madrid[q]) for q in ("2024Q4", "2025Q4", "2026Q1")},
        "S3_registered": {k: review["S3_registered"][k] for k in ("b", "se_hc3", "n", "p_one_sided", "p_perm")},
        "q1_2026_only_slopes": {t: review["delta_g_split"][t]["g_2026Q1"] for t in ("H2", "H3")},
        "placebo_2025Q4_P_TOT": review["placebo_2025Q4_exploratory"]["P-TOT"],
        "sc_rec_yoy_pooled_2025Q4_2026Q1": review["national_yoy_pooled_Q4_Q1"]["SC-REC"],
        "h5_rho1_2024": float(h5_2024["rho1"]),
        "dq1_2025": {"provinces_differing": len({r["province"] for r in dq1}),
                     "provinces": len({r["series_province"] for r in districts})},
        "q3_2025_estimated": {"districts": dq["DQ3"]["2025Q3"]["districts"],
                              "phase1": dq["DQ3"]["2025Q3"]["by_phase"]["1"]},
        # districts the CGPJ lists without data for Q1-2026, and how many are phase 3 (closing review)
        "q1_2026_no_data": {"districts": dq["DQ3"]["2026Q1"]["districts"],
                            "phase3": dq["DQ3"]["2026Q1"]["by_phase"]["3"],
                            "phases": sorted(int(p) for p, k in dq["DQ3"]["2026Q1"]["by_phase"].items() if k)},
        "p_tot_2025Q3_vintages": {"first": whole(vintage["first_vintage"]), "latest": whole(vintage["latest_vintage"])},
        "q1_2026_rent": {"release_sheet": whole(rent["P-LAU"]["release_provincias_sheet"]),
                         "series": whole(rent["P-LAU"]["series_file"]),
                         "madrid_non_mortgage": whole(rent["P-TOT"]["madrid_series"] - rent["P-HIP"]["madrid_series"]),
                         "madrid_rent_release": whole(rent["P-LAU"]["madrid_release"]),
                         "madrid_rent_series": whole(rent["P-LAU"]["madrid_series"])},
        "ribadavia": {"y2025": int(ribadavia["tot_2025"]), "max_earlier": whole(outlier["max_earlier"])},
        "phase_districts": {**{p: dq["DQ6"]["phase_counts"][p] for p in ("1", "2", "3")}, "total": len(districts)},
        "phase_dates": {"1": long_date(date(2025, 7, 1)), "2": day_month(date(2025, 10, 1)),
                        "3": day_month(date(2025, 12, 31))},  # Organic Law 1/2025, DT 1.ª
        "pooled_parameters_at_bound_n": len(summary["pooled_parameters_at_bound"]["used"]),
        # The CGPJ's activity note for Q1-2026, quoted in paper §6: «un 13,7 % negativo», civil «un 22,3 % menos».
        "cgpj_note_q1_2026": {"resolved_all": -0.137, "resolved_civil": -0.223},
        "suspension_q1_2026": {"quarter": "Q1-2026", "days": len(q1_days), "days_in_force": len(in_force),
                               "lapse1_start": day_month(lapse1), "lapse1_end": day_month(restored - timedelta(1)),
                               "final_lapse": day_month(lapse2)},
        "suspension_q1_2025": {"quarter": "Q1-2025", "days": len(q1_25_days), "days_in_force": len(in_force_25)},
        "dates": {"protocol_registered": long_date(date(2026, 10, 4)),   # commit ee3ef6c
                  "q2_2026_release": long_date(date(2026, 10, 16)),      # CGPJ release calendar
                  "pre_filing_negotiation_from": "April 2025"},          # LO 1/2025, in force 3 April 2025
    }
    summary["descriptive"] = descriptive
    with_descriptive = dict(summary)
    q2 = q2_block()
    if q2 is not None:
        summary["q2_2026"] = q2
    write_json(path, summary)

    # The frozen part must be what analyse.py wrote, and `q2_2026` must only follow `descriptive`:
    # re-serialise each earlier state alone and compare.
    after = path.read_text(encoding="utf-8")
    probe = DATA.parent / "work" / "summary_frozen_probe.json"
    for earlier, what in ((frozen, "the frozen part"), (with_descriptive, "the descriptive block")):
        write_json(probe, earlier)
        head = probe.read_text(encoding="utf-8")
        assert after.startswith(head[:-3]), f"{what} of summary.json changed"
    probe.unlink()
    print(f"data/summary.json: descriptive block written ({len(descriptive)} keys)"
          + (f", q2_2026 block appended ({len(q2)} keys)" if q2 is not None else ", no q2_2026 block")
          + "; earlier keys unchanged")


if __name__ == "__main__":
    main()
