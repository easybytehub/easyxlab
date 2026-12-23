"""Offline tests for ai-bot-verify. Run: python3 -m unittest discover -s tests -v
All addresses are from the documentation ranges (RFC 5737 / RFC 3849)."""
import contextlib
import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import ai_bot_verify as abv  # noqa: E402
import cross_checks  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data"

UA = {
    "gptbot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.3; +https://openai.com/gptbot)",
    "chatgpt": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot",
    "claude": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)",
    "googlebot": "Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "gext": "Mozilla/5.0 (compatible; Google-Extended/1.0)",
    "bytespider": "Mozilla/5.0 (Linux; Android 5.0) AppleWebKit/537.36 (KHTML, like Gecko) Mobile Safari/537.36 (compatible; Bytespider; spider-feedback@bytedance.com)",
    "bing": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm) Chrome/116.0.1938.76 Safari/537.36",
    "searchbot": "Mozilla/5.0 (compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot)",
    "claude_search": "Mozilla/5.0 (compatible; Claude-SearchBot/1.0; +https://www.anthropic.com)",
    "human": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
}


def line(ip, path, ua, status=200, ts="02/Oct/2026:10:15:00 +0000", ray="8c1f2a3b4c5d6e7f-MAD"):
    return f'{ip} - [{ts}] "GET {path} HTTP/1.1" {status} 512 "-" "{ua}" cf_ray={ray}'


class FakeResolver(abv.Resolver):
    def __init__(self, ptr, fwd):
        super().__init__(reverse=lambda ip: ptr.get(ip, ""), forward=lambda n: fwd.get(n, set()))


def ranges_dir():
    d = Path(tempfile.mkdtemp())
    files = {
        "openai-gptbot": ["192.0.2.0/28"],
        "openai-searchbot": ["192.0.2.32/28"],
        "openai-chatgpt-user": ["192.0.2.16/28"],
        "anthropic": ["198.51.100.0/26", "2001:db8:a::/48"],
        "google-common": ["198.51.100.64/27"],
        "bing": ["198.51.100.128/27"],
    }
    for k, prefs in files.items():
        (d / f"{k}.json").write_text(json.dumps({"creationTime": "2026-10-01", "prefixes": [
            {"ipv6Prefix" if ":" in p else "ipv4Prefix": p} for p in prefs]}))
    return d


class TestMatching(unittest.TestCase):
    def test_specific_before_generic(self):
        self.assertEqual(abv.match_bot(UA["searchbot"]).name, "OAI-SearchBot")
        self.assertEqual(abv.match_bot(UA["claude_search"]).name, "Claude-SearchBot")
        self.assertEqual(abv.match_bot(UA["chatgpt"]).name, "ChatGPT-User")
        self.assertEqual(abv.match_bot(UA["gext"]).name, "Google-Extended")
        self.assertEqual(abv.match_bot(UA["googlebot"]).name, "Googlebot")
        self.assertIsNone(abv.match_bot(UA["human"]))

    def test_no_match_inside_other_word(self):
        self.assertIsNone(abv.match_bot("Mozilla/5.0 (compatible; NotGPTBotX)") and None)
        self.assertEqual(abv.match_bot("foo myccbot bar"), None)


class TestParsing(unittest.TestCase):
    def test_parse_cf_format(self):
        r = abv.parse_line(line("192.0.2.1", "/a?b=1", UA["gptbot"]))
        self.assertEqual((r.ip, r.path, r.status, r.via_cdn), ("192.0.2.1", "/a?b=1", 200, True))
        r = abv.parse_line(line("192.0.2.1", "/", UA["gptbot"], ray="-"))
        self.assertFalse(r.via_cdn)

    def test_parse_plain_combined(self):
        r = abv.parse_line('2001:db8::5 - - [02/Oct/2026:10:15:00 +0000] "GET / HTTP/2.0" 301 0 "-" "x"')
        self.assertEqual((r.ip, r.status, r.via_cdn), ("2001:db8::5", 301, None))

    def test_garbage(self):
        self.assertIsNone(abv.parse_line("not a log line"))
        self.assertIsNone(abv.parse_line('999.1.1.1 - [02/Oct/2026:10:15:00 +0000] "GET / HTTP/1.1" 200 1 "-" "x"'))


