# S2 — Method

Study: *Spoofed AI crawlers: how much traffic claiming to be an AI or search bot is real?*
Data collected 2026-10-02. All times UTC.

## 1. Data sources

| source | what it is | window | requests claiming a known bot |
|---|---|---|---|
| origin log, Site A (a calculator site, online since mid-2026) | nginx `access.log` behind Cloudflare → reverse proxy → nginx; real client IP restored from `CF-Connecting-IP` | 2026-07-27 12:45 → 2026-10-02 15:22 (68 calendar days) | 14,631 |
| origin log, Site B (a niche tool site launched in September 2026) | same stack | 2026-09-24 13:45 → 2026-10-02 15:22 (9 calendar days) | 1,478 |
| origin log, Site C (a niche tool site launched in September 2026) | same stack | 2026-09-26 09:02 → 2026-10-02 15:16 (7 calendar days) | 427 |
| Cloudflare edge, the same three zones | GraphQL Analytics `httpRequestsAdaptiveGroups`, grouped by `userAgent, clientIP, clientRequestPath, edgeResponseStatus, securityAction` | 2026-09-02 02:00 → 2026-10-02, after the origin logs end (30 d, the plan's retention limit is 4w3d) | 22,889 (Cloudflare's estimate, §5) |

The three logs are the files present on the server on 2 October 2026. They do not hold every
scanner request: none has a request for `/.env`, from its first day ([the paper](https://easybyte.es/lab/studies/s2/paper/) §5.1). Our own monitoring hosts, and
the connection used by the analyst, were excluded by IP before any request was counted; only the totals of log lines include them (list kept in `data/raw/`, not
published). The analyst's address was added on 2026-12-22: it had sent 12 requests with crawler names
(6 to Site A, 3 to Site B, 3 to Site C; tests on 29 September and 1 October) that earlier versions counted as
spoofed. The edge data (§5) hold no addresses and could not be corrected. Sites are
referred to only as `site-a`, `site-b`, `site-c`; the mapping to domains and log files lives in
`private/sites.json` (git-ignored) or in the file named by `$S2_SITES`.

Log format (shared nginx `log_format`, identical on the three sites):
`$remote_addr - [$time_local] "$request" $status $body_bytes_sent "$http_referer" "$http_user_agent" cf_ray=$http_cf_ray`.
The parser also accepts the standard nginx/Apache *combined* format.

**Third-party services.**
- *Operators' IP-range files* (OpenAI, Anthropic, Perplexity, Google, Bing, Apple, Common Crawl, DuckDuckGo,
  Mistral; the URLs are in `scripts/ai_bot_verify.py`): plain HTTPS GET with the User-Agent `ai-bot-verify/0.1.0`,
  one request per file, cached for 24 h. The operators publish them for this check (§3).
- *Team Cymru IP-to-ASN whois* (`whois.cymru.com`, TCP 43), a free public service: its documented bulk mode
  (`begin` / `verbose` / IPs / `end`), one connection per batch of up to 5,000 IPs, for the non-verified IPs only (§6).
- *Cloudflare GraphQL Analytics API*: our own account's API token, our own zones; serial requests, up to three
  attempts 3 s apart.
- *DNS*: reverse and forward lookups through the system resolver.

## 2. Which requests are in scope

A request is in scope when its User-Agent contains the token of a crawler in the registry
(`scripts/ai_bot_verify.py`, `BOTS`). Matching is case-insensitive, left-bounded, and ordered
from specific to generic (e.g. `OAI-SearchBot` before anything containing `SearchBot`).
26 canonical names from 13 operators, 23 of which appeared in the logs (one of them,
`Claude-Code(client)`, is a client-side tool, not a crawler); Google's crawlers are split into `Googlebot` (common
crawlers), `Google-special` (AdsBot, Mediapartners…) and `Google-fetcher` (user-triggered).
`ClaudeBot` also groups the names `Claude-Web` and `anthropic-ai`, which Anthropic's page does not list; `Bingbot` groups
BingPreview, and `YandexBot` other Yandex crawlers. `data/cross_checks.csv` counts each name seen (`requests_by_name`).

## 3. Verification: one verdict per request

Each operator's own documentation was downloaded with curl on 2026-10-02 and the method it describes was implemented, with the exceptions in the table and after the verdicts. Quotes (verbatim):

