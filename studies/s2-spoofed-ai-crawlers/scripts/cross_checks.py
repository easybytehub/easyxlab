#!/usr/bin/env python3
"""Checks that need the raw logs of the three sites together. Writes data/cross_checks.csv (counts only).

1. Amazon. The study's verifier does not parse Amazon's lists, which are JSON inside a web page, so those requests
   stay "indeterminate". Here the Amazonbot list downloaded on 2026-10-02 is applied to them, by the name each
   User-Agent claims. The list of Amzn-SearchBot was not downloaded, so its requests are only counted.
2. Distinct addresses over the three sites, per verdict (the per-site counts add up to more).
3. The residual path category ("page") of spoofed requests, by the answer it got.
4. Anthropic's own list includes single addresses in public clouds, so the network does not tell its crawlers from
   impostors there. For spoofed Anthropic requests from Google Cloud and AWS: how many come from an address that
   also asked for a credential or config path, and from one that also claimed another operator.
5. What the origin logs lack: requests of any User-Agent for exactly `/.env` and for nested `.env` paths, per site;
   and, for Site A's spoofed and verified requests in the 30-day window, edge minus origin by status and category.
6. The names behind the rows that group several (ClaudeBot, Googlebot, Bingbot, YandexBot), by verdict.
7. Google. Which published list holds each verified request; and the spoofed Googlebot requests from Google Cloud, whose
   machines get a reverse-DNS name in googleusercontent.com by default, a domain Google's manual check accepts and we do not.

    python3 scripts/cross_checks.py       # after ai_bot_verify.py; reads data/raw/ and private/sites.json
"""
import csv
import html
import ipaddress
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

import ai_bot_verify as abv

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
AMAZON_PAGE = RAW / "ranges" / "developer.amazon.com_amazonbot_ip-addresses_"
CLOUDS = {396982: "Google Cloud", 16509: "AWS"}
GROUPED = ("ClaudeBot", "Googlebot", "Bingbot", "YandexBot")
AMAZON_RX = re.compile(r"amzn-searchbot|amzn-user|amazonbot", re.I)


def amazon_list(page: str) -> list:
    """Prefixes of the JSON printed in the page's <pre><code> block."""
    block = re.search(r"<pre[^>]*>\s*<code[^>]*>(.*?)</code>", page, re.S).group(1)
    return abv.RangeStore.parse(json.loads(html.unescape(re.sub(r"<[^>]+>", "", block))))


def amazon_name(ua: str) -> str:
    """The most specific Amazon crawler named: every Amzn-SearchBot User-Agent also says Amazonbot."""
    return min((m.lower() for m in AMAZON_RX.findall(ua)), key=lambda n: n == "amazonbot")