class TestPaths(unittest.TestCase):
    def test_categories(self):
        c = abv.path_category
        self.assertEqual(c("/robots.txt"), "robots.txt")
        self.assertEqual(c("/.env"), "vuln-probe")
        self.assertEqual(c("/api/.env.production"), "vuln-probe")
        self.assertEqual(c("/wp-login.php"), "vuln-probe")
        self.assertEqual(c("/.git/config"), "vuln-probe")
        self.assertEqual(c("/secrets.json"), "vuln-probe")
        self.assertEqual(c("/sitemap-index.xml"), "sitemap")
        self.assertEqual(c("/llms.txt"), "llms.txt")
        self.assertEqual(c("/_astro/x.css"), "asset")
        self.assertEqual(c("/"), "home")
        self.assertEqual(c("/tools/example-page/"), "page")
        self.assertEqual(c("/terraform.tfstate"), "vuln-probe")
        self.assertEqual(c("/@fs/proc/self/environ"), "vuln-probe")

    def test_normalise_removes_ids_and_ips(self):
        self.assertEqual(abv.normalise_path("/x/123456/y?q=1"), "/x/{n}/y")
        self.assertEqual(abv.normalise_path("/proxy/192.0.2.7/a"), "/proxy/{ip}/a")


class TestVerdicts(unittest.TestCase):
    def setUp(self):
        self.ranges = abv.RangeStore(Path(tempfile.mkdtemp()), ranges_dir())
        self.res = FakeResolver(
            ptr={"203.0.113.5": "msnbot-203-0-113-5.search.msn.com",
                 "203.0.113.6": "msnbot-fake.search.msn.com",
                 "203.0.113.7": "host.example.net"},
            fwd={"msnbot-203-0-113-5.search.msn.com": {"203.0.113.5"},
                 "msnbot-fake.search.msn.com": {"203.0.113.99"}})

    def v(self, name, ip):
        return abv.verdict_for(abv.bot_by_name(name), ip, self.ranges, self.res)

    def test_ranges(self):
        self.assertEqual(self.v("GPTBot", "192.0.2.3"), "verified")
        self.assertEqual(self.v("GPTBot", "192.0.2.20"), "spoofed")       # ChatGPT-User range, not GPTBot
        self.assertEqual(self.v("ChatGPT-User", "192.0.2.20"), "verified")
        self.assertEqual(self.v("ClaudeBot", "2001:db8:a::1"), "verified")
        self.assertEqual(self.v("Claude-User", "198.51.100.10"), "verified")  # one list for all Anthropic bots
        self.assertEqual(self.v("ClaudeBot", "203.0.113.50"), "spoofed")

    def test_fcrdns(self):
        self.assertEqual(self.v("Bingbot", "198.51.100.130"), "verified")   # in JSON
        self.assertEqual(self.v("Bingbot", "203.0.113.5"), "verified")      # FCrDNS ok
        self.assertEqual(self.v("Bingbot", "203.0.113.6"), "spoofed")       # PTR forged, forward mismatch
        self.assertEqual(self.v("Bingbot", "203.0.113.7"), "spoofed")       # wrong domain

    def test_fcrdns_transient_is_indeterminate(self):
        res = abv.Resolver(reverse=lambda ip: None, forward=lambda n: set())
        self.assertEqual(abv.verdict_for(abv.bot_by_name("YandexBot"), "203.0.113.8", self.ranges, res),
                         "indeterminate")

    def test_never_a_ua_and_unverifiable(self):
        self.assertEqual(self.v("Google-Extended", "198.51.100.70"), "spoofed")
        self.assertEqual(self.v("Bytespider", "203.0.113.9"), "unverifiable")
        self.assertEqual(self.v("Amazonbot", "203.0.113.9"), "indeterminate")

    def test_missing_range_file_is_indeterminate_not_spoofed(self):
        empty = abv.RangeStore(Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp()))
        self.assertEqual(abv.verdict_for(abv.bot_by_name("PerplexityBot"), "203.0.113.9", empty, None),
                         "indeterminate")