| operator | method | documentation and literal text |
|---|---|---|
| OpenAI (GPTBot, OAI-SearchBot, ChatGPT-User) | published JSON ranges, one per bot | platform.openai.com/docs/bots — "Published IP addresses: https://openai.com/gptbot.json"; "…allowing requests from our published IP ranges below." |
| Anthropic (ClaudeBot, Claude-User, Claude-SearchBot) | one JSON for all bots | support.claude.com/en/articles/8896518 — "If a crawler has a source IP address on this list, it indicates that the crawler is coming from Anthropic." The link points to `https://claude.com/crawling/bots.json` (creationTime 2026-08-18, 26 prefixes). |
| Perplexity | JSON per bot | docs.perplexity.ai/guides/bots — "Always use the most current IP ranges from the official JSON endpoints." That day the page gave the files' addresses on perplexity.com; we used the same file names on perplexity.ai, which the page gives by 22 December 2026. |
| Google | JSON (+ reverse DNS; `googleusercontent.com` names not accepted, see below) | developers.google.com/search/docs/crawling-indexing/google-common-crawlers — "The common crawlers generally crawl from the IP ranges published in the common-crawlers.json object, and the reverse DNS mask of their hostname matches crawl-\*\*\*-\*\*\*-\*\*\*-\*\*\*.googlebot.com…"; "Caution: The HTTP user agent string can be spoofed." |
| Google-Extended | **never sent as a UA** | same page — "Google-Extended doesn't have a separate HTTP request user agent string. Crawling is done with existing Google user agent strings; the robots.txt user-agent token is used in a control capacity." |
| Apple (Applebot) | JSON + FCrDNS | support.apple.com/en-us/119829 — "Another way is to match the IP address with a CIDR prefix contained in the following JSON file: Applebot IP CIDRs." |
| Applebot-Extended | **never sent as a UA** | same page — "Applebot-Extended does not crawl webpages." |
| Common Crawl (CCBot) | JSON + FCrDNS | commoncrawl.org/ccbot — "These IP ranges (v4 and v6) are also provided as JSON at https://index.commoncrawl.org/ccbot.json." |
| Microsoft (Bingbot) | JSON `bing.com/toolbox/bingbot.json` + FCrDNS `*.search.msn.com` | the help page is rendered client-side and returned no text to curl, so the reverse-DNS suffix was not read there. It returned none on 2026-12-23 either; a Bing blog post of 2012 (blogs.bing.com, read that day) gives it: "a name that end with search.msn.com". The JSON itself is served by bing.com. |
| DuckDuckGo | JSON | duckduckgo.com/duckduckgo-help-pages/results/duckduckbot — "…originates from these IP addresses (also available in JSON at https://duckduckgo.com/duckduckbot.json)". DuckAssistBot has its own page, read on 2026-12-23: "The full list of IP addresses is available at https://duckduckgo.com/duckassistbot.json". |
| Mistral | JSON | docs.mistral.ai/robots — "All published IP addresses: MistralAI-User IP addresses" (→ mistralai-user-ips.json). |
| Yandex | FCrDNS | yandex.com/support/webmaster/robot-workings/check-yandex-robots.html — "You can check the authenticity of a robot using a reverse DNS lookup." The page also offers an address check tool, which we did not use, and says that the robots use AS13238, AS208722 and AS212066 and that their address list is not disclosed. |
| Amazon (Amazonbot, Amzn-SearchBot, Amzn-User) | one JSON list per bot, embedded in web pages | developer.amazon.com/amazonbot — "Published IP Addresses: https://developer.amazon.com/amazonbot/ip-addresses/". Our tool does not parse them → **indeterminate**. Checked afterwards (`scripts/cross_checks.py`) against the Amazonbot list downloaded on 2026-10-02 (1,292 prefixes): 187 of the 726 requests naming Amazonbot were on it and 539 were not; the 320 naming Amzn-SearchBot were not checked, because its list was not downloaded. By 22 December 2026 the page linked plain JSON files. The verdicts were not changed, because the stored edge data cannot be re-checked in the same way. |
| ByteDance (Bytespider) | none found | → **unverifiable** |
| Meta (meta-externalagent) | the page advises allowing, for FacebookExternalHit, "the user agent strings or the IP addresses (more secure)", but gives no IP list, in the copy of 2026-10-02 or in that of 2026-12-23 | → **unverifiable** |

Verdicts:

- **verified**: IP inside one of the operator's published prefixes, or passes forward-confirmed
  reverse DNS (PTR ends in a documented suffix AND that name resolves back to the same IP).
