# S2 — Spoofed AI crawlers

*EasyxLab · study S2 · data as of 2026-10-02 · status: working draft, not peer-reviewed*

**Paper:** [easybyte.es/lab/studies/s2/paper/](https://easybyte.es/lab/studies/s2/paper/) · [PDF](https://easybyte.es/lab/studies/s2/paper.pdf)

## Abstract

Site owners can count "GPTBot", "ClaudeBot" or "ChatGPT-User" in their access logs as evidence
that AI systems read or cite them. The User-Agent is free text. We checked every request
claiming to be one of 26 AI or search crawler names (23 appeared; one is a client-side tool) on three small production websites
(16,536 requests in origin logs: one of 68 days and two of 7–9 days; plus a separate 30-day
Cloudflare edge view) against each
operator's own published verification method — IP-range JSON files, forward-confirmed
reverse DNS and, for Google-Extended, Google's statement that the token is never a User-Agent.
In the origin logs, **39.2% of the claims were spoofed** (44.1% on Site A, none on Site B, 9.1% on Site C;
44.2% of those that could be tested), 49.5% verified,
11.3% unverifiable or indeterminate (Amazon's lists were not applied). User-initiated fetchers, the names site owners may
read as an "AI citation" signal, were the worst group: 67.8% spoofed, and Claude-User,
Perplexity-User, MistralAI-User and DuckAssistBot were 0–4.2% genuine. Google-Extended, a token
Google says is never sent as a User-Agent, appeared 371 times. In the origin logs, all spoofing came from at most
51 addresses; 81% of spoofed requests came from cloud/hosting networks (one cloud provider's
customer space alone: 66%);
97% of spoofed requests came from sources that also probed for credential, configuration or admin paths
(`.env`, `config.json`, `service-account.json`) and 92% from sources that rotated through several operators'
identities. On the main site, at the CDN edge, the spoofed volume, as estimated by Cloudflare, was about three times what the origin logged; free-plan
defaults blocked 0.7% of it. We release `ai-bot-verify`, a dependency-free verifier for
nginx/Apache-style access logs. Its reports hold aggregates only: it refuses to write a report in which the client
IP address of any log line it could read appears as the log writes it. Its optional `--lookups` file does hold IP addresses.

**Competing interests:** the three sites are run by the authors' organisation, which also
publishes `ai-bot-verify`.

## Contents

| file | |
|---|---|
| [paper](https://easybyte.es/lab/studies/s2/paper/) (web) | paper-style draft (EN) |
| `METHOD.md` | data sources, verification rules with literal operator documentation, privacy |
| `scripts/ai_bot_verify.py`, `scripts/ai-bot-verify` | the verifier (Python ≥ 3.10, stdlib only) |
| `scripts/cf_declared_bots.py` | same checks on Cloudflare GraphQL analytics |
| `scripts/aggregate.py` | builds the study tables in `data/` |
| `scripts/cross_checks.py` | counts that need the raw logs or `data/raw/`, and the Amazonbot list applied afterwards (`data/cross_checks.csv`) |
| `scripts/prior_work.py` | the prior-work queries (`data/prior_work_search.csv`) |
| `scripts/summarize.py` | writes `data/summary.json`, the figures `claims.csv` checks (offline, from `data/`) |
| `scripts/run_study.py` | runs the pipeline except `prior_work.py`; reads the private site mapping; the edge pass needs `$S2_CF_ENV` |
| `tests/` | offline tests (`python3 -m unittest discover -s tests`) |
| `data/` | aggregated CSV/JSON only — no IP addresses |
| `data/raw/`, `private/` | git-ignored: raw logs, range-file cache, run logs, site mapping, withheld ASNs. Never published. |

## Quick use

```bash
scripts/ai-bot-verify /var/log/nginx/access.log* --site example.com --out results/
scripts/ai-bot-verify access.log --asn        # also ASN of non-verified sources (asks Team Cymru)
```

Verdicts: `verified` (in the operator's published ranges or passes FCrDNS), `spoofed`
(operator publishes a method and the IP fails it, or a robots-only token used as a UA),
`unverifiable` (we found no usable published method, or a client-side tool), `indeterminate` (method exists but could not be applied).

## Headline table (origin logs, three sites pooled)

| crawler | requests | % genuine (of testable) |
|---|---|---|
| Bingbot | 1,902 | 94.1 |
| Googlebot (Google's common crawlers) | 2,545 | 67.6 |
| ClaudeBot (incl. 136 requests named `Claude-Web` or `anthropic-ai`; 68.1 without them) | 1,808 | 63.0 |
| OAI-SearchBot | 1,566 | 56.9 |
| ChatGPT-User | 1,713 | 48.7 |
| GPTBot | 979 | 45.8 |
| PerplexityBot | 839 | 38.7 |
| CCBot | 452 | 18.6 |
| Claude-User | 318 | 3.5 |
| Perplexity-User | 309 | 0.0 |
| Google-Extended | 371 | 0.0 (never a real UA) |

Sites are anonymised as Site A (a calculator site) and Sites B and C (two niche tool sites
launched in September 2026). The work was done by AI agents and reviewed by a second AI agent that
coordinated the work, and later versions by independent AI reviewers that had not taken part in it; [the paper](https://easybyte.es/lab/studies/s2/paper/) §9 says exactly what was automated.

## Licences

- Code (`scripts/`, `tests/`): Apache-2.0, see [`../../LICENSE`](../../LICENSE).
- Our aggregates and text (`data/`, `*.md`): CC BY 4.0, see [`../../LICENSE-DATA`](../../LICENSE-DATA).
- No third-party material is redistributed. `data/` holds counts and factual identifiers (crawler
  names, User-Agent strings, AS numbers and names). The operators' IP-range files are downloaded at
  run time and not re-hosted; `data/range_files_used.csv` records only each file's date, prefix count
  and a hash of our cached copy.
- Raw access logs and IP addresses are never published; the test fixtures use documentation address
  ranges (RFC 5737, RFC 3849).

---

EasyxLab · a research lab by [EasyByte](https://easybyte.es)