class TestEndToEnd(unittest.TestCase):
    def test_report_and_privacy(self):
        logs = [
            line("192.0.2.3", "/robots.txt", UA["gptbot"]),
            line("192.0.2.3", "/page/", UA["gptbot"]),
            line("203.0.113.50", "/.env", UA["claude"], status=444, ts="02/Oct/2026:03:00:00 +0000"),
            line("203.0.113.50", "/secrets.json", UA["claude"], status=404),
            line("203.0.113.51", "/", UA["chatgpt"]),
            line("198.51.100.70", "/", UA["googlebot"]),
            line("203.0.113.60", "/", UA["bytespider"]),
            line("203.0.113.61", "/", UA["human"]),
        ]
        ranges = abv.RangeStore(Path(tempfile.mkdtemp()), ranges_dir())
        agg = abv.analyse(logs, ranges, FakeResolver({}, {}))
        asn = {"203.0.113.50": {"asn": 64500, "cc": "ZZ", "as_name": "EXAMPLE-HOSTING, ZZ"},
               "203.0.113.51": {"asn": 64501, "cc": "ZZ", "as_name": "EXAMPLE TELECOM"},
               "203.0.113.60": {"asn": 64502, "cc": "ZZ", "as_name": "BYTEDANCE"}}
        rep = abv.build_report(agg, "test", asn, ranges)
        s = rep["summary"]
        self.assertEqual(s["declared_bot_requests"], 7)
        self.assertEqual(s["verdict_totals"], {"verified": 3, "spoofed": 3, "unverifiable": 1})
        claude = next(r for r in rep["by_bot"] if r["bot"] == "ClaudeBot")
        self.assertEqual((claude["verdict"], claude["unique_ips"], claude["ips_with_vuln_probe"]),
                         ("spoofed", 1, 1))
        gpt = next(r for r in rep["by_bot"] if r["bot"] == "GPTBot")
        self.assertEqual(gpt["ips_robots_first"], 1)
        asn_rows = {r["asn"]: r for r in rep["by_asn"]}
        self.assertEqual(asn_rows[64500]["net_type"], "cloud/hosting")
        self.assertEqual(asn_rows[64501]["net_type"], "isp/residential")
        # privacy: no client IP anywhere in the serialised report
        out = Path(tempfile.mkdtemp())
        abv.write_outputs(rep, out, known_ips=agg.client_ips)
        blob = "".join(p.read_text() for p in out.iterdir())
        for ip in ("192.0.2.3", "203.0.113.50", "203.0.113.51", "198.51.100.70", "203.0.113.60"):
            self.assertNotIn(ip, blob)
        # UA version numbers ("Chrome/131.0.0.0") must not trip the guard
        abv.assert_no_ips({"ua": UA["googlebot"]}, agg.client_ips)

    def test_networks_with_equal_counts_keep_a_fixed_order(self):
        asn = {f"203.0.113.{i}": {"asn": 64500 + i, "cc": "ZZ", "as_name": "X"} for i in range(1, 9)}
        agg = abv.analyse([line(ip, "/", UA["claude"]) for ip in asn], abv.RangeStore(Path("."), ranges_dir()), None)
        rep = abv.build_report(agg, "t", asn, abv.RangeStore(Path("."), ranges_dir()))
        self.assertEqual([r["asn"] for r in rep["by_asn"]], list(range(64508, 64500, -1)))

    def test_guard_blocks_leak(self):
        with self.assertRaises(ValueError):
            abv.assert_no_ips({"x": "seen from 203.0.113.50"}, {"203.0.113.50"})

    def test_guard_covers_every_client_ip_read(self):
        """A visitor that claims no crawler name, seen again inside a crawler's User-Agent."""
        ranges = ranges_dir()
        for visitor, ua in (("198.51.100.7", "GPTBot via 198.51.100.7"), ("198.51.100.7", "GPTBot via 198.51.100.7."),
                            ("198.51.100.7", "GPTBot via 198.51.100.7:8080"), ("2001:db8::7", "GPTBot via [2001:DB8::7]:443"),
                            ("2001:db8::7", "GPTBot via 2001:0db8:0:0:0:0:0:7."), ("2001:db8:0:0::7", "GPTBot via 2001:db8::7")):
            for extra in ([], ["--exclude-ip-file", "own.txt"], ["--since", "2026-10-02T10:00:00"]):
                with self.subTest(ua=ua, extra=extra[:1]):
                    d = Path(tempfile.mkdtemp())
                    (d / "own.txt").write_text(visitor)
                    (d / "access.log").write_text("\n".join(
                        [line(visitor, "/", UA["human"], ts="02/Oct/2026:09:00:00 +0000")] + [line("203.0.113.9", "/", ua)] * 3))
                    args = [str(d / a) if a == "own.txt" else a for a in extra]
                    with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(ValueError):
                        abv.main([str(d / "access.log"), "--no-dns", "--ranges-dir", str(ranges), "--out", str(d / "out"), *args])
                    self.assertFalse((d / "out").exists())
        abv.assert_no_ips({"ua": "x/198.51.100.77 1.198.51.100.7"}, {"198.51.100.7"})