- **spoofed**: the operator publishes a method and the IP fails it (not in any of its lists
  and, where rDNS is documented, PTR missing/foreign or forward lookup mismatched); or the UA
  carries a robots-only token (Google-Extended, Applebot-Extended).
- **unverifiable**: we found no usable method from the operator (Bytespider, Meta), or the UA is a
  client-side tool that by design runs on the end user's machine (`claude-code`).
- **indeterminate**: a method exists but could not be applied (Amazon's lists, see above; DNS
  timeouts; a range file that failed to download, for a name with no documented reverse DNS — none failed in this run).

For Google, a request claiming any Google crawler is verified against the union of Google's
five published files (common, special, user-triggered ×3), plus FCrDNS to `googlebot.com` /
`google.com`. This is wider than Google's table, which gives each class of crawler its own lists and host names, but no verdict
depends on it: the 1,720 verified Googlebot requests were all in the common-crawler list and the 104 of Google-special in the
special-crawler list.

One exception goes the other way. Google's manual check says "Verify that the domain name is either googlebot.com, google.com, or
googleusercontent.com" (read on 2026-10-02 and again on 2026-12-23), and we did not accept the last one. The page's own table gives
Googlebot and the other common crawlers names in `googlebot.com`, and gives `gae.googleusercontent.com` only to user-triggered fetchers whose
addresses are in a published list. For customers' machines without a PTR record of their own, Google Cloud answers reverse lookups "with a default fully
qualified domain name of googleusercontent.com" (docs.cloud.google.com, read 2026-12-23), so accepting the domain would pass machines that anyone can rent. It could
matter for at most the 503 spoofed Googlebot requests that came from Google Cloud (AS396982, 18 addresses): none was in Google's
five lists, and all came from addresses that also asked for credential, configuration or admin paths. We stored only whether each
address passed, not its name, so we cannot say how many had such a name. Accepting all 503 would lower the spoofed share from 39.2% to 36.2% of all
claims and from 44.2% to 40.8% of the testable ones (`data/cross_checks.csv`, `google_verified` and `spoofed_googlebot`). The edge data cannot be re-checked.

Common Crawl's page shows host names in `crawl.commoncrawl.org`, and says that reverse DNS does not cover IPv6; we accept any name in
`commoncrawl.org`. No CCBot verdict of *verified* depends on reverse DNS.

The range files are those current on 2026-10-02 (metadata in
`data/range_files_used.csv`, with the first 16 digits of the sha256 of our cached copy, which the tool re-serialises). They were applied retroactively to the whole window; see
limitations.

## 4. What is measured for each (bot, verdict)

All computed in memory per IP and published only as counts:

- requests, unique IPs, median requests per IP;
- IPs whose first request was `/robots.txt`, IPs that fetched it at all;
- path category of each request: `robots.txt`, `llms.txt`, `sitemap`, `vuln-probe`
  (regex of credential/config/admin paths: `.env`, `.git`, `wp-`, `config.json`,
  `secrets.*`, `service-account*.json`, `terraform.tfstate`, `/proc/self/environ`…), `asset`,
  `home`, `feed`, `page`. Normalised paths (query string dropped; numbers of four or more digits, hex strings of 16 or more, UUIDs and IP-like
  segments replaced by placeholders; kept only if seen ≥ 2 times, and at most 400 rows per site) are published **only for the
  `vuln-probe` category**; every other request is grouped as `(other path)`, because a site's own
  paths would identify it. `page` is the residual category, not a list of real pages: 71% of the spoofed
  requests in it got a 4xx;
- status class, hour of day, day;
- behaviour class of each source (one claimed name at one address on one site): *probe* (asked for ≥ 1 vuln-probe path), *content-only*,
  and *multi-operator* (the same IP claimed to be bots of ≥ 2 different operators in the window);
- ASN, AS name, country and a **heuristic** network type for every non-verified IP, from Team
  Cymru's bulk IP-to-ASN whois (`whois.cymru.com:43`). Network type is assigned from keywords in
  the registered AS name (cloud/hosting, vpn/proxy, mobile, isp/residential, unknown); every AS
  is listed with its class in `data/spoofing_by_asn.csv` so the classification can be audited;
- a soft "operator AS" signal for unverifiable bots: share of their requests coming from an AS
  registered to the operator (e.g. `FACEBOOK` for meta-externalagent). This is **not**
  verification — shared clouds are rentable by anyone.

## 5. Edge (Cloudflare) pass

`scripts/cf_declared_bots.py` pulls every request group for each zone and day, unfiltered,
and applies the same matcher and verdict function. Two limits of the API:

