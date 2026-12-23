"""S12 step 6 (written 2026-10-14, before the Q2-2026 release): the out-of-sample test of PROTOCOL.md §7.

Run once the CGPJ has published Q2-2026 (scheduled for 2026-10-16):

  python scripts/q2.py                  find the Q2-2026 files on the CGPJ page, download, hash, score
  python scripts/q2.py --url URL ...    the same, with the file URLs given (if the page cannot be read)
  python scripts/q2.py --file PATH ... --published 2026-10-16T06:30:00Z
                                        local copies; the publication time (UTC) must then be stated

Needs the locked panel (work/panel.json, built by scripts/run.sh from the files of §3.3; analyse.py
loads it) and this repository's history with the freeze commit 321bce1.

The files of §3.3: the province series and the quarterly release («Datos … 2T-2026 … con
Microempresas») are needed; the TSJ series is optional (§7 does not use it: hashed if present, a
warning if not). Downloads go to data/raw/ (git-ignored); their source, HTTP Last-Modified, size and
SHA-256 to data/q2_2026_files.json. Later runs reuse that manifest and work offline (delete it to
download again). The publication time is the earliest Last-Modified of the files, unless --published
is given.

Refuses to score if a needed file, the P-TOT sheet or its national 2026Q2 column is missing, a file no
longer matches the manifest, the frozen predictions differ from the hashes recorded in §14, or the
province weights and phase shares of data/province_exposure.csv differ from those in the frozen
predictions file. It does not refuse, but labels, what §7 and §6.1 settle otherwise:
- a release (or, with --published, any file's Last-Modified) not later than the §7 freeze (commit
  321bce1, 2026-10-04 12:56:50 UTC) is scored and labelled «not out-of-sample, exploratory» (§7);
- a province without a value in one of the four quarters is excluded by the count rule of §6.1 and
  listed;
- the SC-REC and SC-POS sheets are optional: their national levels are reported if present.

Writes data/q2_2026.json (test, both classifications, scores, revisions, the notes of every file) and
data/q2_2026_provinces.csv. No registered rule changes here: the regression is analyse.py's xtest,
unchanged, weighted by and regressed on data/province_exposure.csv; the scoring uses B_2024 from the
frozen predictions file, and the script checks, province by province, that B_2024, W1, W2 and W3 are
the same in both. The decisions taken in this script before the release are dated in PROTOCOL.md §14
(2026-10-14).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

from s12lib import (DATA, RAW, ROOT, SERIES_SHEETS, UA, load_json, province_key, read_csv, read_series,
                    sha256, write_csv, write_json)

UTC = timezone.utc
FREEZE_COMMIT = "321bce1"
FREEZE_UTC = datetime(2026, 10, 4, 12, 56, 50, tzinfo=UTC)  # PROTOCOL.md §14
FROZEN = {  # PROTOCOL.md §14, in-sample results row
    "predictions_q2_2026.csv": "2c8d663d64f1e186911ce943d4ee7cc129090269657fe8b4f5de5618eaa9f646",
    "predictions_q2_2026_spec.json": "722a2731ea23acdaee51760339c8f6c13c09025b4ac0ebf49ed0a176962b32fb",
}
PAGE = ("https://www.poderjudicial.es/cgpj/es/Temas/Estadistica-Judicial/Estudios-e-Informes/"
        "Efecto-de-la-Crisis-en-los-organos-judiciales/")
HOST = "https://www.poderjudicial.es"
CRAWL_DELAY = 5.0  # robots.txt of poderjudicial.es
Q2 = r"2T[ _-]*2026"
KINDS = {  # local name -> pattern on the published file name
    "series_provincias_2T2026.xlsx": re.compile(rf"^Series\b.*\bprovincias\b.*{Q2}.*\.xlsx$", re.I),
    "series_tsj_2T2026.xlsx": re.compile(rf"^Series\b.*\bTSJ\b.*{Q2}.*\.xlsx$", re.I),
    "release_2026T2.xlsx": re.compile(rf"^Datos sobre el efecto de la crisis en los organos judiciales\b.*{Q2}.*\.xlsx$", re.I),
}
OPTIONAL = ("series_tsj_2T2026.xlsx",)  # in §3.3, unused by §7: kept and hashed if present
MANIFEST = DATA / "q2_2026_files.json"
QUARTERS = ("2025Q1", "2025Q2", "2026Q1", "2026Q2")
WATCHED = ("GIPUZKOA", "ASTURIAS", "CASTELLON")  # districts without data in Q1-2026 (§6.4a)
NOTE_WORDS = re.compile(r"instancia|1/2025|eficiencia|recuento|c[oó]mputo|metodolog", re.I)
EXPOSURE_KEYS = ("B_2024", "W1", "W2", "W3")


def refuse(msg: str):
    raise SystemExit(f"REFUSED: {msg}")


def warn(msg: str) -> None:
    print(f"WARNING: {msg}", file=sys.stderr)


def sample_status(published: datetime, last_modified=()) -> tuple[bool, list[str]]:
    """§7: out-of-sample only if the release, and every file of it, is later than the freeze."""
    why = []
    if published <= FREEZE_UTC:
        why.append(f"the release ({published.isoformat()}) is not later than the §7 freeze ({FREEZE_UTC.isoformat()})")
    why += [f"a file was last modified at {lm.isoformat()}, not later than the §7 freeze" for lm in last_modified
            if lm <= FREEZE_UTC]
    return not why, why


def classify(transient: bool, persistent: bool) -> str:
    """§7 lists the two readings without a precedence: if both conditions hold, say so."""
    if transient and persistent:
        return "transient and persistent (both conditions met; §7 sets no precedence)"
    return "transient" if transient else "persistent" if persistent else "undetermined"


def kind_of(name: str) -> str | None:
    hits = [k for k, rx in KINDS.items() if rx.search(name) or name == k]
    return hits[0] if len(hits) == 1 else None


# ----------------------------------------------------------------------------- acquisition
def _get(url: str, last: list) -> tuple[bytes, str | None]:
    wait = CRAWL_DELAY - (time.monotonic() - last[0])
    if wait > 0:
        time.sleep(wait)
    parts = urllib.parse.urlsplit(url)
    quoted = urllib.parse.urlunsplit(parts._replace(path=urllib.parse.quote(urllib.parse.unquote(parts.path)), query=""))
    req = urllib.request.Request(quoted, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body, lm = r.read(), r.headers.get("Last-Modified")
    except urllib.error.URLError as e:
        refuse(f"cannot fetch {url}: {e}")
    last[0] = time.monotonic()
    return body, lm


def discover(last: list) -> list[str]:
    """Q2-2026 file URLs listed on the CGPJ page, one per kind."""
    html = _get(PAGE, last)[0].decode("utf-8", "replace")
    hrefs = {urllib.parse.unquote(h) for h in re.findall(r'href="(/stfls/ESTADISTICA/FICHEROS/Crisis/[^"?]+)', html)}
    found = {}
    for h in sorted(hrefs):
        k = kind_of(h.rsplit("/", 1)[-1])
        if k:
            found.setdefault(k, []).append(HOST + h)
    for k, urls in found.items():
        if len(urls) > 1:
            refuse(f"several candidates for {k} on the CGPJ page: {urls}; pass the right one with --url")
    missing = sorted(set(KINDS) - set(found) - set(OPTIONAL))
    if missing:
        refuse(f"not on the CGPJ page yet: {missing} (or named differently: pass --url or --file)")
    return [found[k][0] for k in KINDS if k in found]


def acquire(urls: list[str], files: list[Path], published: datetime | None) -> dict:
    """Download or copy the three files into data/raw/ and write the manifest."""
    RAW.mkdir(parents=True, exist_ok=True)
    last = [-1e9]
    if not urls and not files:
        urls = discover(last)
    entries = {}
    for src in [*urls, *files]:
        name = urllib.parse.unquote(str(src).rsplit("/", 1)[-1])
        k = kind_of(name)
        if k is None:
            refuse(f"cannot tell which Q2-2026 file {name!r} is (expected one of the patterns in KINDS)")
        if k in entries:
            refuse(f"two files given for {k}")
        if isinstance(src, Path):
            shutil.copyfile(src, RAW / k)
            lm = None
        else:
            body, lm_header = _get(src, last)
            (RAW / k).write_bytes(body)
            lm = parsedate_to_datetime(lm_header).astimezone(UTC).isoformat() if lm_header else None
        entries[k] = {"source": src if isinstance(src, str) else name, "last_modified_utc": lm,
                      "bytes": (RAW / k).stat().st_size, "sha256": sha256(RAW / k)}
    missing = sorted(set(KINDS) - set(entries) - set(OPTIONAL))
    if missing:
        refuse(f"missing Q2-2026 files: {missing}")
    optional_missing = sorted(set(OPTIONAL) - set(entries))  # main() warns about them
    if published is None:
        lms = [e["last_modified_utc"] for e in entries.values()]
        if None in lms:
            refuse("no HTTP Last-Modified for every file: state the publication time with --published")
        published, how = min(datetime.fromisoformat(v) for v in lms), "earliest HTTP Last-Modified of the files"
    else:
        how = "stated with --published"
    manifest = {"published_utc": published.isoformat(), "published_source": how,
                "fetched_utc": datetime.now(UTC).replace(microsecond=0).isoformat(), "files": entries,
                "optional_missing": optional_missing}
    write_json(MANIFEST, manifest)
    return manifest


def verify_manifest(manifest: dict) -> None:
    for k, e in manifest["files"].items():
        p = RAW / k
        if not p.exists() or sha256(p) != e["sha256"]:
            refuse(f"{p.name} missing or CHANGED since it was hashed in {MANIFEST.name}; "
                   f"delete the manifest to download again (a new file is a new vintage)")


def verify_freeze_commit() -> None:
    """The §7 freeze commit exists in this history, at the time §14 records."""
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "show", "-s", "--format=%cI", FREEZE_COMMIT],
                             capture_output=True, text=True, check=True).stdout.strip()
        subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", FREEZE_COMMIT, "HEAD"], check=True)
    except (OSError, subprocess.CalledProcessError):
        refuse(f"cannot verify the freeze commit {FREEZE_COMMIT} in this repository's history")
    if datetime.fromisoformat(out) != FREEZE_UTC:
        refuse(f"freeze commit {FREEZE_COMMIT} is dated {out}, not {FREEZE_UTC.isoformat()} as §14 records")


# ----------------------------------------------------------------------------- scoring
def revisions(old: dict, new: dict, provs) -> dict:
    """§7(i): Q1-2026 P-TOT in the Q2 release against the locked vintage."""
    def rel(o, n):
        return (n - o) / o if o else (math.inf if n != o else 0.0)
    no, nn = old["TOTAL"]["2026Q1"], new["TOTAL"]["2026Q1"]
    rows = []
    for p in provs:
        o, n = old[p]["2026Q1"], new.get(p, {}).get("2026Q1")
        if n is None:  # not in the Q2 release: nothing to compare
            rows.append({"province": p, "locked": o, "q2_release": None, "change": None, "rel_change": None,
                         "flag": False})
            continue
        r = rel(o, n)
        rows.append({"province": p, "locked": o, "q2_release": n, "change": n - o, "rel_change": r,
                     "flag": abs(r) >= 0.10 and abs(n - o) >= 10})
    return {"national": {"locked": no, "q2_release": nn, "rel_change": rel(no, nn), "flag": abs(rel(no, nn)) >= 0.05},
            "rule": "national |change| >= 5%; province |change| >= 10% and >= 10 evictions",
            "provinces_flagged": [r["province"] for r in rows if r["flag"]],
            "provinces_without_q1_value": [r["province"] for r in rows if r["q2_release"] is None],
            "watched": {r["province"]: r for r in rows if r["province"] in WATCHED},
            "rows": rows}


def release_notes(path: Path) -> dict:
    """§7(ii): literal text of a file's note sheets, and any other cell on reform or counting."""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out = {"sheets": wb.sheetnames, "note_sheets": {}, "keyword_cells": []}
    for sn in wb.sheetnames:
        texts = [str(v).strip() for r in wb[sn].iter_rows(values_only=True) for v in r
                 if isinstance(v, str) and v.strip()]
        if re.search(r"nota", sn, re.I):
            out["note_sheets"][sn] = texts
        else:
            out["keyword_cells"] += [{"sheet": sn, "text": t} for t in dict.fromkeys(texts) if NOTE_WORDS.search(t)]
    return out


