"""scripts/gdelt_candidates.py on GAL files made here (no access to GDELT).

Run: python3 -m unittest discover -s tests
"""
import datetime
import gzip
import http.server
import io
import json
import pathlib
import socket
import sys
import tempfile
import threading
import unittest
import unittest.mock
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import gdelt_candidates as gc  # noqa: E402
import validate  # noqa: E402
from news_query import Query  # noqa: E402

NOW = datetime.datetime(2026, 12, 22, 9, 30, tzinfo=datetime.timezone.utc)
FIRST_DAY = datetime.datetime(2026, 12, 15, tzinfo=datetime.timezone.utc)
MINUTE = FIRST_DAY.replace(hour=8, minute=30)
MEDIA = {"example.fr", "a.fr", "b.fr", "c.fr", "lalsace.fr"}


def gal_article(url, title, desc="", **extra):
    """An article as GAL gives it; `date` is older than the file, `domain` is not trusted."""
    return dict({"date": "2026-12-04T06:59:40.000Z", "url": url, "domain": "ignored.example", "outletName": "Exemple",
                 "title": title, "image": "https://img.example.fr/a.jpg", "desc": desc, "lang": "fr", "author": ""},
                **extra)


def gal_file(*articles):
    """The gzip bytes of a file; an article given as bytes is written as is."""
    return gzip.compress(b"\n".join(a if isinstance(a, bytes) else json.dumps(a).encode() for a in articles) + b"\n")


class FakeGal:
    """Files by minute, or an exception to raise. Each day has a file without match at 00:00 unless told."""

    def __init__(self, files=None, empty_days=()):
        self.asked = []
        self.files = {FIRST_DAY + datetime.timedelta(days=i): gal_file(gal_article("https://a.fr/0", "Rien"))
                      for i in range(gc.DAYS) if i not in empty_days}
        self.files.update(files or {})

    def file(self, minute):
        self.asked.append(minute)
        found = self.files.get(minute)
        if isinstance(found, Exception):
            raise found
        return found


def collect(gal, **queries):
    return gc.collect({brand: Query(query) for brand, query in queries.items()}, MEDIA, gal, FIRST_DAY)


class GalTest(unittest.TestCase):
    """Real HTTP exchanges with a local server that answers `self.answers` in order."""

    def setUp(self):
        test = self
        self.answers, self.paths, self.slept, self.clients = [], [], [], set()

        class Handler(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self):
                test.paths.append(self.path)
                test.clients.add(self.client_address)
                status, body = test.answers.pop(0)
                self.send_response(status)
                self.send_header("Content-Length", str(len(body) + (10 if status == 200 and body == b"cut" else 0)))
                self.end_headers()
                self.wfile.write(body)
                self.close_connection = body == b"cut"

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        server.daemon_threads = True
        threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.gal = gc.Gal(f"http://127.0.0.1:{server.server_port}/gal/", sleep=self.slept.append)
        self.addCleanup(lambda: getattr(self.gal.local, "connection", None) and self.gal.local.connection.close())

    def test_file_of_a_minute_and_normal_404_on_one_connection(self):
        self.answers = [(200, b"gz"), (404, b"no such object"), (200, b"")]
        self.assertEqual([b"gz", None, b""], [self.gal.file(MINUTE) for _ in range(3)])
        self.assertEqual("/gal/20261215083000.gal.json.gz", self.paths[0])
        self.assertEqual((1, []), (len(self.clients), self.slept))

    def test_error_is_retried(self):
        self.answers = [(503, b""), (200, b"cut"), (200, b"gz")]
        self.assertEqual(b"gz", self.gal.file(MINUTE))
        self.assertEqual(list(gc.RETRY_DELAYS_SECONDS), self.slept)

    def test_third_failure_is_unread(self):
        for answer, message in (((503, b""), "HTTP 503"), ((403, b""), "HTTP 403"), ((200, b"cut"), "IncompleteRead")):
            with self.subTest(answer=answer):
                self.answers = [answer] * 3
                with self.assertRaisesRegex(gc.Unread, message):
                    self.gal.file(MINUTE)
                self.assertEqual([], self.answers)

    def test_no_server_is_unread(self):
        with socket.socket() as free:
            free.bind(("127.0.0.1", 0))
            port = free.getsockname()[1]
        with self.assertRaisesRegex(gc.Unread, "network error: ConnectionRefusedError"):
            gc.Gal(f"http://127.0.0.1:{port}/", sleep=self.slept.append).file(MINUTE)