1. `userAgent_like` in Cloudflare's GraphQL is **case-sensitive**: a `%googlebot%` filter returns no rows for
   `Googlebot`. The run therefore fetches unfiltered groups (splitting windows at the 10,000-group limit) and matches locally.
2. Free-plan zones refuse `clientAsn`, `clientASNDescription` and `botScore`; ASN is therefore
   looked up via Team Cymru as in the log pass.

Adaptive sampling: 11,064 of the 20,662 requests with crawler names on Site A came from groups with
`sampleInterval > 1`. The API's `count` is already extrapolated from the sample: "Cloudflare will estimate 50,000 total events
(5,000 × 10) and report this value in Analytics" (developers.cloudflare.com/analytics/graphql-api/sampling/, read 2026-12-23). Edge
figures are therefore Cloudflare's estimates, not raw sampled counts or a lower bound, as earlier versions of this study said. We did not
request the confidence intervals that the API offers. In `data/cloudflare/summary.json`, `rows` adds up `count`, and `estimated` multiplies
it by the interval a second time, so it means nothing and is not used.

## 6. Privacy

- Logs never leave the server except into `data/raw/` (git-ignored) on the analyst's machine.
- No client IP address appears in the published files. Inside `data/`, only the git-ignored `data/raw/` holds addresses
  (the raw logs, the exclusion list and the `--lookups` file). `ai-bot-verify` refuses to write its reports if the client IP
  of any log line it could read appears in them, as the log writes it (`assert_no_ips`); `--lookups` is outside that check.
  An independent check over all 7,781 client IPs in the raw logs found none in any published file.
- Only aggregates by bot, verdict, ASN, network type, path category, status, User-Agent, security action, day and hour are
  published.
- User-Agent strings are published only when seen ≥ 3 times; normalised paths only when ≥ 2.
- One spoofing AS is registered to a natural person (per its whois record, read by an AI agent);
  its number, name and country are not published and it appears as "a small AS registered to an
  individual". The list of withheld ASNs is private (`private/withhold-asns.txt` or
  `$S2_WITHHOLD_ASNS`).
- No domain name of the studied sites appears in any published file; Cloudflare zones are
  relabelled before writing.
- The IPs of non-verified requests were sent to Team Cymru's public whois to obtain the ASN.

## 7. Notes on the data files

- `data/logs/<site>/behaviour.csv`: `ips_*` columns count unique IPs **per (bot, verdict)** in
  that site. `data/behaviour_by_verdict.csv` sums them across bots and sites, so its columns are
  named `site_bot_ip_triples_*` (one IP claiming five bots counts five times); the number of
  distinct IPs per verdict, summed over sites (an upper bound), is `distinct_ips_upper_bound`.
- `data/spoofing_by_asn.csv`: `unique_ips_summed_over_sites` is likewise an upper bound.
- Edge files (`data/cloudflare/`) cover the 30 days before the run; re-running moves the window.
- Who did the work: see [the paper](https://easybyte.es/lab/studies/s2/paper/) §9 ("Automation and review"). All checks described here were
  performed by AI agents.

## 8. Reproducing

```bash
python3 -m unittest discover -s tests            # offline tests
S2_CF_ENV=/path/.env python3 scripts/run_study.py # everything but prior_work.py; reads private/sites.json
scripts/ai-bot-verify access.log --site mysite --asn --out results/
python3 scripts/cf_declared_bots.py --env .env --zones example.com --site-map map.json --days 30 --out data/cloudflare
python3 scripts/aggregate.py                      # study-level tables in data/
python3 scripts/cross_checks.py                   # data/cross_checks.csv (reads the raw logs and data/raw/cmp/)
python3 scripts/summarize.py                      # data/summary.json from data/ (offline)
```

Python ≥ 3.10, standard library only. Network access needed for range files, DNS and (with
`--asn`) Team Cymru. `--lookups FILE` records the DNS and ASN answers and reuses them. The study's file
(private, it holds IP addresses) was rebuilt on 2026-12-22: with the answers of that day, three YandexBot
addresses verified on 2026-10-02 had lost their reverse-DNS name; with those three restored, the pipeline
reproduces the verdicts published in October exactly, except the 12 requests excluded since (§1). `run_study.py`
downloads the range files again when its cached copies are more than 24 h old; to use saved ones, call
`ai-bot-verify` directly with `--ranges-dir`; `run_study.py` has no such option.