def main() -> None:
    sites = json.loads(Path(os.environ.get("S2_SITES", ROOT / "private" / "sites.json")).read_text())
    excluded = set((RAW / "exclude-ips.txt").read_text().split())
    ranges = abv.RangeStore(RAW / "cache", RAW / "cache")
    known = json.loads((RAW / "lookups.json").read_text())
    resolver = abv.Resolver()
    resolver.cache.update({(ip, tuple(sfx.split())): ok for ip, sfx, ok in known["fcrdns"]})
    nets = amazon_list(AMAZON_PAGE.read_text(errors="replace"))

    amazon, page, anthropic = Counter(), Counter(), Counter()
    ips, operators, probing = defaultdict(set), defaultdict(set), set()
    env, names = Counter(), Counter()
    google_lists, googlebot = Counter(), Counter()
    patterns = {b.name: rx for b, rx in abv._COMPILED}
    for label, s in sites.items():
        for line in abv.read_lines([str(ROOT / s["log"])]):
            r = abv.parse_line(line)
            if r and r.ip not in excluded:
                p = r.path.split("?")[0]
                if p.endswith("/.env"):
                    env[label, "exactly /.env" if p == "/.env" else "nested .env"] += 1
            bot = abv.match_bot(r.ua) if r and r.ip not in excluded else None
            if bot is None:
                continue
            verdict = abv.verdict_for(bot, r.ip, ranges, resolver)
            ips[verdict].add(ipaddress.ip_address(r.ip))
            operators[r.ip].add(bot.operator)
            if bot.name in GROUPED:
                names[bot.name, patterns[bot.name].search(r.ua).group(0).lower(), verdict] += 1
            if abv.path_category(r.path) == "vuln-probe":
                probing.add(r.ip)
            if verdict == "spoofed" and bot.operator == "Anthropic":
                anthropic[r.ip] += 1
            if verdict == "verified" and bot.operator == "Google":
                google_lists[bot.name, next((k for k in bot.ranges if abv.in_nets(r.ip, ranges.load(k))), "reverse DNS only")] += 1
            if verdict == "spoofed" and bot.name == "Googlebot":
                googlebot[r.ip] += 1
            if bot.operator == "Amazon":
                name = amazon_name(r.ua)
                amazon[name, "not checked" if name != "amazonbot" else
                       "on the list" if abv.in_nets(r.ip, nets) else "not on the list"] += 1
            if verdict == "spoofed" and abv.path_category(r.path) == "page":
                page[f"{r.status // 100}xx"] += 1

    rows = [("amazon_list", "prefixes", len(nets))]
    rows += [("amazon_requests", f"{name}: {res}", n) for (name, res), n in sorted(amazon.items())]
    rows += [("distinct_ips", v, len(ips[v])) for v in abv.VERDICTS]
    rows += [("requests_by_name", f"{b}: {name}, {v}", n) for (b, name, v), n in sorted(names.items())]
    rows += [("spoofed_page_category", status, n) for status, n in sorted(page.items())]
    for asn, cloud in CLOUDS.items():
        here = {ip: n for ip, n in anthropic.items() if known["asn"].get(ip, {}).get("asn") == asn}
        rows += [("spoofed_anthropic", cloud, sum(here.values())),
                 ("spoofed_anthropic", f"{cloud}: address also probed", sum(n for ip, n in here.items() if ip in probing)),
                 ("spoofed_anthropic", f"{cloud}: address also claimed another operator",
                  sum(n for ip, n in here.items() if len(operators[ip]) > 1))]
    rows += [("google_verified", f"{name}: {where}", n) for (name, where), n in sorted(google_lists.items())]
    here = {ip: n for ip, n in googlebot.items() if known["asn"].get(ip, {}).get("asn") == 396982}
    rows += [("spoofed_googlebot", "Google Cloud", sum(here.values())),
             ("spoofed_googlebot", "Google Cloud: distinct addresses", len(here)),
             ("spoofed_googlebot", "Google Cloud: address also probed", sum(n for ip, n in here.items() if ip in probing)),
             ("spoofed_googlebot", "Google Cloud: address also claimed another operator",
              sum(n for ip, n in here.items() if len(operators[ip]) > 1))]
    rows += [("origin_log_requests", f"{label}: {what}", env[label, what])
             for label in sites for what in ("exactly /.env", "nested .env")]
    for name in ("status", "category"):
        diff = Counter()
        for path, sign in ((ROOT / "data" / "cloudflare" / f"by_{name}.csv", 1),
                           (RAW / "cmp" / "site-a" / ("status.csv" if name == "status" else "by_category.csv"), -1)):
            with open(path, newline="") as fh:
                for r in csv.DictReader(fh):
                    if r.get("zone", r.get("site")) == "site-a" and r["verdict"] in ("spoofed", "verified"):
                        diff[r["verdict"], r[name]] += sign * int(r["requests"])
        rows += [("edge_minus_origin_site-a_30d", f"{v}, {name} {k}", n) for (v, k), n in sorted(diff.items())]
    with open(ROOT / "data" / "cross_checks.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["check", "item", "count"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