class TestNetType(unittest.TestCase):
    def test_heuristic(self):
        self.assertEqual(abv.net_type("DIGITALOCEAN-ASN, US"), "cloud/hosting")
        self.assertEqual(abv.net_type("M247, RO"), "vpn/proxy")
        self.assertEqual(abv.net_type("T-MOBILE-AS21928, US"), "mobile")
        self.assertEqual(abv.net_type("COMCAST-7922, US"), "isp/residential")
        self.assertEqual(abv.net_type("SOMETHING ODD"), "unknown")


class TestLookups(unittest.TestCase):
    def test_recorded_answers_are_used_instead_of_the_network(self):
        d = Path(tempfile.mkdtemp())
        (d / "access.log").write_text(line("203.0.113.8", "/", "YandexBot/3.0") + "\n" + line("203.0.113.50", "/", UA["claude"]))
        yandex = " ".join(abv.bot_by_name("YandexBot").rdns)
        known = {"fcrdns": [["203.0.113.8", yandex, True]],
                 "asn": {"203.0.113.50": {"asn": 64500, "cc": "ZZ", "as_name": "EXAMPLE-HOSTING, ZZ"}}}
        (d / "lookups.json").write_text(json.dumps(known))
        with contextlib.redirect_stdout(io.StringIO()):
            abv.main([str(d / "access.log"), "--asn", "--ranges-dir", str(ranges_dir()), "--out", str(d / "out"),
                      "--lookups", str(d / "lookups.json")])
        self.assertEqual(json.loads((d / "out" / "summary.json").read_text())["verdict_totals"],
                         {"verified": 1, "spoofed": 1})
        self.assertEqual(json.loads((d / "lookups.json").read_text()), known)


class TestCrossChecks(unittest.TestCase):
    def test_amazon_list_is_read_from_the_page_without_javascript(self):
        page = '<p>x</p><pre class="c"><code>{&quot;prefixes&quot;: [{&quot;ipv4Prefix&quot;: &quot;192.0.2.0/28&quot;}]}</code></pre>'
        self.assertEqual([str(n) for n in cross_checks.amazon_list(page)], ["192.0.2.0/28"])

    def test_amazon_specific_name_wins(self):
        self.assertEqual(cross_checks.amazon_name("(compatible; Amazonbot/0.1; Amzn-SearchBot/0.1)"), "amzn-searchbot")
        self.assertEqual(cross_checks.amazon_name("(compatible; Amazonbot/0.1)"), "amazonbot")


