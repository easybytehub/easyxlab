# S12 — Recorded evictions in Spain in early 2026, the lowest first quarter since the series began in 2013, and the court reform: a pre-registered test
*EasyxLab · study S12 · CGPJ data to Q2-2026 (in-sample tests to Q1-2026), protocol registered 4 October 2026 · status: working draft, not peer-reviewed*

**Paper:** [easybyte.es/lab/studies/s12/paper/](https://easybyte.es/lab/studies/s12/paper/) · [PDF](https://easybyte.es/lab/studies/s12/paper.pdf)

## Abstract

Spain's General Council of the Judiciary (CGPJ) reported 4,005 evictions practised in the first
quarter of 2026, −45.4% on the 7,334 of a year earlier. In the series to Q2-2026, that is the lowest
quarter since 2013, except Q2-2020 under the lockdown (1,383). Q2-2026 is the next lowest (4,474),
then Q3-2025 (4,839). Q3-2026, released on 14 December 2026 and not analysed here, is lower (3,172).

Readings differed:
- **que.es** took it as a sign that tenant protection was working.
- **PAH Barcelona** disputed it on the day of release. It asked why court-practised evictions fell
  while those received and completed by the common services rose (16,167, +19.2%; 7,696, +16.6%),
  and pointed to the court reform.
- **Electomanía**, in September, attributed part of the fall to changes in court procedure.

Under Organic Law 1/2025 the first-instance courts became *tribunales de instancia*, district by
district: 315 districts on 1 July 2025, 16 on 1 October and 100 on 31 December, 431 in all.

**The counting changed with the reform, and the CGPJ's own data-collection forms document it.**
- **Before.** Each court reported the evictions practised «bien directamente por el juzgado o bien
  por un servicio común» (item 1.13 of the court form).
- **After.** The 2026 form of the new civil section has no such item. Practised evictions are now
  item 1.4.2 of the common-services form, filled in by the common execution service, which «deberá
  recabarla del resto de Servicios comunes del Tribunal de Instancia» when it lacks information. The
  instructions of both items, 1.13 and 1.4.2, include voluntary handovers. A new item, 1.4.3, is
  headed «Entregas posesorias mediatas» and covers them too.
- **Not explained in the published statistics.** The CGPJ's methodology page and release notes do
  not explain the change. Since Q1-2026 its practised-evictions sheets have been headed «servicios
  comunes de ejecución t.i.», without a note.

We registered a protocol on 4 October 2026, before the CGPJ's next release. The in-sample tests were
designed after the national Q1-2026 figure, a pilot's per-province medians and the regional rent
figures had been seen (`PROTOCOL.md`, preamble); only the Q2-2026 test is blind. The protocol tests
whether the fall follows this change district phase by phase. The study tests for the effect of a
documented change in who reports the series.

**The data neither establish that the Q1-2026 low is an artefact of that change nor rule it out.**

- **The main test is inconclusive (H1).** Provinces with more of their evictions in phase-3
  districts fell more in Q1-2026 than in the quarter before: b3 = −1.23, Holm-adjusted p = 0.18,
  permutation p = 0.047. The registered sensitivity analysis S3, run after the review, gives −1.18
  (p 0.088). Phase 1 left no detectable mark in Q3-2025 (b1 = −0.13, p = 0.34). The CGPJ first
  published that quarter with estimated data for 63 phase-1 districts; the test uses the series of
  22 June 2026, which revises that quarter, does not mark it as estimated and does not say whether
  any estimate remains. The forms we read do not show whether phase 1 had already changed respondent
  (paper §2.2). One quarter earlier, before phase 3, the same regression already gives −0.755
  (two-sided p 0.024). That slope, from before phase 3 was transformed, is an exploratory check, and
  it weakens H1a.
- **The service-side tests rest on Q4-2025 (H2 inconclusive, H3 supported).** The ratio of
  court-recorded to service-completed evictions fell more where phase 3 weighed more (b3 = −2.28,
  Holm-adjusted p = 0.026). More of the slope comes from the quarter *before* phase 3 than from
  Q1-2026, although neither part is significant on its own: in phase-3-heavy provinces the common
  services' figures collapsed in Q4-2025 and recovered in Q1-2026. Madrid's completed evictions went
  955 → 193 → 867 (Q4-2024, Q4-2025, Q1-2026). In Q1-2026 alone, year on year, the slopes are −0.30
  and −0.83 and not significant. Nationally, receipts were −29.6% in Q4-2025 and +19.2% in Q1-2026,
  and −4.2% over the two quarters together; in the Q2-2026 release they were +26.8% year on year for
  that quarter.
- **On the locked vintage, the concentration is in rent evictions (H4, falsified).** Rent minus
  mortgage is −2.11 (one-sided p = 0.011). The Q2-2026 and Q3-2026 releases revise Madrid's split by
  type, in opposite directions, so H4 is not read for or against a counting change (paper §5.3). The
  mortgage estimate is near zero but very imprecise: only 18 provinces have enough cases.
- **The district-level test passes, on doubtful data (H5).** Within provinces, phase-1 districts
  recorded −33% relative to phase-3 districts in 2025, but the gap was already −17% in 2024. The
  district file's 2025 column disagrees with the CGPJ's province figures in all 50 provinces.
- **No size can be given.** The pooled model registered to size the effect is degenerate: one
  parameter sits at its search bound.

**Explanations the design cannot separate:**
- the change in who counts;
- a real slowdown of the reorganised courts (the CGPJ reports resolved cases −13.7% overall and civil
  −22.3% in Q1-2026);
- channels that reach rent evictions but not mortgage enforcement. One is the pre-filing negotiation
  required since April 2025. Another is the suspension of evictions for vulnerable households (rent
  and some other cases), in force for most of Q1-2026 but lapsed from 28 January to 4 February and
  finally from 28 February. It covered 50 of the quarter's 90 days, against 83 of 90 in Q1-2025, so
  its shorter coverage would by itself tend to raise evictions, not lower them. Any contribution to
  the fall would have to come from heavier use (more or longer suspensions), which this study does
  not measure; the CGPJ's new annex on suspensions is incomplete and has no year-earlier figure
  (paper §6). A new suspension under Real Decreto-ley 29/2026 applies from 8 October 2026, after the
  quarters studied (paper §2.3).

**Missing and estimated data, in the CGPJ's own words.**
- **Q3-2025.** «En este trimestre los datos de lanzamientos han sido estimados debido a la falta de
  información completa en algunos partidos judiciales». It lists 64 districts, 63 of them in phase
  1, transformed that quarter; the common-service series carry the same note. The first estimate,
  5,053, was later revised to 4,839.
- **Q1-2026.** The CGPJ lists three phase-3 districts without data at the close of the report:
  Donostia/San Sebastián, Gijón, Vinarós. It marked Madrid's rent figure «*Dato estimado». The
  release's own province sheet gives 2,249 rent evictions nationally, the series 2,600; the
  difference is how Madrid's 475 non-mortgage evictions are split. The Q2-2026 release revises the
  series to 2,255, with Madrid split as in that sheet; the Q3-2026 release revises it again, to
  2,615, with most of Madrid's evictions back under rent (paper §8).
- **The district file.** It places 2,944 evictions of 2025 in Ribadavia (Ourense), which had at
  most 11 in any earlier year.

The CGPJ has met a similar problem before. It stopped publishing its seizures series because, it
says, «muchos juzgados practican directamente el embargo sin que sea necesaria la intervención de
los servicios comunes». It explains: «Las bajadas que se venían observando se deben más a esta causa
que a una verdadera reducción del número de embargos practicados».

**The out-of-sample test does not settle it either.** The CGPJ published Q2-2026 on 16 October 2026,
after the predictions were frozen (commit `321bce1`). The same regression on Q2-2026 gives b3′ = +0.71
(one-sided p = 0.094, permutation p = 0.049, 95% interval −0.37 to +1.79), which meets neither the
registered rule for a transient effect nor that for a persistent one (formal reading: undetermined).
As H1a was not supported, PROTOCOL.md §7 reads this slope as a replication check, not as either. The
release revises Q1-2026 from 4,005 to 4,011 evictions and carries no note on the reform or on a
change in how evictions are counted. Practised evictions were 4,474 in Q2-2026, against 6,960 a year
earlier (paper §8).

An artefact of counting would be nobody's wrongdoing. The reform's timetable is set by law, and the
CGPJ itself disclosed the missing and estimated data.

## Results

| test | prediction | estimate | verdict |
|---|---|---|---|
| H1a | phase-3 share → larger fall in Q1-2026 | b3 = −1.23 (HC3 SE 0.90, 41 provinces); one-sided p 0.090, Holm-adjusted p = 0.18, permutation p = 0.047. Same regression one quarter earlier: −0.755 (exploratory) | inconclusive |
| H1b | phase-1 share → larger fall in Q3-2025 | b1 = −0.13 (SE 0.32, 44 provinces), p = 0.34 | inconclusive |
| H2 | phase-3 share → more evictions completed by common services | b3 = +1.33 (SE 0.95, 32 provinces), Holm-adjusted 0.17, permutation 0.051; the slope comes from a Q4-2025 dip | inconclusive |
| H3 | phase-3 share → lower court-to-service ratio | b3 = −2.28 (SE 0.90, 31 provinces), Holm-adjusted p = 0.026, permutation 0.006; more of the slope from Q4-2025 (−1.44) than from Q1-2026 (−0.83), neither significant alone | supported, read as a Q4-2025 effect |
| H4 | the change is the same for mortgage and rent evictions | mortgage b3 = +0.14 (SE 1.58, 18 provinces); rent − mortgage −2.11 (17 provinces), one-sided p = 0.011 | falsified, on the locked vintage; the Q2-2026 and Q3-2026 releases revise Madrid's split by type |
| H5 | phase-1 districts fall more in 2025, within province | −33% (422 districts); placebo years 2015–2024 all smaller, 2024 already −17% | supported, on data that fail a consistency check |
| H6 | out of sample, Q2-2026: phase-3 provinces recover (transient), or recover less than half the Q1-2026 effect (persistent) | b3′ = +0.71 (HC3 SE 0.53, 41 provinces); one-sided p 0.094, permutation 0.049; 95% interval −0.37 to +1.79 | not read, because H1a is not supported; formal rule: undetermined |

Coefficients are slopes of the change in year-on-year log growth on the share of a province's
2023–24 evictions in districts of the phase. None of the registered time placebos (2024 and 2025
first quarters, 2023 and 2024 third quarters) or negative controls is significant. On the H1a model
they range from −0.19 to +0.23, against H1a's −1.23. On the H1b model they range from −0.32 to
+0.45, so they are not small next to H1b's −0.13. The positive control, payment-order filings, was
expected to show no phase slope; it shows one on the H1b model (+0.58, p 0.025). The exploratory
in-window placebo for practised evictions is significant (−0.755, p 0.024).

Full tables are in:
- `data/tests.csv`, `data/sensitivity.csv` and `data/h5_years.csv` (frozen);
- `data/review_checks.json` (after the review);
- `data/q2_2026.json` and `data/q2_2026_provinces.csv` (out of sample, 19 October 2026).

## Layout

| path | |
|---|---|
| `PROTOCOL.md` | the pre-registration (commit `ee3ef6c`), with every later event dated in §14 |
| `METHOD.md` | sources, access, licences; how phases, weights and outcomes are built; deviations |
| [paper](https://easybyte.es/lab/studies/s12/paper/) (web) | the paper |
| `scripts/s12lib.py` | locked inputs and their SHA-256, readers for the CGPJ and Ministry files, name matching, WLS with HC3 |
| `scripts/fetch.py` | downloads the locked files again and checks them against the registered hashes |
| `scripts/build.py` | districts, phases, weights, province series and the CGPJ's notes → `data/` |
| `scripts/dq.py` | data-quality checks DQ1–DQ11 → `data/dq_*.csv`, `data/dq_summary.json` |
| `scripts/analyse.py` | registered tests, placebos, controls, sensitivity, pooled model, decomposition, frozen predictions |
| `scripts/post_review.py` | checks added after the independent review: S3 as registered, the Q4-2025/Q1-2026 split, the in-window placebo, H5 by consistency (exploratory) |
| `scripts/summarize.py` | appends the `descriptive` block to `data/summary.json` (2026-10-05, after the freeze): series levels and the other figures the text quotes; and, after it, the `q2_2026` block (2026-10-19): the out-of-sample results of `data/q2_2026.json` |
| `scripts/prior_work_search.py` | the prior-work searches and `data/prior_work_search.csv` |
| `scripts/check_headlines.py` | recomputes the main headline numbers from `data/` and checks that each appears in this README and in [the paper](https://easybyte.es/lab/studies/s12/paper/) |
| `scripts/q2.py` | out-of-sample test of PROTOCOL.md §7 on the Q2-2026 release; needs the locked panel (`work/panel.json`, built by `run.sh` from the files of PROTOCOL.md §3.3), the research repository's history (commit `321bce1`) and network or local copies of the Q2 files; in the public package it refuses |
| `scripts/run.sh` | `run.sh` (offline: tests, build, checks, analysis, post-review checks, the Q2-2026 test once its files are in `data/raw/`, descriptive summary, headline check), `run.sh fetch`, `run.sh check`, `run.sh q2` (runs `scripts/q2.py`, then `scripts/summarize.py`) |
| `tests/test_s12.py`, `tests/test_q2.py` | unit tests (labels, name matching, WLS/HC3, phase counts); `scripts/q2.py` on a synthetic Q2-2026 release |
| `data/districts.csv` | 431 districts: province, phase, weight, practised evictions 2023–2025, CGPJ flags |
| `data/province_exposure.csv`, `data/province_quarter.csv` | phase shares by province; the province series used, 2021-Q1 to 2026-Q1 |
| `data/cgpj_notes.csv` | the CGPJ's missing/estimated-data notes, literal, matched to districts and phases |
| `data/tests.csv`, `data/sensitivity.csv`, `data/h5_years.csv`, `data/exclusions.csv` | every regression; provinces excluded by the small-count rule |
| `data/pooled_model.json`, `data/decomposition.json`, `data/summary.json` | pooled model, decomposition, verdicts; `summary.json` ends with the `descriptive` and `q2_2026` blocks of `scripts/summarize.py` |
| `data/dq_*.csv`, `data/dq_summary.json` | data-quality checks |
| `data/predictions_q2_2026.csv`, `data/predictions_q2_2026_spec.json` | the frozen predictions and the rules for scoring them |
| `data/q2_2026_files.json`, `data/q2_2026.json`, `data/q2_2026_provinces.csv` | the Q2-2026 files (source, Last-Modified, SHA-256); the out-of-sample test, scores, revisions and the release's notes; the province values and deviations |
| `data/review_checks.json`, `data/review_slopes.csv` | post-review checks (not registered, except S3 as written) |
| `data/prior_work_search.csv` | every prior-work search, with time and number of results (GitHub owners withheld) |
| `data/raw/`, `work/`, `private/` | git-ignored: downloaded files, intermediate panel, scratch, the review. Never published |

## How to run

Python ≥ 3.10 with `numpy`, `scipy`, `openpyxl` and `xlrd` (pinned in `requirements.txt`; `run.sh`
creates `.venv/` if it is missing).

```bash
bash scripts/run.sh fetch   # ~7 MB from poderjudicial.es and administraciondejusticia.gob.es, 5 s between CGPJ requests
bash scripts/run.sh         # tests, build, data-quality checks, analysis, headline check; offline, ~30 s
```

`fetch` refuses a file whose SHA-256 differs from the vintage registered in PROTOCOL.md §3.3: the
CGPJ replaces its files in place, and a changed file is a different vintage. After the Q2-2026
release the CGPJ may replace the «1T-2026_revisado» series in place, as it did with 3T-2024 «V2». In
that case `fetch` reports the file as changed and the locked vintage can no longer be downloaded
from the CGPJ. Seeds are fixed, but the last digits can differ between environments: on 22 December
2026 a full `run.sh` with the Q2-2026 files in `data/raw/` stopped at `scripts/q2.py`, because the
regenerated prediction file was not byte-identical to the frozen one. No published figure changes
(`METHOD.md` §14).

## Licences

- Code (`scripts/`, `tests/`): Apache-2.0, see [`../../LICENSE`](../../LICENSE).
- Our data and text: CC BY 4.0, see [`../../LICENSE-DATA`](../../LICENSE-DATA).
- Source data are official statistics of the Consejo General del Poder Judicial
  (poderjudicial.es, «Efecto de la crisis en los órganos judiciales», «Lanzamientos por partidos
  judiciales», «Población por partido judicial») and a list of court name changes published by
  the Ministry of the Presidency, Justice and Relations with the Cortes
  (administraciondejusticia.gob.es).
- **Reuse terms are not verified.** On 4 October 2026 the CGPJ's legal-notice page contained only
  «No hay información disponible». Its last archived text (Internet Archive, 14 November 2025) is
  about the case-law database only: «Las resoluciones judiciales que integran la base de datos
  “Jurisprudencia” se difunden a través de este portal …». We found no terms covering the
  statistics files.
- We do not re-host the source files; `data/` holds the figures we derived from them, attributed to
  their publishers.
- None of these bodies endorses this study.

Cite as: EasyxLab (2026). Recorded evictions in Spain in early 2026, the lowest first quarter since the
series began in 2013, and the court reform: a pre-registered test. Study S12. EasyByte Hub S. Coop. Mad. https://github.com/easybytehub/easyxlab

---
EasyxLab · a research lab by [EasyByte](https://easybyte.es)
