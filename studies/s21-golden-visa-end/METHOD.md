# S21 — Method

*EasyxLab · study S21 · status: working draft, not peer-reviewed*

This file holds the analysis plan (§1), frozen, by our own record (§9.8), before any of its
measures were computed; the sources (§2), access (§3) and every later deviation (§9). The plan was written after the scout's
pilot (report K1) was known: the four-quarter sums for Madrid, Barcelona, Valencia, Málaga,
Alicante, Baleares and Spain, and the Madrid and Barcelona quarterly counts for 2023–2026. We
recomputed those and they match. Nothing else in §1.3–§1.9 had been computed. The in-sample
tests are therefore not blind. The only blind test is the pre-registered prediction for the third
quarter of 2026 (§1.9, `PREDICTIONS.md`).

<!-- FROZEN-PLAN:BEGIN -->
## 1. Analysis plan (frozen)

### 1.1 Data and unit

- MIVAU table 1.6, «Número de transacciones inmobiliarias según residencia del comprador», one
  sheet per quarter from 2007Q1 to 2026Q2 (2026Q2 provisional), 52 provinces. Groups: Spanish
  residents (`res_es`), foreign residents (`res_fx`), Spanish non-residents (`nres_es`), foreign
  non-residents (`nres_fx`), all buyers (`total`). Outcome: `nres_fx`.
- Unit: province × quarter. The 18 provinces with at least 100 foreign non-resident purchases
  in the baseline window B are analysed one by one. The other 34 are pooled into one unit,
  «rest pooled», so that the 19 units cover all of Spain.
- Definitive data only (to 2026Q1) for estimation. 2026Q2 is provisional and is reported apart.

### 1.2 Dates and windows

- Announcement: 8 April 2024 (La Moncloa). First quarter after it: 2024Q2.
- Announcement of the tax of «hasta el 100 %» on non-EU non-resident buyers: 13 January 2025,
  inside 2025Q1. It has no legal text.
- Repeal in force: 3 April 2025 (LO 1/2025, DF 21.ª and DF 38.ª.1). First quarter after it: 2025Q2.
- Windows of four quarters, so that seasonality cancels:
  - B, baseline: 2023Q2–2024Q1;
  - A, anticipation: 2024Q2–2025Q1;
  - P, post: 2025Q2–2026Q1.

### 1.3 Measures for the two cities

- Treated: Madrid and Barcelona pooled («core two»), and each one. Comparison: Spain without
  Madrid and Barcelona («rest»).