class CollectTest(unittest.TestCase):

    def test_reads_every_minute_of_the_7_days_once_for_all_brands(self):
        gal = FakeGal({MINUTE: gal_file(gal_article("https://a.fr/1", "Samsung et LG"))})
        candidates, _, days, errors = collect(gal, SAMSUNG="Samsung", LG="LG")
        self.assertEqual(["SAMSUNG", "LG"], [c["brand"] for c in candidates])
        self.assertEqual([], errors)
        self.assertEqual(7 * 24 * 60, len(gal.asked))
        self.assertEqual(7 * 24 * 60, len(set(gal.asked)))
        self.assertEqual((FIRST_DAY, FIRST_DAY + datetime.timedelta(days=7, minutes=-1)),
                         (min(gal.asked), max(gal.asked)))
        self.assertEqual({"day": "2026-12-15", "files": 2, "frenchArticles": 2, "invalidLines": 0}, days[0])

    def test_seen_at_is_the_minute_of_the_file_and_the_first_file_wins(self):
        gal = FakeGal({MINUTE + datetime.timedelta(days=1): gal_file(gal_article("https://a.fr/1", "Samsung")),
                       MINUTE: gal_file(gal_article("https://a.fr/1", "Samsung"))})
        candidates, counts, _, _ = collect(gal, SAMSUNG="Samsung")
        self.assertEqual(["2026-12-15T08:30:00Z"], [c["seenAt"] for c in candidates])
        self.assertEqual([{"brand": "SAMSUNG", "received": 2, "kept": 1, "dropped": {"duplicate": 1}}], counts)

    def test_description_is_searched_and_other_languages_are_ignored(self):
        gal = FakeGal({MINUTE: gal_file(gal_article("https://a.fr/1", "Un téléviseur", "Signé Samsung"),
                                        gal_article("https://a.fr/2", "Samsung", lang="en"),
                                        gal_article("https://a.fr/3", "Samsung", lang=None))})
        candidates, counts, _, _ = collect(gal, SAMSUNG="Samsung")
        self.assertEqual(["https://a.fr/1"], [c["url"] for c in candidates])
        self.assertEqual(1, counts[0]["received"])

    def test_invalid_line_is_counted_and_keeps_the_others(self):
        raw_tab = json.dumps(gal_article("https://a.fr/2", "Samsung\tGalaxy")).replace("\\t", "\t").encode()
        self.assertIn(b"\t", raw_tab)
        gal = FakeGal({MINUTE: gal_file(b'{"title": "Samsung", "lang": "fr"', b"[1]", b"\xff", b"[" * 200000, raw_tab,
                                        gal_article("https://a.fr/3", None, None),
                                        gal_article("https://a.fr/1", "Samsung"))})
        candidates, _, days, errors = collect(gal, SAMSUNG="Samsung")
        self.assertEqual(["Samsung Galaxy", "Samsung"], [c["title"] for c in candidates])
        self.assertEqual((4, []), (days[0]["invalidLines"], errors))

    def test_unread_file_is_an_error_of_its_day_and_keeps_the_others(self):
        whole = gal_file(gal_article("https://a.fr/9", "Samsung perdu"))
        for broken, message in ((gc.Unread("HTTP 503"), "HTTP 503"), (whole[:-12], "invalid gzip"),
                                (b"<html>", "invalid gzip"), (whole[:10] + b"\xff" * 20, "invalid gzip")):
            with self.subTest(message=message, broken=broken):
                gal = FakeGal({MINUTE: broken,
                               MINUTE.replace(hour=9): gal_file(gal_article("https://a.fr/1", "Samsung"))})
                candidates, _, _, errors = collect(gal, SAMSUNG="Samsung")
                self.assertEqual(["https://a.fr/1"], [c["url"] for c in candidates])
                self.assertEqual(["2026-12-15"], [e["day"] for e in errors])
                self.assertIn(f"1 unread file(s), first: 08:30 {message}", errors[0]["error"])

    def test_day_without_file_or_without_french_article_is_an_error(self):
        gal = FakeGal({FIRST_DAY: gal_file(gal_article("https://a.fr/1", "Samsung", language="fr", lang=None))},
                      empty_days=(3,))
        _, _, _, errors = collect(gal, SAMSUNG="Samsung")
        self.assertEqual([{"day": "2026-12-15", "error": "no French-language article in 1 file(s)"},
                          {"day": "2026-12-18", "error": "no file read"}], errors)

    def test_source_down_stops_asking(self):
        gal = FakeGal(empty_days=range(gc.DAYS))
        gal.files = {FIRST_DAY + datetime.timedelta(minutes=i): gc.Unread("HTTP 503") for i in range(gc.DAYS * 1440)}
        _, _, _, errors = collect(gal, SAMSUNG="Samsung")
        self.assertLess(len(gal.asked), gc.MAX_UNREAD_FILES + gc.CONNECTIONS + 1)
        self.assertIn({"day": "2026-12-21",
                       "error": "1440 unread file(s), first: 00:00 not asked after 50 unread files"}, errors)


