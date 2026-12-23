<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/readme-banner-dark.png">
  <img alt="EasyxLab · a research lab by EasyByte" src=".github/readme-banner.png" width="100%">
</picture>

# EasyxLab — studies

<img alt="EasyxLab study" src=".github/badge-study.svg">

Original research by EasyxLab, the research lab of [EasyByte Hub S. Coop. Mad.](https://easybyte.es), a worker cooperative of software developers in Spain. Each study measures something practitioners usually take on faith, publishes its method and reproducible scripts, and releases its aggregated data.

| study | question | headline |
|---|---|---|
| [S2](studies/s2-spoofed-ai-crawlers/) | How much traffic that claims to be an AI or search crawler is real? | 39.2% of 16,536 claims on three small sites were spoofed, almost all on one of them; for user-initiated fetchers (ChatGPT-User, Claude-User, Perplexity-User…) 67.8%. |
| [S3](studies/s3-ai-marks-survival/) | Do the machine-readable labels used to meet EU, Californian and Chinese rules on AI-generated images, video and audio survive ordinary re-saving, resizing or conversion? | All 124 times we re-saved, resized or converted a signed image, video or audio file with common open-source tools (124/124), they removed its embedded content credential, the signed record that can label it AI-made, even with the "keep metadata" options we tried. The other two labels we tested, the IPTC term and the Chinese AIGC field (as open-source implementations write it), are stored in XMP metadata and survived only where the tool kept it: by default in ImageMagick, only with an explicit option in sharp and Pillow, never in `next/image` or ffmpeg. Online platforms were not tested. |
| [S7](studies/s7-aio-spanish-regulation/) | Do Google's AI Overviews and AI Mode keep up with Spanish rule changes? | Judged against the consolidated law in force on 2 October 2026, 12 of 240 AI Overview answers (5.0%) and 13 of 291 AI Mode answers (4.5%) on 27 rules (26 recently changed, one control) were outdated or wrong. |
| [S11](studies/s11-str-registration-numbers/) | Do the registration numbers on Airbnb listings exist in the official registries? | In the June 2026 snapshots, in five Spanish areas with an open registry, 2,066 of 31,222 active listings showing a well-formed tourist-dwelling number (6.6%) showed one we could not trace to any registered dwelling; a further 557 (1.8%) showed a registered dwelling written in a recognisable wrong form. |
| [S12](studies/s12-eviction-statistics/) | Did evictions in Spain really fall by almost half in early 2026, or did the court reform change how they are counted? | Spain's judiciary reported 4,005 evictions carried out in January–March 2026, 45.4% fewer than a year earlier. The fall coincides with a change in who counts them, documented in its own forms; a test registered before it was run is inconclusive on whether that change explains it. |
| [S16](studies/s16-eu-press-tdm-reservations/) | Do European news sites reserve their content from text and data mining in a way that an AI crawler can read, whatever its name? | Of 1,355 EU news sites where we tried every channel open to us, 557 block at least one AI crawler by name, but 480 of those (86.2%) state no reservation in a form we count as addressed to any crawler; at least 84 of the 480 state one only in `robots.txt` comments, in a label the current IETF draft dropped or in the non-standard `noai`. Only 98 (7.2%) state a reservation addressed to any crawler, whatever its name, 11 of them by closing the whole site to unnamed crawlers. |
| [S19](studies/s19-dana-flood-mapped-vs-observed/) | How many dwellings inside the mapped outline of the October 2024 flood in Valencia (the DANA) lay outside the official flood maps? | Of 84,789 dwellings inside the EU's Copernicus outline of the October 2024 Valencia flood, 43,359 (51.1%) lay outside every official river-flood map we could read (the State's zone polygons were not available, so the share may be too high), and 1,776 were in buildings dated 2017–2024. Across two flood outlines and three counting rules, the share outside is 39–62%. Counts of exposure, not of illegality. |
| [S20](studies/s20-recovery-plan-housing-commitments/) | What did Spain commit to the EU on social housing in exchange for recovery funds, and how did that change? | Spain first committed to the EU to complete 20,000 new dwellings for social rental or at affordable prices; the August 2026 proposal asks for 15,718 under «Construction or rehabilitation», with no completion requirement stated, as since December 2025. In the same proposal Spain's social-housing loan line at the state bank ICO is 85.8% below its 2023 commitment (81.3% below in the version adopted in January 2026). |
| [S21](studies/s21-golden-visa-end/) | Did purchases by foreign non-residents fall after Spain ended its golden visa? | The end of the golden visa (3 April 2025) coincided with a fall in foreign non-resident purchases in Madrid and Barcelona (−35.9%, from 2,651 to 1,699, against −8.5% elsewhere), but the tests fixed in advance do not support attributing it to the repeal; an out-of-sample test was pre-registered for MIVAU's 2026Q3 release, scheduled for 16 December 2026, and had not been run by 22 December 2026. |
| [S22](studies/s22-homeless-shelter-record/) | What does the +57.5% record in Spain's 2024 survey of centres for homeless people measure? | 81.3% of the 2022–2024 increase in occupied places held by adults (mean of two days; 21,684 → 34,145) is in centres INE classes as specialised in immigrants; outside them the rise per centre was +4.7%. In the record year INE moved its definition of homelessness to the ETHOS typology and added to its questionnaire a specialisation item that the 2020 and 2022 questionnaires do not have. |
| [S23](studies/s23-public-housing-stock/) | How much public housing does Spain have, and where do the shares quoted for it come from? | Spain's regions and municipalities let 318,000 dwellings in the Ministry's 2023 survey, 1.7% of households; about a fifth of the count is extrapolated by population. Official texts' 2.5–3.5% shares equal the share of households renting below market price, whoever the landlord, and no legally required inventory of the State's own stock was found by any route open to us. |
| [S24](studies/s24-youth-rent-burden/) | What do young tenants in Spain pay, and why did a smaller share of them live in households spending over 40% of their income on housing? | In 2025, 31.5% of people aged 18–34 in Spain who had left home and rented at market price lived in households that spent over 40% of their disposable income on housing, against 42.7% in 2021; their median rent was €630 a month. Older tenants' overburden fell about as much; for the young, that the fall reflects who leaves home cannot be ruled out. |

