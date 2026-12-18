"""scripts/gdelt_candidates.py with simulated GDELT answers (no network).

Run: python3 -m unittest discover -s tests
"""
import io
import json
import pathlib
import sys
import tempfile
import unittest
import urllib.parse
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import gdelt_candidates as gc  # noqa: E402
import validate  # noqa: E402

RATE_LIMIT_BODY = "Please limit requests to one every 5 seconds or contact kalev.leetaru5@gmail.com for larger queries."


def gdelt_article(url, title, seendate="20261215T083000Z", **extra):
    return dict({"url": url, "url_mobile": "", "title": title, "seendate": seendate,
                 "socialimage": "https://img.example.fr/a.jpg", "domain": "ignored.example",
                 "language": "French", "sourcecountry": "France"}, **extra)


def ok(*articles):
    return 200, json.dumps({"articles": list(articles)})


class FakeGdelt:
    """Answers in order, records the call times on a fake clock."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.now = 1000.0
        self.calls = []

    def fetch(self, url):
        self.calls.append((self.now, urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)))
        return self.answers.pop(0)

    def sleep(self, seconds):
        self.now += seconds

    def client(self):
        return gc.Client(fetch=self.fetch, sleep=self.sleep, clock=lambda: self.now, log=lambda message: None)

    def gaps(self):
        times = [t for t, _ in self.calls]
        return [b - a for a, b in zip(times, times[1:])]


class ClientTest(unittest.TestCase):

    def test_query_asks_french_sources_last_7_days_artlist_json(self):
        fake = FakeGdelt(ok())
        fake.client().articles('"Samsung"')
        params = fake.calls[0][1]
        self.assertEqual(['"Samsung" sourcelang:french sourcecountry:france'], params["query"])
        self.assertEqual(["artlist"], params["mode"])
        self.assertEqual(["json"], params["format"])
        self.assertEqual(["7d"], params["timespan"])

    def test_calls_are_at_least_10_seconds_apart(self):
        fake = FakeGdelt(ok(), ok(), ok())
        client = fake.client()
        for query in ("a", "b", "c"):
            client.articles(query)
        self.assertEqual([10, 10], fake.gaps())

    def test_rate_limit_is_retried_with_growing_delays(self):
        articles = [gdelt_article("https://www.example.fr/a", "Titre")]
        fake = FakeGdelt((429, RATE_LIMIT_BODY), (200, RATE_LIMIT_BODY), ok(*articles))
        self.assertEqual(articles, fake.client().articles("a"))
        self.assertEqual([20, 40], fake.gaps())

    def test_third_refusal_stops(self):
        fake = FakeGdelt((429, RATE_LIMIT_BODY), (429, RATE_LIMIT_BODY), (429, RATE_LIMIT_BODY), ok())
        with self.assertRaises(gc.RateLimited):
            fake.client().articles("a")
        self.assertEqual(3, len(fake.calls))

    def test_invalid_json_fails_the_brand(self):
        for body in ("<html>error</html>", "Your search contained a keyword that was too short", "[1, 2]"):
            with self.subTest(body=body), self.assertRaises(gc.BrandFailed):
                FakeGdelt((200, body)).client().articles("a")

    def test_http_error_fails_the_brand(self):
        with self.assertRaises(gc.BrandFailed):
            FakeGdelt((500, "oops")).client().articles("a")

    def test_no_result_is_empty_and_logged_with_the_body(self):
        for body in ("{}", '{"articles": []}'):
            with self.subTest(body=body):
                fake, logs = FakeGdelt((200, body)), []
                client = fake.client()
                client.log = logs.append
                self.assertEqual([], client.articles("a"))
                self.assertEqual([f"GDELT HTTP 200: no article, body {body!r}, for 'a'"], logs)

    def test_empty_body_fails_the_brand(self):
        """{} is GDELT's "no article"; an empty answer may be a silent rate limit, so it must show."""
        for body in ("", "  \n"):
            with self.subTest(body=body):
                with self.assertRaises(gc.BrandFailed) as raised:
                    FakeGdelt((200, body)).client().articles("a")
                self.assertIn(f"HTTP 200 with an empty body {body!r}", str(raised.exception))

    def test_raw_control_character_in_a_title_keeps_the_brand(self):
        body = json.dumps({"articles": [gdelt_article("https://a.fr/1", "Samsung\tGalaxy  S27"),
                                        gdelt_article("https://a.fr/2", "Samsung\x01Galaxy")]})
        body = body.replace("\\t", "\t").replace("\\u0001", "\x01")
        self.assertIn("\t", body)
        candidates, counts, errors, _ = gc.collect({"SAMSUNG": "a"}, FakeGdelt((200, body)).client())
        self.assertEqual([], errors)
        self.assertEqual(["Samsung Galaxy S27"], [c["title"] for c in candidates])
        self.assertEqual({"title is blank, longer than 300 characters or holds markup or control characters": 1},
                         counts[0]["dropped"])