def score(series_path: Path, published: datetime, notes_from: dict[str, Path] | None = None,
          last_modified=()) -> tuple[dict, list]:
    out_of_sample, not_oos = sample_status(published, last_modified)
    for name, digest in FROZEN.items():
        if sha256(DATA / name) != digest:
            refuse(f"data/{name} is not the frozen file (SHA-256 differs from §14)")
    import analyse as A  # loads the locked panel; reuses the registered regression and count rule

    spec = load_json(DATA / "predictions_q2_2026_spec.json")
    preds = {r["province"]: r for r in read_csv(DATA / "predictions_q2_2026.csv")}
    h1a_verdict = load_json(DATA / "summary.json")["verdicts"]["H1a"]
    # xtest weights and regresses on province_exposure.csv; the scoring below uses the frozen predictions
    if set(preds) != set(A.PROVS):
        refuse(f"provinces differ between province_exposure.csv and the frozen predictions: "
               f"{sorted(set(preds) ^ set(A.PROVS))}")
    differ = [(p, k) for p in A.PROVS for k in EXPOSURE_KEYS if float(preds[p][k]) != A.EXPO[p][k]]
    if differ:
        refuse(f"B_2024/W of data/province_exposure.csv differ from the frozen predictions for {differ}")

    new, missing_sheets = {}, []
    for sid in ("P-TOT", "SC-REC", "SC-POS"):
        try:
            block = read_series(series_path, SERIES_SHEETS[sid])
        except KeyError:  # openpyxl: no such sheet
            if sid == "P-TOT":
                refuse(f"no {SERIES_SHEETS[sid]!r} sheet (P-TOT) in {series_path.name}")
            missing_sheets.append(sid)
            warn(f"no {SERIES_SHEETS[sid]!r} sheet ({sid}) in {series_path.name}; its national level is not reported")
            continue
        new[sid] = {("TOTAL" if n.upper() == "TOTAL" else province_key(n)): v for n, v in block.items()}
    ptot = new["P-TOT"]
    if any(ptot.get("TOTAL", {}).get(q) is None for q in QUARTERS):
        refuse(f"national P-TOT for {QUARTERS} missing in {series_path.name} (no 2026Q2 column, or no TOTAL row)")
    # §6.1: a province without a value in one of the four quarters fails the count rule and is listed
    missing_in_release = [p for p in A.PROVS if any(ptot.get(p, {}).get(q) is None for q in QUARTERS)]
    if missing_in_release:
        warn(f"no P-TOT value for one of {QUARTERS} in {missing_in_release}: excluded by the count rule (§6.1)")
    override = {("P-TOT", p, q): v for p in A.PROVS for q, v in ptot.get(p, {}).items()}
    override.update({("P-TOT", p, q): None for p in missing_in_release for q in QUARTERS
                     if ptot.get(p, {}).get(q) is None})  # never fall back to the locked vintage

    # §7 test: Δg_p(2026Q2) on W3, W2; one-sided in the transient direction (b3' > 0)
    label = "out-of-sample" if out_of_sample else "not out-of-sample, exploratory"
    t = A.xtest(f"H6 Q2-2026 ({label})", "P-TOT", "2026Q2", ("W3", "W2"), +1, override=override, tag=label)
    threshold = -spec["b3_H1a"] / 2  # b3_H1a as frozen in the spec
    transient_spec = bool(t["b"] > 0 and t["p_one_sided"] <= A.ALPHA)  # spec.json, literal
    transient = bool(transient_spec and t["p_perm"] <= A.ALPHA)       # §7 «same inference as §6.1»
    persistent = bool(t["ci95_high"] < threshold)
    classification, classification_spec = classify(transient, persistent), classify(transient_spec, persistent)
    if h1a_verdict == "supported":
        reading = f"registered classification (§7): {classification}"
    else:
        reading = (f"H1a is {h1a_verdict}, so by §7 b3' is reported as a replication of that result, "
                   f"not read as transient or persistent (the formal rule would give: {classification})")
    if classification_spec != classification:
        reading += f"; with the spec.json rule (no permutation p): {classification_spec}"

    # Scoring: B_2024-weighted RMSE of predicted vs observed deviations, provinces passing the count rule
    sample = [p for p in A.PROVS if A.counts_ok("P-TOT", p, "2026Q2", override)]
    if len(sample) != t["n"]:
        refuse(f"scoring sample ({len(sample)}) differs from the regression sample ({t['n']})")
    dg = {p: A.dg("P-TOT", p, "2026Q2", override=override) for p in sample}
    B = {p: float(preds[p]["B_2024"]) for p in sample}
    mean = sum(B[p] * dg[p] for p in sample) / sum(B.values())
    dev = {p: dg[p] - mean for p in sample}
    keys = ("pred_dev_transient", "pred_dev_persistent", "pred_dev_transient_h1a")
    rmse = {k: math.sqrt(sum(B[p] * (float(preds[p][k]) - dev[p]) ** 2 for p in sample) / sum(B.values()))
            for k in keys}

    rev = revisions(A.S["P-TOT"], ptot, A.PROVS)
    h1a_rev = A.xtest("H1a on the Q2-2026 vintage (robustness)", "P-TOT", "2026Q1", ("W3", "W2"), -1,
                      override=override, tag="robustness")

    prov_rows = []
    for p in A.PROVS:
        r = {"province": p, "label": preds[p]["label"], "B_2024": float(preds[p]["B_2024"]),
             "W3": float(preds[p]["W3"]), "W2": float(preds[p]["W2"])}
        r.update({f"Y_{q}": ptot.get(p, {}).get(q) for q in QUARTERS})
        r.update({"scored": p in dg, "dg_2026Q2": dg.get(p), "dev_observed": dev.get(p)})
        r.update({k: float(preds[p][k]) for k in keys})
        rv = next(x for x in rev["rows"] if x["province"] == p)
        r.update({"Q1_locked": rv["locked"], "Q1_q2_release": rv["q2_release"], "Q1_rel_change": rv["rel_change"],
                  "Q1_revision_flag": rv["flag"]})
        prov_rows.append(r)

    keep = ("b", "se_hc3", "df", "n", "p_one_sided", "p_two_sided", "p_perm", "ci95_low", "ci95_high", "intercept")
    result = {
        "registered_in": "PROTOCOL.md §7",
        "freeze": {"commit": FREEZE_COMMIT, "utc": FREEZE_UTC.isoformat(), "predictions_sha256": FROZEN},
        "published_utc": published.isoformat(),
        "out_of_sample": out_of_sample,
        "label": label,
        "not_out_of_sample_because": not_oos,
        "test": {"model": spec["test"], **{k: t[k] for k in keep}},
        "conditions": {"transient_spec_met": transient_spec, "transient_met": transient,
                       "persistent_met": persistent},
        "classification": classification,
        "classification_spec": classification_spec,
        "classification_rule": {
            "transient": "b3' > 0, one-sided HC3 p <= 0.05 and permutation p <= 0.05 (§7: same inference as §6.1)",
            "transient_spec": "b3' > 0 with one-sided p <= 0.05 (predictions_q2_2026_spec.json, literal)",
            "persistent": f"ci95_high < -b3_H1a/2 = {threshold:.6f}",
            "both": "§7 sets no precedence: if both conditions hold, both are reported",
            "otherwise": "undetermined"},
        "h1a_verdict": h1a_verdict,
        "reading": reading,
        "rmse": rmse,
        "n_scored": len(sample),
        "not_scored": [p for p in A.PROVS if p not in dg],
        "missing_in_release": missing_in_release,
        "missing_sheets": missing_sheets,
        "national_dg_weighted_mean": mean,
        "revisions": {k: v for k, v in rev.items() if k != "rows"},
        "h1a_q2_vintage": {k: h1a_rev[k] for k in keep},
        "national_level": {sid: {q: new[sid].get("TOTAL", {}).get(q) for q in QUARTERS} for sid in new},
        "national_yoy_2026Q2": {sid: new[sid]["TOTAL"]["2026Q2"] / new[sid]["TOTAL"]["2025Q2"] - 1 for sid in new
                                if new[sid].get("TOTAL", {}).get("2025Q2") and new[sid]["TOTAL"].get("2026Q2")},
    }
    if notes_from:
        result["release_notes"] = {name: release_notes(path) for name, path in notes_from.items()}
    return result, prov_rows