**The full papers are published at [easybyte.es/lab](https://easybyte.es/lab/studies/)**, in HTML and PDF. This repository holds what is needed to check and reproduce each study: its abstract, method, verification, scripts and aggregated data.

## Withdrawn studies

S1 (conformance of open-source Verifactu implementations) and S6 (provenance marks on AI-generated images in Wikimedia Commons) were withdrawn on 5 October 2026. A review of every study found errors in how several of their figures were counted: mixed units and denominators. S13 (the rush to register tourist dwellings before 3 April 2025) was withdrawn the same day, because several of its readings of the data went further than the data allow.

S4 (drug names in Wikidata), S5 (attestations on PyPI and npm), S8 (what a machine can verify on Spain's public-sector websites), S10 (NeTEx timetables on European national access points), S14 (energy labels in property sales announced in Spain's Official Gazette), S15 (MiCA crypto-asset white papers), S17 (high-value datasets on data.europa.eu) and S18 (immutable releases in GitHub Actions workflows) were withdrawn on 14 October 2026. EasyxLab keeps published only the studies it can verify again in full each time a source they cite changes. These eight were not on the home page, had not been reread in full since 5 October 2026 and will not be maintained.

None of these eleven studies is published any longer, and they should not be cited.

## How these studies were made

The studies were run by AI agents supervised by EasyByte: collection, classification, analysis and drafting. Every paper was then checked by an independent AI reviewer, which recomputed the figures from the data, verified each quotation against its source and re-ran the scripts where feasible. Each paper has an "Automation and review" section stating exactly what was automated. The point of publishing the scripts and data is that anyone can check the results.

## Competing interests

EasyByte develops [verifactu-lint](https://github.com/easybytehub/verifactu-lint) and offers commercial Verifactu services. EasyByte also develops [ai-mark-lint](https://github.com/easybytehub/ai-mark-lint), which automates the before/after comparison in S3. It develops [attest-lint](https://github.com/easybytehub/attest-lint), which warns when a dependency pinned in a lockfile stopped publishing PEP 740 attestations on PyPI, or when its Trusted Publisher changed. The sites in S2 are EasyByte's own and are anonymised as Site A, B and C.

## What is not here

- **Raw access logs** (S2) are not redistributed; S2 publishes aggregates only, with no IP addresses.
- **Third-party material** keeps its own terms: each study's README states what it redistributes and under which licence, and what it does not redistribute.
- **No study edited, uploaded or reported anything to a third-party site.**

## Licences

- **Code** (`scripts/`, `tests/`): Apache-2.0, see [LICENSE](LICENSE).
- **Our data, fixtures and text:** CC BY 4.0, see [LICENSE-DATA](LICENSE-DATA). Third-party material keeps its own licence, stated in each study's README.

Cite a study as: *EasyxLab (2026). [title of the study]. Study Sn. EasyByte Hub S. Coop. Mad. https://github.com/easybytehub/easyxlab*.

---

EasyxLab · a research lab by [EasyByte](https://easybyte.es)