class CandidateTest(unittest.TestCase):

    def test_candidate_fields(self):
        found, reason = gc.candidate("SAMSUNG", gdelt_article("https://www.Example.fr/a?b=1", "  Un   titre  ",
                                                              "20261215T083005Z"))
        self.assertIsNone(reason)
        self.assertEqual({"brand": "SAMSUNG", "title": "Un titre", "url": "https://www.Example.fr/a?b=1",
                          "domain": "example.fr", "seenAt": "2026-12-15T08:30:05Z"}, found)

    def test_articles_that_cannot_become_news_are_left_out(self):
        for article, reason in (
                (gdelt_article("http://example.fr/a", "Titre"), "url is not"),
                (gdelt_article(None, "Titre"), "url is not"),
                (gdelt_article("https://example.fr/a", "<b>Titre</b>"), "title is blank"),
                (gdelt_article("https://example.fr/a", "x" * 301), "title is blank"),
                (gdelt_article("https://example.fr/a", ""), "title is blank"),
                (gdelt_article("https://example.fr/a", None), "title is blank"),
                (gdelt_article("https://example.fr/a", "Titre", seendate="2026-12-15"), "seendate"),
                (gdelt_article("https://example.be/a", "Titre", sourcecountry="Belgium"), "not a French source"),
                (gdelt_article("https://example.fr/a", "Title", language="English"), "not a French source"),
                ("https://example.fr/a", "not an object")):
            with self.subTest(article=article):
                found, why = gc.candidate("SAMSUNG", article)
                self.assertIsNone(found)
                self.assertIn(reason, why)

    def test_non_ascii_url_is_written_as_escapes_java_net_uri_reads(self):
        """Raw accents are kept by java.net.URI; their escaped form passes validate.py and the loader alike
        (checked with BrandNews.httpsHost on JDK 21, 2026-12-18)."""
        for url, written in (
                ("https://www.lalsace.fr/économie/2026/12/15/samsung",
                 "https://www.lalsace.fr/%C3%A9conomie/2026/12/15/samsung"),
                ("https://www.example.fr/l’été", "https://www.example.fr/l%E2%80%99%C3%A9t%C3%A9"),
                ("https://www.example.fr/«samsung»", "https://www.example.fr/%C2%ABsamsung%C2%BB"),
                ("https://www.example.fr/samsung–lg", "https://www.example.fr/samsung%E2%80%93lg"),
                ("https://www.example.fr/a?q=électroménager", "https://www.example.fr/a?q=%C3%A9lectrom%C3%A9nager"),
                ("https://www.example.fr/a#à-lire", "https://www.example.fr/a#%C3%A0-lire"),
                ("https://www.example.fr/caf%C3%A9-é", "https://www.example.fr/caf%C3%A9-%C3%A9")):
            with self.subTest(url=url):
                found, reason = gc.candidate("SAMSUNG", gdelt_article(url, "Titre"))
                self.assertIsNone(reason)
                self.assertEqual(written, found["url"])
                self.assertEqual(url.split("/")[2].removeprefix("www."), found["domain"])

    def test_non_ascii_host_and_lone_surrogate_are_left_out(self):
        for url in ("https://lémonde.fr/x", "https://www.example.fr/\ud800", "https://www.example.fr/é[1]"):
            with self.subTest(url=url):
                self.assertEqual((None, "url is not an absolute https URL"),
                                 gc.candidate("SAMSUNG", gdelt_article(url, "Titre")))
        self.assertEqual((None, "title is not UTF-8 text"),
                         gc.candidate("SAMSUNG", gdelt_article("https://example.fr/a", "Titre \ud800")))

    def test_urls_the_loader_cannot_parse_are_left_out(self):
        """URLs https_host used to accept but java.net.URI refuses (CTO review of GOU-4476 part 1)."""
        for url in ("https://example.fr/a%zz", "https://example.fr/50%-de-remise", "https://example.fr/x[1]",
                    "https://example.fr/a#b#c", "https://example.fr:abc/a", "https://example.123/a"):
            with self.subTest(url=url):
                found, reason = gc.candidate("SAMSUNG", gdelt_article(url, "Titre"))
                self.assertIsNone(found)
                self.assertEqual("url is not an absolute https URL", reason)

    def test_dedup_by_url_and_title_per_brand(self):
        fake = FakeGdelt(ok(gdelt_article("https://a.fr/1", "Même titre"),
                            gdelt_article("https://a.fr/1", "Autre titre"),
                            gdelt_article("https://b.fr/2", "même  TITRE"),
                            gdelt_article("https://c.fr/3", "Troisième")),
                         ok(gdelt_article("https://a.fr/1", "Même titre")))
        candidates, counts, errors, limited = gc.collect({"SAMSUNG": "a", "LG": "b"}, fake.client())
        self.assertEqual(([], False), (errors, limited))
        self.assertEqual([{"brand": "SAMSUNG", "received": 4, "kept": 2, "dropped": {"duplicate": 2}},
                          {"brand": "LG", "received": 1, "kept": 1, "dropped": {}}], counts)
        self.assertEqual([("SAMSUNG", "https://a.fr/1"), ("SAMSUNG", "https://c.fr/3"), ("LG", "https://a.fr/1")],
                         [(c["brand"], c["url"]) for c in candidates])
        self.assertNotIn("socialimage", candidates[0])

    def test_dropped_articles_are_counted_by_reason(self):
        fake = FakeGdelt(ok(gdelt_article("https://a.fr/1", "Gardé"),
                            gdelt_article("https://a.fr/2", "Belge", sourcecountry="Belgium"),
                            gdelt_article("https://a.fr/3[1]", "Crochets"),
                            gdelt_article("https://a.fr/4", "<b>Balise</b>"),
                            gdelt_article("https://a.fr/1", "Gardé bis")))
        _, counts, _, _ = gc.collect({"SAMSUNG": "a"}, fake.client())
        self.assertEqual({"brand": "SAMSUNG", "received": 5, "kept": 1, "dropped": {
            "duplicate": 1, "not a French source": 1, "url is not an absolute https URL": 1,
            "title is blank, longer than 300 characters or holds markup or control characters": 1}}, counts[0])