class CandidateTest(unittest.TestCase):

    def test_candidate_fields(self):
        found, reason = gc.candidate("SAMSUNG", gal_article("https://www.Example.fr/a?b=1", "  Un   titre  "),
                                        MINUTE, MEDIA)
        self.assertIsNone(reason)
        self.assertEqual({"brand": "SAMSUNG", "title": "Un titre", "url": "https://www.Example.fr/a?b=1",
                          "domain": "example.fr", "seenAt": "2026-12-15T08:30:00Z"}, found)

    def test_articles_that_cannot_become_news_are_left_out(self):
        for article, reason in (
                (gal_article("http://example.fr/a", "Titre"), "url is not"),
                (gal_article(None, "Titre"), "url is not"),
                (gal_article("https://example.fr/a", "<b>Titre</b>"), "title is blank"),
                (gal_article("https://example.fr/a", "x" * 301), "title is blank"),
                (gal_article("https://example.fr/a", ""), "title is blank"),
                (gal_article("https://example.fr/a", None), "title is blank"),
                (gal_article("https://auchan.fr/a", "Titre"), "not a listed French media"),
                (gal_article("https://promo.example.fr/a", "Titre"), "not a listed French media"),
                (gal_article("https://auchan.fr/a", "Titre", domain="example.fr"), "not a listed French media")):
            with self.subTest(article=article):
                found, why = gc.candidate("SAMSUNG", article, MINUTE, MEDIA)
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
                found, reason = gc.candidate("SAMSUNG", gal_article(url, "Titre"), MINUTE, MEDIA)
                self.assertIsNone(reason)
                self.assertEqual(written, found["url"])
                self.assertEqual(url.split("/")[2].removeprefix("www."), found["domain"])

    def test_non_ascii_host_and_lone_surrogate_are_left_out(self):
        for url in ("https://lémonde.fr/x", "https://www.example.fr/\ud800", "https://www.example.fr/é[1]"):
            with self.subTest(url=url):
                self.assertEqual((None, "url is not an absolute https URL"),
                                 gc.candidate("SAMSUNG", gal_article(url, "Titre"), MINUTE, MEDIA))
        self.assertEqual((None, "title is not UTF-8 text"),
                         gc.candidate("SAMSUNG", gal_article("https://example.fr/a", "Titre \ud800"), MINUTE, MEDIA))

    def test_urls_the_loader_cannot_parse_are_left_out(self):
        """URLs https_host used to accept but java.net.URI refuses (CTO review of GOU-4476 part 1)."""
        for url in ("https://example.fr/a%zz", "https://example.fr/50%-de-remise", "https://example.fr/x[1]",
                    "https://example.fr/a#b#c", "https://example.fr:abc/a", "https://example.123/a"):
            with self.subTest(url=url):
                found, reason = gc.candidate("SAMSUNG", gal_article(url, "Titre"), MINUTE, MEDIA)
                self.assertIsNone(found)
                self.assertEqual("url is not an absolute https URL", reason)

    def test_dedup_by_url_and_title_per_brand(self):
        gal = FakeGal({MINUTE: gal_file(gal_article("https://a.fr/1", "Même titre Samsung LG"),
                                        gal_article("https://a.fr/1", "Autre titre Samsung"),
                                        gal_article("https://b.fr/2", "même  TITRE Samsung lg"),
                                        gal_article("https://c.fr/3", "Troisième Samsung"))})
        candidates, counts, _, errors = collect(gal, SAMSUNG="Samsung", LG="LG")
        self.assertEqual([], errors)
        self.assertEqual([{"brand": "SAMSUNG", "received": 4, "kept": 2, "dropped": {"duplicate": 2}},
                          {"brand": "LG", "received": 2, "kept": 1, "dropped": {"duplicate": 1}}], counts)
        self.assertEqual({("SAMSUNG", "https://a.fr/1"), ("SAMSUNG", "https://c.fr/3"), ("LG", "https://a.fr/1")},
                         {(c["brand"], c["url"]) for c in candidates})
        self.assertEqual({"brand", "title", "url", "domain", "seenAt"}, set(candidates[0]))

    def test_dropped_articles_are_counted_by_reason(self):
        gal = FakeGal({MINUTE: gal_file(gal_article("https://a.fr/1", "Samsung"),
                                        gal_article("https://auchan.fr/2", "Samsung en promotion"),
                                        gal_article("https://a.fr/3[1]", "Samsung crochets"),
                                        gal_article("https://a.fr/4", "<b>Samsung</b>"),
                                        gal_article("https://a.fr/1", "Samsung bis"))})
        _, counts, _, _ = collect(gal, SAMSUNG="Samsung")
        self.assertEqual({"brand": "SAMSUNG", "received": 5, "kept": 1, "dropped": {
            "duplicate": 1, "not a listed French media": 1, "url is not an absolute https URL": 1,
            "title is blank, longer than 300 characters or holds markup or control characters": 1}}, counts[0])

    def test_media_list_is_made_of_unique_hosts(self):
        lines = [line for line in gc.FRENCH_MEDIA.read_text(encoding="utf-8").splitlines() if line and line[0] != "#"]
        self.assertEqual(sorted(set(lines)), sorted(lines))
        self.assertEqual(set(lines), gc.read_media())
        for line in lines:
            with self.subTest(line=line):
                self.assertEqual(line, validate.https_host(f"https://www.{line}/"))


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

    def run_main(self, gal, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr), \
                unittest.mock.patch.object(gc, "read_media", return_value=MEDIA):
            code = gc.main(["--referential", str(self.referential), *args], gal=gal, now=NOW)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_success_prints_candidates_of_brands_with_news_query(self):
        gal = FakeGal({MINUTE: gal_file(gal_article("https://a.fr/1", "Samsung")),
                       MINUTE.replace(day=16): gal_file(gal_article("https://a.fr/2", "Samsung 2 Acer"))})
        code, stdout, _ = self.run_main(gal)
        self.assertEqual(gc.EXIT_OK, code)
        result = json.loads(stdout)
        self.assertEqual((2, [], 7), (result["brands"], result["errors"], len(result["days"])))
        self.assertEqual(["https://a.fr/2", "https://a.fr/1"], [c["url"] for c in result["candidates"]])
        self.assertEqual([("SAMSUNG", 2), ("LG", 0)], [(c["brand"], c["received"]) for c in result["counts"]])

    def test_candidates_are_writable_as_is_once_reviewed(self):
        gal = FakeGal({MINUTE: gal_file(gal_article("https://www.a.fr/1?x=[2]#haut", "Samsung : « 50 % » < 60 %"),
                                        gal_article("https://a.fr/économie/l’été", "Samsung, accents bruts"),
                                        gal_article("https://a.fr/2%zz", "Samsung, URL refusée par java.net.URI"))})
        _, stdout, _ = self.run_main(gal)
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
        code, stdout, _ = self.run_main(FakeGal(), "--output", str(output))
        self.assertEqual((gc.EXIT_OK, ""), (code, stdout))
        self.assertEqual([], json.loads(output.read_text(encoding="utf-8"))["candidates"])

    def test_never_writes_under_brands(self):
        fake = FakeGal()
        for target in (gc.BRANDS_DIR / "candidates.json", gc.BRANDS_DIR, gc.BRANDS_DIR / "sub" / ".." / "x.json",
                       self.dir / "brands" / "candidates.json"):
            with self.subTest(target=target):
                code, _, stderr = self.run_main(fake, "--output", str(target))
                self.assertEqual(gc.EXIT_USAGE, code)
                self.assertIn("brands/", stderr)
        self.assertEqual([], fake.asked)
        self.assertFalse((gc.BRANDS_DIR / "candidates.json").exists())

    def test_missing_data_exits_1_and_keeps_the_candidates(self):
        for missing in ({"files": {MINUTE.replace(hour=9): gc.Unread("HTTP 503")}}, {"empty_days": (3,)}):
            with self.subTest(missing=missing):
                gal = FakeGal(**missing)
                gal.files[MINUTE] = gal_file(gal_article("https://a.fr/1", "Samsung"))
                code, stdout, stderr = self.run_main(gal)
                self.assertEqual(gc.EXIT_INCOMPLETE, code)
                result = json.loads(stdout)
                self.assertEqual((1, 1), (len(result["candidates"]), len(result["errors"])))
                self.assertIn(f"{result['errors'][0]['day']}: {result['errors'][0]['error']}", stderr)

    def test_unsupported_query_is_an_error_of_its_brand_never_zero_result(self):
        self.write_referential({"canonicalName": "SAMSUNG", "company-id": "samsung",
                                "newsQuery": "Samsung sourcelang:x"},
                               {"canonicalName": "LG", "company-id": "lg", "newsQuery": '"LG Electronics"'})
        gal = FakeGal({MINUTE: gal_file(gal_article("https://a.fr/1", "LG Electronics et Samsung"))})
        code, stdout, _ = self.run_main(gal)
        self.assertEqual(gc.EXIT_INCOMPLETE, code)
        result = json.loads(stdout)
        self.assertEqual((["LG"], ["LG"]), ([c["brand"] for c in result["candidates"]],
                                           [c["brand"] for c in result["counts"]]))
        self.assertEqual([{"brand": "SAMSUNG", "error": "newsQuery 'Samsung sourcelang:x': "
                                                        "unsupported syntax at 'sourcelang:x'"}], result["errors"])

    def test_brand_without_news_query_is_a_usage_error(self):
        code, _, stderr = self.run_main(FakeGal(), "--brand", "ACER")
        self.assertEqual(gc.EXIT_USAGE, code)
        self.assertIn("no newsQuery for ACER", stderr)

    def test_brand_without_company_file_is_an_error(self):
        self.write_referential({"canonicalName": "SAMSUNG", "company-id": "samsung", "newsQuery": '"Samsung"'},
                               {"canonicalName": "BEKO", "company-id": "arcelik", "newsQuery": '"Beko"'})
        gal = FakeGal({MINUTE: gal_file(gal_article("https://a.fr/1", "Samsung et Beko"))})
        code, stdout, stderr = self.run_main(gal)
        self.assertEqual(gc.EXIT_INCOMPLETE, code)
        result = json.loads(stdout)
        self.assertEqual(["SAMSUNG"], [c["brand"] for c in result["candidates"]])
        self.assertEqual(["BEKO"], [e["brand"] for e in result["errors"]])
        self.assertIn("no company file brands/arcelik.json", stderr)

    def test_nothing_is_read_when_no_brand_can_be_collected(self):
        gal = FakeGal()
        code, stdout, _ = self.run_main(gal, "--brand", "ACER", "--query", "Acer OR Asus")
        self.assertEqual((gc.EXIT_INCOMPLETE, []), (code, gal.asked))
        self.assertIn("OR goes inside parentheses", json.loads(stdout)["errors"][0]["error"])

    def test_trial_query_needs_one_brand_of_the_referential(self):
        gal = FakeGal({MINUTE: gal_file(gal_article("https://a.fr/1", "Acer"))})
        self.assertEqual(gc.EXIT_USAGE, self.run_main(gal, "--query", '"Acer"')[0])
        self.assertEqual(gc.EXIT_USAGE, self.run_main(gal, "--brand", "Acer", "--query", '"Acer"')[0])
        self.assertEqual([], gal.asked)
        code, stdout, _ = self.run_main(gal, "--brand", "ACER", "--query", '"Acer"')
        self.assertEqual((gc.EXIT_OK, ["ACER"]), (code, [c["brand"] for c in json.loads(stdout)["candidates"]]))


if __name__ == "__main__":
    unittest.main()