# ----------------------------------------------------------------------------- main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--url", action="append", default=[], help="URL of a Q2-2026 file (repeat for each)")
    ap.add_argument("--file", action="append", default=[], type=Path, help="local copy of a Q2-2026 file")
    ap.add_argument("--published", help="publication time in UTC, e.g. 2026-10-16T06:30:00Z")
    a = ap.parse_args(argv)
    published = None
    if a.published:
        published = datetime.fromisoformat(a.published.replace("Z", "+00:00"))
        if published.tzinfo is None:
            refuse("--published needs a time zone (end it with Z for UTC)")
    if a.file and published is None:
        refuse("local files carry no HTTP Last-Modified: state the publication time with --published")

    verify_freeze_commit()
    if MANIFEST.exists() and not (a.url or a.file):
        manifest = load_json(MANIFEST)
        print(f"reusing {MANIFEST.name} (delete it to download again)")
    else:
        manifest = acquire(a.url, a.file, published)
    verify_manifest(manifest)
    for k, e in manifest["files"].items():
        print(f"{k}: sha256 {e['sha256']}  Last-Modified {e['last_modified_utc']}  from {e['source']}")
    for k in manifest.get("optional_missing", []):
        warn(f"{k} not in this release's files (optional: §7 does not use it)")
    pub = datetime.fromisoformat(manifest["published_utc"])
    # with --published the release time is stated; each file's Last-Modified is still compared with the freeze
    lms = [datetime.fromisoformat(e["last_modified_utc"]) for e in manifest["files"].values() if e["last_modified_utc"]]
    days = (datetime.fromisoformat(manifest["fetched_utc"]) - pub).total_seconds() / 86400
    if days > 7:
        warn(f"fetched {days:.1f} days after the release; §11 plans the analysis within 7 days")

    result, rows = score(RAW / "series_provincias_2T2026.xlsx", pub, {k: RAW / k for k in manifest["files"]}, lms)
    result["files"] = manifest
    result["fetched_within_7_days"] = days <= 7
    write_json(DATA / "q2_2026.json", result)
    write_csv(DATA / "q2_2026_provinces.csv", rows)
    t, rv = result["test"], result["revisions"]
    if result["out_of_sample"]:
        print(f"published {pub.isoformat()} > freeze {FREEZE_UTC.isoformat()}, and no file older: out-of-sample")
    else:
        warn("NOT OUT-OF-SAMPLE (§7): " + "; ".join(result["not_out_of_sample_because"])
             + ". Scored and labelled «not out-of-sample, exploratory»")
    print(f"b3' = {t['b']:+.3f} (HC3 SE {t['se_hc3']:.3f}, n {t['n']}, one-sided p {t['p_one_sided']:.3f}, "
          f"permutation {t['p_perm']:.3f}, 95% CI {t['ci95_low']:+.3f} to {t['ci95_high']:+.3f}) -> {result['reading']}")
    print("conditions: " + ", ".join(f"{k} {v}" for k, v in result["conditions"].items()))
    print("RMSE " + ", ".join(f"{k.removeprefix('pred_dev_')} {v:.4f}" for k, v in result["rmse"].items())
          + f" over {result['n_scored']} provinces; not scored: {result['not_scored'] or 'none'}")
    print(f"Q1-2026 revision: national {rv['national']['locked']:.0f} -> {rv['national']['q2_release']:.0f} "
          f"({rv['national']['rel_change']:+.1%}{', REPORTED' if rv['national']['flag'] else ''}); "
          f"provinces over the rule: {rv['provinces_flagged'] or 'none'}")
    for p, w in rv["watched"].items():
        print(f"  {p}: {w['locked']:.0f} -> " + (f"{w['q2_release']:.0f}" if w["q2_release"] is not None
                                                  else "no value in the Q2 release"))
    notes = result["release_notes"]
    print(f"notes: {sum(len(v) for n in notes.values() for v in n['note_sheets'].values())} lines in note sheets, "
          f"{sum(len(n['keyword_cells']) for n in notes.values())} keyword cells, in {len(notes)} files "
          "(data/q2_2026.json, release_notes): quote any note on LO 1/2025 or counting in §14 (§7 ii)")
    print("wrote data/q2_2026.json, data/q2_2026_provinces.csv, data/q2_2026_files.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