class MainTest(unittest.TestCase):

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = pathlib.Path(directory.name)
        self.referential = self.dir / "referential.json"
        self.write_referential(
            {"canonicalName": "SAMSUNG", "company-id": "samsung", "newsQuery": '"Samsung"'},
            {"canonicalName": "LG", "company-id": "lg", "newsQuery": '"LG Electronics"'},
            {"canonicalName": "ACER", "company-id": "acer"},
            {"canonicalName": "BEKO", "company-id": "arcelik"})
        (self.dir / "brands").mkdir()
        for company in ("samsung", "lg", "acer"):
            (self.dir / "brands" / f"{company}.json").write_text("{}", encoding="utf-8")

    def write_referential(self, *brands):
        self.referential.write_text(json.dumps({"version": 3, "brands": list(brands)}), encoding="utf-8")

    def run_main(self, fake, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = gc.main(["--referential", str(self.referential), *args], client=fake.client())
        return code, stdout.getvalue(), stderr.getvalue()

    def test_success_prints_candidates_of_brands_with_news_query(self):
        fake = FakeGdelt(ok(gdelt_article("https://a.fr/1", "Samsung", "20261214T080000Z"),
                            gdelt_article("https://a.fr/2", "Samsung 2", "20261216T080000Z")), ok())
        code, stdout, _ = self.run_main(fake)
        self.assertEqual(gc.EXIT_OK, code)
        result = json.loads(stdout)
        self.assertEqual(2, result["brands"])
        self.assertEqual(["https://a.fr/2", "https://a.fr/1"], [c["url"] for c in result["candidates"]])
        self.assertEqual(2, len(fake.calls))

    def test_candidates_are_writable_as_is_once_reviewed(self):
        fake = FakeGdelt(ok(gdelt_article("https://www.a.fr/1?x=[2]#haut", "Samsung : « 50 % » < 60 %"),
                            gdelt_article("https://a.fr/économie/l’été", "Accents bruts", "20261214T080000Z"),
                            gdelt_article("https://a.fr/2%zz", "URL refusée par java.net.URI")), ok())
        _, stdout, _ = self.run_main(fake)
        candidates = json.loads(stdout)["candidates"]
        self.assertEqual(["https://www.a.fr/1?x=[2]#haut", "https://a.fr/%C3%A9conomie/l%E2%80%99%C3%A9t%C3%A9"],
                         [c["url"] for c in candidates])
        _, company_validator = validate.validators()
        for found in candidates:
            article = dict(found, language="fr", collectedFrom="GDELT", review={
                "by": "goulven", "at": "2026-12-22T10:15:00Z", "ref": "GOU-4481/3f0c2a6e-1b2c-4d5e-8f90-a1b2c3d4e5f6"})
            self.assertIsNone(validate.news_rejection(article))
            company = {"schemaVersion": 3, "id": "samsung", "name": "Samsung", "news": [article]}
            self.assertEqual([], [error.message for error in company_validator.iter_errors(company)])

    def test_output_file(self):
        output = self.dir / "candidates.json"
        code, stdout, _ = self.run_main(FakeGdelt(ok(), ok()), "--output", str(output))
        self.assertEqual((gc.EXIT_OK, ""), (code, stdout))
        self.assertEqual([], json.loads(output.read_text(encoding="utf-8"))["candidates"])

    def test_never_writes_under_brands(self):
        fake = FakeGdelt()
        for target in (gc.BRANDS_DIR / "candidates.json", gc.BRANDS_DIR, gc.BRANDS_DIR / "sub" / ".." / "x.json",
                       self.dir / "brands" / "candidates.json"):
            with self.subTest(target=target):
                code, _, stderr = self.run_main(fake, "--output", str(target))
                self.assertEqual(gc.EXIT_USAGE, code)
                self.assertIn("brands/", stderr)
        self.assertEqual([], fake.calls)
        self.assertFalse((gc.BRANDS_DIR / "candidates.json").exists())

    def test_rate_limit_stops_with_distinct_code_and_keeps_collected_candidates(self):
        self.write_referential(*[{"canonicalName": name, "company-id": company, "newsQuery": f'"{name}"'}
                                 for name, company in (("LG", "lg"), ("SAMSUNG", "samsung"), ("ACER", "acer"))])
        fake = FakeGdelt(ok(gdelt_article("https://a.fr/1", "LG")),
                         (429, RATE_LIMIT_BODY), (429, RATE_LIMIT_BODY), (429, RATE_LIMIT_BODY))
        code, stdout, stderr = self.run_main(fake)
        self.assertEqual(gc.EXIT_RATE_LIMITED, code)
        self.assertIn("STOPPED: GDELT rate limit", stderr)
        self.assertIn("1 brand(s) not called are listed in errors", stderr)
        result = json.loads(stdout)
        self.assertEqual(["LG"], [c["brand"] for c in result["candidates"]])
        self.assertEqual(["LG"], [c["brand"] for c in result["counts"]])
        self.assertEqual([("SAMSUNG", "GDELT refused 3 times in a row (rate limit); stopped"), ("ACER", gc.NOT_CALLED)],
                         [(e["brand"], e["error"]) for e in result["errors"]])
        self.assertEqual(4, len(fake.calls))

    def test_invalid_json_fails_one_brand_and_keeps_the_others(self):
        fake = FakeGdelt((200, "not json"), ok(gdelt_article("https://a.fr/1", "LG")))
        code, stdout, _ = self.run_main(fake)
        self.assertEqual(gc.EXIT_BRAND_FAILED, code)
        result = json.loads(stdout)
        self.assertEqual(["LG"], [c["brand"] for c in result["candidates"]])
        self.assertEqual(["SAMSUNG"], [e["brand"] for e in result["errors"]])

    def test_brand_without_news_query_is_a_usage_error(self):
        code, _, stderr = self.run_main(FakeGdelt(), "--brand", "ACER")
        self.assertEqual(gc.EXIT_USAGE, code)
        self.assertIn("no newsQuery for ACER", stderr)

    def test_brand_without_company_file_is_an_error_without_call(self):
        self.write_referential({"canonicalName": "SAMSUNG", "company-id": "samsung", "newsQuery": '"Samsung"'},
                               {"canonicalName": "BEKO", "company-id": "arcelik", "newsQuery": '"Beko"'})
        fake = FakeGdelt(ok(gdelt_article("https://a.fr/1", "Samsung")))
        code, stdout, stderr = self.run_main(fake)
        self.assertEqual(gc.EXIT_BRAND_FAILED, code)
        result = json.loads(stdout)
        self.assertEqual(["SAMSUNG"], [c["brand"] for c in result["candidates"]])
        self.assertEqual(["BEKO"], [e["brand"] for e in result["errors"]])
        self.assertIn("no company file brands/arcelik.json", stderr)
        self.assertEqual(['"Samsung" sourcelang:french sourcecountry:france'], fake.calls[0][1]["query"])
        self.assertEqual(1, len(fake.calls))

    def test_trial_query_needs_one_brand_of_the_referential(self):
        fake = FakeGdelt(ok())
        self.assertEqual(gc.EXIT_USAGE, self.run_main(fake, "--query", '"Acer"')[0])
        self.assertEqual(gc.EXIT_USAGE, self.run_main(fake, "--brand", "Acer", "--query", '"Acer"')[0])
        self.assertEqual([], fake.calls)
        self.assertEqual(gc.EXIT_OK, self.run_main(fake, "--brand", "ACER", "--query", '"Acer"')[0])
        self.assertEqual(['"Acer" sourcelang:french sourcecountry:france'], fake.calls[0][1]["query"])


if __name__ == "__main__":
    unittest.main()