- **Rush:** A/B. **Fall net of the rush:** P/B (primary). **Fall from the rush:** P/A (the
  scout's measure, reported for comparison).
- Relative change: (treated ratio) / (rest ratio) − 1, on the same windows.
- Within-province placebo groups: the same measures for foreign residents, Spanish
  non-residents and Spanish residents. The repeal applied only to buyers who wanted a residence
  permit, so these groups should not show the same pattern.
- Excess and deficit, in purchases: rush excess = A − B × (rest A/B); deficit = B × (rest P/B) − P.

### 1.4 Placebo dates

- The same windows are moved to every earlier announcement quarter a from 2008Q1 to 2022Q2 (B =
  a−4…a−1, A = a…a+3, P = a+4…a+7), so that every placebo window ends before 2024Q2: 58 dates.
- For each date: the core two's relative rush (A/B), relative fall net of rush (P/B) and
  relative fall from the rush (P/A), against the rest.
- p-value: the share of placebo values at least as extreme as the real one, counting the real
  one (smallest attainable p = 1/59). Also over a spaced subset, one date every four quarters
  (15 dates, smallest p = 1/16), because consecutive windows overlap.
- One-sided: upper for the rush, lower for the falls.

### 1.5 Event study and difference-in-differences across provinces

- **Exposure, primary (as required by the brief):** the foreign non-resident share of all
  purchases in the province, 2019Q1–2023Q4.
- **Exposure, secondary:**
  - core two (Madrid and Barcelona = 1);
  - the official six provinces that concentrated 90% of the authorisations (Council of
    Ministers, 9 April 2024);
  - high-value share: transactions of €600,000 or more over all free-market transactions in table
    1.7, first quarters of 2021 and 2022 pooled. That is the closest pre-period measure of the
    segment above the €500,000 threshold.
- **Event study:** log `nres_fx` by unit and quarter, 2019Q1–2026Q1. Fixed effects for unit ×
  quarter-of-year and for quarter. Interactions of the exposure with each quarter, the four
  quarters of B being the reference. WLS weighted by the unit's B count, with standard errors
  clustered by unit (CR1). Unweighted as robustness.
- **Window DiD:** for each unit, Δ = log(P) − log(B) (and log(A) − log(B), log(P) − log(A)),
  regressed on the exposure, weighted by B. Inference by permuting the exposure across the 19
  units (9,999 draws) and by HC1 standard errors.
- **Triple difference:** the same with Δ(`nres_fx`) − Δ(`res_fx`) in each unit.

### 1.6 Price segment

- Table 1.7 gives free-market transactions by value band, for all buyers, one first quarter per
  file. We have the first quarters of 2021, 2022, 2025 and 2026.
- Measure: change from 2025Q1 (anticipation) to 2026Q1 (post) in transactions of €600,000 or
  more, against transactions under €450,000, by province. Then the same for Madrid and Barcelona
  against the rest.
- The test is a bound: the purchases lost by foreign non-residents in Madrid in one quarter are
  compared with the change in that quarter's high-value count. Table 1.7 does not separate
  buyers, so this is descriptive.

### 1.7 Currency

- ECB reference rates, quarterly averages, of USD, GBP and CNY per euro (the currencies of three
  of the four main golden-visa nationalities). Change between B and P.
- The pre-period elasticity of the core two's relative non-resident purchases, log(core two) −
  log(rest), to an equal-weighted log index of the three rates, estimated over 2010Q1–2024Q1 with
  quarter-of-year dummies. The implied currency-driven change from B to P is compared with the
  observed change.

### 1.8 What cannot be separated, stated in advance

- The repeal and the 13 January 2025 tax announcement hit the same buyers within one quarter of
  each other. The geography (§1.5) and the price segment (§1.6) can show where the fall sits, but
  not apportion it between the two.
- MIVAU does not separate buyers from inside and outside the EU. If no open source does, the
  outcome mixes EU buyers, who were never affected, into the denominator of every ratio.

### 1.9 Out-of-sample prediction (`PREDICTIONS.md`)

- MIVAU publishes 2026Q3 on 16 December 2026 (PEN 2026 calendar). Before then, `PREDICTIONS.md`
  is committed with predictions for each of the 19 units.
- Model: relative level r(u, t) = log `nres_fx`(u, t) − log `nres_fx`(Spain without u, t), fitted
  over 2019Q1–2026Q1 with unit × quarter-of-year effects, one shift for A and one for P.
  - Prediction for 2026Q3: the unit's third-quarter effect plus its post shift.
  - 90% interval from the empirical 5th and 95th percentiles of the unit's pre-period residuals.
- Pre-registered tests:
  - the number of the 19 units whose realised r falls inside its interval (about 17 expected);
  - for Madrid and Barcelona, that r stays below the pre-announcement third-quarter level (no
    rebound);
  - counts, conditional on the realised national total.
<!-- FROZEN-PLAN:END -->

## 2. Sources

The sources the scripts read were downloaded on 2026-10-04 with `scripts/fetch.py` and
`scripts/fetch_portugal.py`; legal texts read later are dated where they are cited, in the table
(5 October 2026), in §9.13 and in §10 (22 December 2026).
`data/sources.json` gives each URL and the SHA-256 of every file kept in `data/raw/`.

| source | host | what we used | licence or terms as stated |
|---|---|---|---|
| MIVAU, «Transacciones inmobiliarias», tables 1, 1.1, 1.5, 1.6, 1.7, 3.1, 3.2, 3.3 (release of 1 Oct 2026; workbooks saved 25–29 Sep 2026) | apps.fomento.gob.es (`/BoletinOnline2/sedal/*.XLS`) | table 1.6, purchases by buyer residence and nationality, 78 quarterly sheets, 2007Q1–2026Q2; table 1.7, free-market purchases by value band (one first quarter per file); tables 1.1 and 3.1, counts and values of free-market purchases | CC BY 4.0 (datos.gob.es catalogue entry «Transacciones inmobiliarias de vivienda», «Condiciones de uso: …CC_BY_4_0») |
| Same workbooks, earlier releases | web.archive.org (`id_` raw captures found with the CDX API) | table 1.6 of 30 May 2023 (to 2022Q4) and 6 Oct 2025 (to 2025Q2); table 1.7 for 2021Q1, 2022Q1 and 2025Q1 | as above |
| INE, Inventario de Operaciones Estadísticas, operation 25003 | www.ine.es | source: «Documentación administrativa del Colegio General del Notariado»; unit: «Transacciones de viviendas recogidas ante notario a través de escritura pública» | INE legal notice |
| Calendar of the Programa anual 2026 of the Plan Estadístico Nacional (PDF, image-based; read on screen and by OCR) | www.ine.es | p. 24: «Estadística de Transacciones Inmobiliarias», PEN 9198: 11 March (T4/25), 11 June (T1/26), 1 October (T2/26), 16 December (T3/26) | — |
| INE, ETDP results page | www.ine.es | the six table families; none by buyer nationality or residence | — |
| ECB Data Portal, EXR.Q.{USD,GBP,CNY}.EUR.SP00.A | data-api.ecb.europa.eu | quarterly averages of the reference rates | ECB reuse with source |
| Statistics Portugal (INE), indicators 0012785 and 0012786 | www.ine.pt (JSON API) | transactions of family dwellings, number and value, by buyer's tax domicile (national territory, EU, other countries), 2009Q1–2026Q2. The split by domicile exists only at national level; regional cells are «x», «Dado não disponível» | INE (Portugal) terms: reuse with source |
| BOE: LO 1/2025 (original and consolidated, and its «Referencias posteriores»); Ley 14/2013 (consolidated, and the 2015 wording of arts. 63–64); TRLITPAJD (consolidated to 21 Mar 2026); RDL 26/2026; Catalan DLeg 1/2024 (consolidated and 2024 wording of art. 641-1; its «Referencias posteriores», read on 5 Oct 2026, list a further amendment of art. 641-1 by Ley 11/2026 of 9 July 2026, which the law's text in DOGC 9706 (read on 5 Oct 2026 at www.boe.es/ccaa/dogc/2026/9706/f00001-00146.pdf, SHA-256 569eb43a1bc5478c761ddaaf5879f820eee6fd88aa3d15f84ad7713b0c1d5793, art. 37.6–37.7; not archived) limits to paragraphs 5.a and 6, not the scale); Madrid DLeg 1/2010 | www.boe.es (and its open-data API for searches) | literal texts, grepped | BOE legal notice |
| La Moncloa: 8 Apr 2024 (announcement), 9 Apr 2024 (Council of Ministers reference), 13 Jan 2025 (tax announcement), 29 Sep 2026 (Council of Ministers reference) | www.lamoncloa.gob.es | literal quotes | — |
| Government of Portugal, Council of Ministers communiqué of 16 Feb 2023 | portugal.gov.pt | literal quote | — |
| idealista/news, golden-visa topic page and two articles | www.idealista.com | the legislative timeline; permits January–October 2024 from a parliamentary answer as quoted by Europa Press | quoted only |
| Prior work: OpenAlex, Crossref, Banco de España (sitemaps and two PDFs), EUR-Lex | api.openalex.org, api.crossref.org, www.bde.es, eur-lex.europa.eu | metadata, abstracts, two BdE documents read | — |

**Reading table 1.6.** Each sheet has the columns TOTAL · Residentes (Total, Españoles, Extranjeros,
No consta) · No residentes (Total, Españoles, Extranjeros, No consta) · No consta. The parser
checks the header and the identities (groups add up to totals, provinces add up to Spain). In
the current release they hold everywhere except two cells of 2009Q4: the national total and
Toledo's total. Neither is used. Sheets marked «(**)» are provisional; only 2026Q2 is.

**Revisions.** In the quarters kept in `data/vintages.csv` (from 2021Q1), the releases of 30 May
2023 and 6 October 2025 differ from the current one only in their last, provisional quarter
(2022Q4 and 2025Q2). For example, 2025Q2's national count of foreign non-resident purchases went
from 13,545 to 13,536. Over 2021Q1–2025Q2, Madrid's and Barcelona's sums of foreign non-resident
purchases differ by at most 4.

## 3. Access: User-Agent, rate, robots.txt

- User-Agent `EasyxLab-research/1.0 (+https://github.com/easybytehub/easyxlab)` on every request.
- At most one request per second per host, on a clock shared by all processes. Every request is
  logged in `work/fetch_log.jsonl`.
- robots.txt is read under RFC 9309 before every request. 2xx: parsed. 4xx: no restriction.
  5xx or network error: complete disallow.
- 214 requests went to 38 hosts. Most went to api.openalex.org (32), www.ine.pt (21),
  web.archive.org (20), www.boe.es (16), www.ine.es (13) and apps.fomento.gob.es (11).
- A reproduction from a clean copy (§9.7) sent about 60 more, logged in that copy.
- www.pgdlisboa.pt has no robots.txt (404, no restriction under RFC 9309).
- The reviewer's own requests, sent with User-Agent `EasyxLab-review/1.0`, are not in this log.
- robots.txt stopped three more before they were sent. Two went to repositorio.bde.es and one to
  servicios.ine.es; both robots.txt files were unreachable, which counts as disallow-all.
- **The rate rule was broken four times.** In each case a robots.txt request followed a redirect
  0.58–0.72 s after the previous request to the same host (consejodetransparencia.es,
  extranjeros.inclusion.gob.es, data-api.ecb.europa.eu, www.portugal.gov.pt).
- **Blocked, not bypassed.** These hosts answered 403 to our User-Agent: www.mivau.gob.es,
  www.inclusion.gob.es and extranjeros.inclusion.gob.es (the investor-permit statistics),
  www.congreso.es (the bills; this check is not in `work/fetch_log.jsonl`), elpais.com,
  www.eleconomista.es and www.transparency.org. html.duckduckgo.com answered with a
  challenge page. We used neither archived copies of these hosts nor any other route around them.
- **www.ine.pt** answers 403 to robots.txt itself. RFC 9309 treats a 4xx as "no restrictions", and
  the JSON API answered normally.
- **Rate-limited or failing.** api.gdeltproject.org (429) and api.crossref.org (429, once). The ECB
  Data Portal answered 504 now and then. `fetch.py` retries server errors three times, 30 s apart.
- **robots.txt and the law.** We respected robots.txt to the legal minimum: wherever it can work as
  a reservation of text and data mining on content we analyse (Directive 2019/790 art. 4(3);
  TRLPI art. 67). In practice we followed it everywhere.
- **Notariado and Registradores.** The Notariado's statistics portal forbids reproduction, and
  Registradores' site blocks us with a firewall. We used neither.
- **WebSearch.** Open web search was not available to us: the one attempt (html.duckduckgo.com,
  4 October 2026) met a challenge page and returned no results.
  Discovery went through OpenAlex, Crossref, sitemaps and one outlet's topic page.

## 4. Definitions

- **Foreign non-resident purchase:** a notarial purchase deed of a dwelling whose buyer is not
  resident in Spain and is not Spanish (table 1.6, «No residentes · Extranjeros»). The table
  counts transactions, not buyers. It does not give the buyer's country or the price.
- **Province:** the dwelling's province. Ceuta and Melilla are separate provinces.
- **Unit:** each of the 18 provinces with at least 100 foreign non-resident purchases in B, plus
  the other 34 pooled into one unit («RP»).
- **Relative change:** (treated P/B) / (comparison P/B) − 1, in percent. The comparison is Spain
  without Madrid and Barcelona unless stated.

## 5. Statistics

- Placebo dates: one-sided rank p-values counting the real value, with smallest attainable p
  1/(n + 1) (`s21lib.rank_p`).
- Event study and window DiD: weighted least squares with fixed effects absorbed by alternating
  projections. Standard errors are clustered by unit (CR1), or HC1 for the cross-section
  (`s21lib.wls_fe`). With 19 units the clustered errors are unreliable, so inference on exposures
  uses permutations of the exposure across units (9,999 draws, seed 21). With two treated units
  out of 19, the smallest attainable two-sided p for the core-two indicator is 1/171 ≈ 0.0058.
- Poisson intervals for count ratios capture sampling noise only.

## 9. Deviations from the frozen plan, and additions

§9.1–§9.8 were made on 2026-10-04, §9.9–§9.10 on 2026-10-05, §9.11 on 2026-10-15, §9.12 on
2026-10-19 and §9.13 on 2026-12-22, all after the frozen plan's measures had been computed.

### 9.1 History of the two cities' share (added)

The event study showed that the core two's level relative to other units was 0.3–0.5 log points
below B throughout 2020Q3–2022Q4 (`data/event_study.csv`). The plan's baseline year B was
therefore not typical. We added the two cities' share of Spain's foreign non-resident purchases
by period, 2014–2026 (`data/history_shares.csv`).

### 9.2 Placebo dates without pandemic windows (added)

The most negative placebo values come from dates whose windows cover 2020–2021. We recomputed
the p-values over the 41 dates whose windows do not touch 2020Q1–2021Q4.

### 9.3 Sharpness of the break (added)

We measured the change in log(core two) − log(rest) from 2025Q1 to 2025Q2. It is compared with
the same change in every year since 2007 (19 values) and with all quarter-to-quarter changes (76).

### 9.4 Portugal (added)

The plan did not specify the Portuguese comparator. We found the INE (Portugal) indicators after
freezing and added:
- windows B = 2022, A = 2023Q1–Q3 (against 2022Q1–Q3), P = 2023Q4–2024Q3;
- the contrast of non-EU-domiciled against EU-domiciled buyers;
- placebo end dates, of which only five fit in the series, so no p-value is interpreted.

The dates first came from the government's communiqué of 16 February 2023 and from Lei 56/2023.
The review found that the communiqué does not mention the permits, and that the right Portuguese
event is the one of 1 January 2022 (§9.7). Both laws were then read in the consolidated texts of
the Procuradoria-Geral Distrital de Lisboa. The October 2023 contrast is kept as secondary,
without its A window.

### 9.5 Pre-registration test 2b (added before the first commit of PREDICTIONS.md)

The plan's «pre-announcement third-quarter level» was implemented as the fitted average of the
2019–2023 third quarters. That average includes the 2020–2022 trough, which makes the no-rebound
test weak: Madrid's predicted share, 1.25%, is barely below it (1.35%). We added a second
benchmark, each city's share in 2023Q3 (2.00% and 3.09%). The plan's version is kept.

### 9.6 Sources not in the plan

- Regional purchase taxes for Madrid and Catalonia (BOE consolidated texts).
- The Government's housing decree-law of 29 September 2026.
- Secondary permit counts (a parliamentary answer quoted by Europa Press).

They are context and enter no estimate.

### 9.7 Changes after the independent review (2026-10-04)

An independent agent reviewed the study. Every major item was
applied:

1. **Selection.**
   - Madrid and Barcelona were chosen after the pilot, so their contrasts are now labelled
     exploratory.
   - The abstract leads with the tests fixed independently of the pilot: the six provinces, the
     share exposure and the high-value exposure.
   - The binary-exposure p (0.0058) and the triple-difference p (0.021) are reported as
     descriptions.
2. **Placebo dates.**
   - The planned p (0.051) and the spaced p (0.125) lead.
   - Added: the five fully non-overlapping dates (2010Q2, 2013Q2, 2016Q2, 2019Q2, 2022Q2). The
     smallest attainable p is 1/6 ≈ 0.17, and the real value reaches it.
   - The pandemic-free p (0.024) is labelled post hoc.
3. **The 2025Q2 break.**
   - Added: the euro's quarterly moves against the dollar and the yuan, from `data/fx_quarter.csv`.
     In 2025Q2 they were the largest of the 2007–2026 sample, +7.7% and +7.1%.
   - Added: the statement that a break after a deadline cannot tell the end of a rush from a fall
     in demand.
4. **Currency.**
   - Added: the Durbin–Watson statistic of the levels regression (0.49), and regressions in
     four-quarter and one-quarter differences (+0.07 and +0.33, both about zero).
   - Removed: the «upper bound».
5. **Portugal.**
   - Added: the 1 January 2022 event (DL 14/2021, read literally), with its quarter-to-quarter
     changes and annual sums.
   - The October 2023 contrast is now secondary.
6. **Prior work.** The press items found by the reviewer are cited, the false sentence «has not
   been measured» is removed, and the novelty claim is narrowed.
7. **Pre-registration.** See §9.8.
8. **Abstract.**
   - The baseline-year numbers (Madrid's 614 against 609 in 2019; −22% against 2018–2019) are in
     the abstract.
   - «only there was the fall large» is removed.

Minor items applied:
- Catalonia's tax applies to second-hand homes only, and the decree was published on 26 March
  2025.
- «Including family members» is marked as our inference.
- Madrid's within-territory price contrast is about 3 points (about 90 purchases), not 7.
- Madrid's foreign residents had their own smaller rise and fall.
- Ley 20/2022 as a caveat on the Spanish non-resident placebo.
- The quote «hasta el 100%» now matches the source.
- The check's coverage is described accurately.

The computations of items 2–5 are in `scripts/analyse.py` (`post_review`, `portugal_2022`) and
`data/summary.json` → `post_review`.

**Reproduction from a clean copy.** Before the review, a copy without `data/raw/` or derived CSVs
was rebuilt from public sources:
- the first attempt failed on an ECB 504;
- `fetch.py` now retries;
- the second attempt gave `data/` byte for byte.

### 9.8 Pre-registration, after the review

`PREDICTIONS.md` was first committed on 4 October 2026 (22:20 CEST) in EasyxLab's private research
repository (commit 204bcf6, not in the public repository), before the review. A dated «Deviations»
section was appended to it, before the release of 16 December 2026:
- **Test 2** is respecified. A rebound now means a realised share above the upper end of the 90%
  interval. The old benchmark lay inside Madrid's interval.
- **Test 2b** is replaced by a further-fall test (below the lower end). The old 2b could fail only
  with a 45–60% rebound.
- **Test 3**, which had no criterion, is removed.

The scored values are frozen in `data/predictions_2026Q3_frozen.csv`. `scripts/predict.py` writes
it only if it is missing, and `evaluate` refuses to score it if its SHA-256 differs from
`data/freeze.json`. That file also holds the SHA-256 of the plan block above.

The «Deviations» section is the only change since that first commit: lines 1–58 are
byte-identical to 204bcf6, checked in the private repository. In public, the earliest snapshot we
know of that holds the file is commit 4940e56c59bf9a61e3448b335e98b279822bbf4a of
github.com/easybytehub/easyxlab (5 October 2026, 11:50 UTC), reachable by its SHA; there
`PREDICTIONS.md`, the plan block and `data/predictions_2026Q3_frozen.csv` are byte-identical to
this version. Its status line, «not to be edited after its first commit», is part of the
registered text and is left as it was.

The freeze time of the plan, 19:09:48 UTC on 4 October 2026, is our own record. The plan block
and `data/freeze.json` were committed to the private repository in the same second as the
results (22:52:41 CEST that day), so the hash shows that the block has not changed since it was
published, not when it was written.

### 9.9 Changes after the second review (2026-10-05)

A second independent agent checked the published text against `data/`. No number changed. The
text changes are in [the paper](https://easybyte.es/lab/studies/s21/paper/) and `README.md`; the plan block and `PREDICTIONS.md` are untouched:
- the Portuguese comparison states its own relative figure: in 2022 non-EU purchases were 12.5%
  above 2021, 11.8% less than EU purchases, so «no lasting effect» was removed;
- 2025Q2 is the quarter in which the repeal took effect, not the quarter after it;
- the other buyer groups in the two cities «did not fall against the rest of Spain», with their
  figures, instead of «moved like the rest»;
- the tax announcement «had not become law by 4 October 2026», instead of «never»;
- «every number can be rebuilt» is tied to the release of 1 October 2026 and `data/sources.json`;
- process notes the reader cannot check were removed (session budget, the internal review file),
  and a typo inside a quotation, an artefact of the page's markup, was corrected.

### 9.10 Changes after a further review (2026-10-05)

No number changed, and the plan block and `PREDICTIONS.md` are untouched:
- README and paper say where they present the group that Madrid and Barcelona are the provinces,
  called "the two cities" for short;
- the heading on the other buyer groups in paper §5.2 gives their largest relative fall (Spanish
  residents, −3.7%) instead of «moved roughly like the rest», which §9.9 had missed, and so do
  the paper's abstract and the README;
- two more process notes the reader cannot check were removed or reworded in this file.

### 9.11 Changes after the reread of 15 October 2026

The plan block and `PREDICTIONS.md` are untouched. Two sentences were wrong: the general market
(below) and, in the paper, «Its B share (1.78%) was the highest it had ever had» (under «Text»):
- «The general market fell little» (README): from B to P, all purchases in the two cities rose
  14.1% (rest +15.6%) and Spanish residents' 15.6% (rest +20.1%). The relative figures, −1.3% and
  −3.7%, were right; the README now says the market rose, a little less than elsewhere, as the
  paper did.

Code (no published number changed; `data/` rebuilds byte for byte):
- `fetch.py` downloads the MIVAU workbooks every time, since MIVAU replaces them at each release.
  Before, a copy that already held them kept the release of 1 October 2026, and `evaluate`
  would have reported 2026Q3 as missing after 16 December 2026.
- `predict.py evaluate` exits 1 after the release date if `data/` still lacks 2026Q3, and asks for
  a new fetch. `tests/test_predict.py` covers this and scores a simulated 2026Q3.
- `build.py` records in `data/sources.json` the day (UTC) table 1.6 was downloaded, instead of a fixed
  date, and the Last-Modified header only for the release of 1 October 2026.
- `check_headlines.py` also checks the high-value row, the unweighted planned tests, the general
  market and the Madrid-only buyer groups.

Text:
- the abstracts give the unweighted six-province check (−0.15, p = 0.025) beside the primary
  weighted one, and say that the «no other buyer group fell by more than 3.7%» bound is for the
  two provinces pooled (in Madrid alone, foreign residents fell 9.0% and Spanish residents 9.1%
  against the rest);
- the tax announcement is dated 15 October 2026 and the decree-laws of 6 October are named;
- Madrid's B share (1.78%) is higher than in any year before 2023, not the highest ever (2023:
  1.82%);
- the pre-registration record says which commits are private and which public copy can be
  checked (§9.8); `data/freeze.json` gains two keys that say the same, and its hashes are
  unchanged;
- the one web-search attempt is reported (§3).

### 9.12 Changes after the closing review of 19 October 2026

The plan block and `PREDICTIONS.md` are untouched, and `data/` is unchanged.

One number was wrong:
- over the 15 spaced placebo dates, the smallest attainable p, which is also the p of the fall from
  the rush, is 1/16 = 0.0625. The house rounding (decimal half-up) writes it 0.063, not 0.062
  (README placebo row, paper §5.3). `check_headlines.py` printed it with binary rounding, which
  gives 0.062, and so passed it.

Wording (no number changed):
- paper §5.1 and §6: the weighted planned geographic tests do not support a repeal effect, but the
  planned unweighted six-province check (−0.15, p = 0.025 from B to P; −0.22, p = 0.010 from A to P)
  points to it. «None of the planned geographic tests supports a repeal effect» was wrong, and so
  was «did not fall more than the rest» without saying in which test;
- the «no other buyer group fell by more than 3.7%» bound is from B to P; from A to P, Spanish
  residents fell 5.9% against the rest (README and paper abstracts, paper §5.2 and §6);
- the unweighted check weighs each of the 19 units equally, not each province: the 34 provinces
  with fewer than 100 foreign non-resident purchases in B are one unit;
- the real fall is more extreme than all five non-overlapping placebo dates, not one of them;
- MIVAU's value bands are «(450.001-600.000)» and «(600.001-750.000)», so the high-value count is
  of purchases over €600,000 and the low-value count of €450,000 or less. The frozen plan (§1.5,
  §1.6) says «€600,000 or more» and «under €450,000» and is left as written; the computation has
  always used the bands;
- in 2025Q1 the two cities together did not fall (837 against 824 in 2024Q4); Madrid alone went
  from 342 to 335;
- smaller: «Three qualifications» (paper §5.2); the dates of the later legal checks in the heading
  of paper §2; in Catalonia it is the general stamp-duty rate (1.5%) that did not change
  (Decreto-ley 5/2025 changed letter a of art. 642-1 and added the bonus of art. 642-6); the
  notarial and registry statistics, not the press, record the buyer's nationality; what
  `check_headlines.py` recomputes and what it reads (paper, «Automation and review»); this file's
  opening sentence, the dates of §9, the two wrong sentences of §9.11 and the download date of §2.

Code (no published number changed):
- `check_headlines.py` rounds with decimal ROUND_HALF_UP (`s21lib.half_up`, tested), as
  `tools/render.py` does. It also checks the other three rows of the placebo table of paper §5.3,
  and computes the five non-overlapping placebo values from the counts: rounding again the two
  decimals of `data/placebo_dates.csv` would give −9.5% for 2016Q2, where the value is −9.446%.
- `predict.py evaluate` prints with the same rounding.

The frozen table of `PREDICTIONS.md` rounds to two decimals shares that the frozen CSV holds at
three, so four of its cells differ by 0.01 from the share rounded once: Cádiz's predicted share is
1.23% (the table says 1.24), Granada's lower bound 0.85% (0.84), Asturias's predicted share 0.39%
(0.40) and Tarragona's 2023Q3 share 1.41% (1.42). The table is left as frozen. None of the four is
Madrid or Barcelona, and `evaluate` scores the CSV, which is unchanged. `check_headlines.py`
compares the table with the formatting that wrote it.

### 9.13 Changes after the legal re-read of 22 December 2026

The plan block and `PREDICTIONS.md` are untouched. No figure of the analysis changes; in
`data/summary.json` only the legal dates of the `text` block do.
- **The decree-laws of 6 October.** On 12 November 2026 the Diputación Permanente of the Congress
  validated Real Decreto-ley 29/2026 (BOE-A-2026-23755) and repealed Real Decreto-ley 28/2026
  (BOE-A-2026-23754), which was to take effect on 15 November.
- **The tax announcement** is now dated 22 December 2026. We read the consolidated ITP-AJD law and
  searched the text of Real Decreto-ley 30/2026 to 49/2026 for non-residents and non-EU buyers, and
  the titles of the BOE's daily summaries from 14 October to 22 December 2026 for new tax laws.
- **The out-of-sample test has not been run.** The release was due on 16 December 2026. On 22
  December `apps.fomento.gob.es` answered HTTP 503 to the workbook of table 1.6 and to the
  bulletin's pages, so we do not know whether 2026Q3 is out. A second attempt later that day got 503
  for every workbook. `bash scripts/run.sh fetch && bash scripts/run.sh evaluate` stays as
  registered.

## 10. What was not possible

- **EU and non-EU buyers in Spain.** MIVAU table 1.6 does not separate them, and neither does
  the INE's ETDP (its tables classify transactions by nature, title, regime, new or used, and
  whether the buyer is a person or a company). The Notariado and Registradores publish national
  EU/non-EU aggregates in press releases (paper §3). Registradores' site blocks us, the Notariado's
  portal forbids reproduction and its site reserves against AI input. The Portuguese split is
  national only.
- **Investor-permit statistics by province and year.** Inclusión's statistics answered 403 (not
  bypassed). The only official figures read are national ones from the Council of Ministers of 9
  April 2024. The secondary figures from a 2024 parliamentary answer cannot be reconciled with
  them: visas issued by consulates and authorisations granted in Spain are different counts.
  - The PEN 2026 calendar lists Inclusión's «Flujo de Documentos de Residencia Concedidos a
    Personas Extranjeras» (PEN 9870) for release by 31 December 2026, with 2025 data. It may give
    the post-repeal count of investor authorisations, if Inclusión opens it to us.
- **Price segment by residence.** Table 1.7 gives value bands for all buyers, one first quarter
  per file. The Internet Archive holds 2021Q1, 2022Q1 and 2025Q1 (and the live file 2026Q1), but
  not 2023Q1 or 2024Q1.
- **The tax announcement.** It cannot be separated from the repeal with quarterly data. Its legal
  status was last checked on 22 December 2026: no rule in the BOE, including Real Decreto-ley
  28/2026 to 49/2026 (§9.13).
- **Press data journalism.** Open web search was not available to us, and El País and
  elEconomista block us. The press items in paper §3 come from search snippets found by the
  reviewer:
  - El Periódico answers 406;
  - La Razón's robots.txt reserves its content against AI crawlers;
  - the Notariado's site carries «Content-Signal: ai-train=no, search=yes, ai-input=no».

  We cite them and did not read them.
- **Other local measures** in Madrid and Barcelona (tourist-flat plans, seasonal-let rules, the
  national short-let register) were listed but not verified against official texts.