class TestPublishedFigures(unittest.TestCase):
    def test_counts_the_text_states(self):
        s = json.loads((DATA / "summary.json").read_text())
        self.assertEqual((len(abv.BOTS), s["bots_in_registry"], s["bots"]), (26, 26, 23))
        self.assertEqual((s["requests"], s["verdicts"]["spoofed"]), (16536, 6486))  # without the analyst's 12 tests
        site_b = json.loads((DATA / "logs" / "site-b" / "summary.json").read_text())
        self.assertNotIn("spoofed", site_b["verdict_totals"])
        self.assertEqual(s["verified_ips_distinct"], 1512)  # 1,623 is the sum over sites
        self.assertEqual(round(100 * s["spoofed_page"]["share_4xx"]), 71)
        self.assertEqual(round(100 * s["with_amazon_list"]["spoofed_share"], 1), 42.5)
        with open(DATA / "cloudflare" / "by_asn.csv", newline="") as fh:
            edge = {r["asn"]: r for r in csv.DictReader(fh)}
        self.assertEqual((edge["13238"]["spoofed_requests"], edge["13238"]["claimed_bots"]), ("14", "YandexBot:14"))

    def test_figures_that_depend_on_the_site(self):
        s = json.loads((DATA / "summary.json").read_text())
        self.assertEqual([round(100 * x, 1) for x in s["spoofed_share_by_site"].values()], [44.1, 0, 9.1])
        fetch = {}
        for site in "abc":
            with open(DATA / "logs" / f"site-{site}" / "by_bot.csv", newline="") as fh:
                rows = [r for r in csv.DictReader(fh) if r["purpose"] == "user-fetch"]
            fetch[site] = tuple(sum(int(r["requests"]) for r in rows if r["verdict"] == v) for v in ("spoofed", "verified"))
        self.assertEqual(fetch, {"a": (1794, 822), "b": (0, 28), "c": (6, 3)})
        with open(DATA / "logs" / "site-a" / "days.csv", newline="") as fh:
            days = {}
            for r in csv.DictReader(fh):
                if r["verdict"] == "spoofed":
                    days[r["date"]] = days.get(r["date"], 0) + int(r["requests"])
        self.assertEqual(sum(days.values()), 6447)
        with open(DATA / "range_files_used.csv", newline="") as fh:
            h = {r["key"]: r["sha256"] for r in csv.DictReader(fh)}
        self.assertEqual(h["duckassistbot"], h["duckduckbot"])

    def test_rows_that_group_several_names(self):
        data = Path(__file__).resolve().parent.parent / "data"
        n = {}
        with open(data / "cross_checks.csv", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["check"] == "requests_by_name":
                    bot, rest = r["item"].split(": ")
                    n[(bot, *rest.split(", "))] = int(r["count"])
        with open(data / "verification_by_bot.csv", newline="") as fh:
            total = {r["bot"]: int(r["requests"]) for r in csv.DictReader(fh) if r["site"] == "ALL"}
        for bot in {k[0] for k in n}:
            self.assertEqual(sum(v for k, v in n.items() if k[0] == bot), total[bot])
        self.assertEqual({k[1:]: v for k, v in n.items() if k[0] == "ClaudeBot"},
                         {("claudebot", "verified"): 1139, ("claudebot", "spoofed"): 533,
                          ("claude-web", "spoofed"): 70, ("anthropic-ai", "spoofed"): 66})
        self.assertEqual((n["Googlebot", "googlebot", "verified"], n["Googlebot", "googlebot", "spoofed"]), (1369, 682))

    def test_what_the_origin_logs_lack(self):
        with open(DATA / "cross_checks.csv", newline="") as fh:
            c = {(r["check"], r["item"]): int(r["count"]) for r in csv.DictReader(fh)}
        self.assertEqual([c["origin_log_requests", f"site-{s}: exactly /.env"] for s in "abc"], [0, 0, 0])
        self.assertGreater(c["origin_log_requests", "site-a: nested .env"], 10000)
        d = {k[1]: n for k, n in c.items() if k[0] == "edge_minus_origin_site-a_30d"}
        self.assertEqual([d[f"spoofed, status {x}xx"] for x in (5, 4)], [2516, 1762])
        self.assertEqual(d["spoofed, status 2xx"] + d["spoofed, status 3xx"], 2770)
        cached = sum(d[f"verified, category {k}"] for k in ("robots.txt", "sitemap", "asset"))
        self.assertEqual(round(100 * cached / (7950 - 4455)), 86)

    def test_pairs_that_read_robots_first(self):
        first, pairs = {}, {}
        for s in "abc":
            with open(DATA / "logs" / f"site-{s}" / "by_bot.csv", newline="") as fh:
                for r in csv.DictReader(fh):
                    first[r["verdict"]] = first.get(r["verdict"], 0) + int(r["ips_robots_first"])
                    pairs[r["verdict"]] = pairs.get(r["verdict"], 0) + int(r["unique_ips"])
        self.assertEqual([(first[v], pairs[v]) for v in ("spoofed", "verified")], [(1, 402), (253, 1623)])


if __name__ == "__main__":
    unittest.main()
