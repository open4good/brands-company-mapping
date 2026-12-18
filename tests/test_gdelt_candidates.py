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

    def test_no_result_is_empty(self):
        self.assertEqual([], FakeGdelt((200, "{}")).client().articles("a"))
        self.assertEqual([], FakeGdelt((200, "")).client().articles("a"))


class CandidateTest(unittest.TestCase):

    def test_candidate_fields(self):
        found = gc.candidate("SAMSUNG", gdelt_article("https://www.Example.fr/a?b=1", "  Un   titre  ", "20261215T083005Z"))
        self.assertEqual({"brand": "SAMSUNG", "title": "Un titre", "url": "https://www.Example.fr/a?b=1",
                          "domain": "example.fr", "seenAt": "2026-12-15T08:30:05Z"}, found)

    def test_articles_that_cannot_become_news_are_left_out(self):
        for article in (gdelt_article("http://example.fr/a", "Titre"),
                        gdelt_article("https://example.fr/a", "<b>Titre</b>"),
                        gdelt_article("https://example.fr/a", "x" * 301),
                        gdelt_article("https://example.fr/a", ""),
                        gdelt_article("https://example.fr/a", "Titre", seendate="2026-12-15"),
                        gdelt_article("https://example.be/a", "Titre", sourcecountry="Belgium"),
                        gdelt_article("https://example.fr/a", "Title", language="English")):
            with self.subTest(article=article):
                self.assertIsNone(gc.candidate("SAMSUNG", article))

    def test_dedup_by_url_and_title_per_brand(self):
        fake = FakeGdelt(ok(gdelt_article("https://a.fr/1", "Même titre"),
                            gdelt_article("https://a.fr/1", "Autre titre"),
                            gdelt_article("https://b.fr/2", "même  TITRE"),
                            gdelt_article("https://c.fr/3", "Troisième")),
                         ok(gdelt_article("https://a.fr/1", "Même titre")))
        candidates, counts, errors, limited = gc.collect({"SAMSUNG": "a", "LG": "b"}, fake.client())
        self.assertEqual(([], False), (errors, limited))
        self.assertEqual([{"brand": "SAMSUNG", "received": 4, "kept": 2}, {"brand": "LG", "received": 1, "kept": 1}],
                         counts)
        self.assertEqual([("SAMSUNG", "https://a.fr/1"), ("SAMSUNG", "https://c.fr/3"), ("LG", "https://a.fr/1")],
                         [(c["brand"], c["url"]) for c in candidates])
        self.assertNotIn("socialimage", candidates[0])


class MainTest(unittest.TestCase):

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = pathlib.Path(directory.name)
        self.referential = self.dir / "referential.json"
        self.referential.write_text(json.dumps({"version": 3, "brands": [
            {"canonicalName": "SAMSUNG", "newsQuery": '"Samsung"'},
            {"canonicalName": "LG", "newsQuery": '"LG Electronics"'},
            {"canonicalName": "ACER"}]}), encoding="utf-8")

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

    def test_output_file(self):
        output = self.dir / "candidates.json"
        code, stdout, _ = self.run_main(FakeGdelt(ok(), ok()), "--output", str(output))
        self.assertEqual((gc.EXIT_OK, ""), (code, stdout))
        self.assertEqual([], json.loads(output.read_text(encoding="utf-8"))["candidates"])

    def test_never_writes_under_brands(self):
        fake = FakeGdelt()
        for target in (gc.BRANDS_DIR / "candidates.json", gc.BRANDS_DIR, gc.BRANDS_DIR / "sub" / ".." / "x.json"):
            with self.subTest(target=target):
                code, _, stderr = self.run_main(fake, "--output", str(target))
                self.assertEqual(gc.EXIT_USAGE, code)
                self.assertIn("brands/", stderr)
        self.assertEqual([], fake.calls)
        self.assertFalse((gc.BRANDS_DIR / "candidates.json").exists())

    def test_rate_limit_stops_with_distinct_code_and_keeps_collected_candidates(self):
        fake = FakeGdelt(ok(gdelt_article("https://a.fr/1", "LG")),
                         (429, RATE_LIMIT_BODY), (429, RATE_LIMIT_BODY), (429, RATE_LIMIT_BODY))
        code, stdout, stderr = self.run_main(fake, "--brand", "LG", "--brand", "SAMSUNG")
        self.assertEqual(gc.EXIT_RATE_LIMITED, code)
        self.assertIn("STOPPED: GDELT rate limit", stderr)
        result = json.loads(stdout)
        self.assertEqual(["LG"], [c["brand"] for c in result["candidates"]])
        self.assertEqual("SAMSUNG", result["errors"][0]["brand"])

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

    def test_trial_query_needs_one_brand(self):
        fake = FakeGdelt(ok())
        self.assertEqual(gc.EXIT_USAGE, self.run_main(fake, "--query", '"Acer"')[0])
        self.assertEqual(gc.EXIT_OK, self.run_main(fake, "--brand", "ACER", "--query", '"Acer"')[0])
        self.assertEqual(['"Acer" sourcelang:french sourcecountry:france'], fake.calls[0][1]["query"])


if __name__ == "__main__":
    unittest.main()
