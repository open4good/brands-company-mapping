"""scripts/validate.py: rules of the press articles (`news`) and `newsQuery`.

Run: python3 -m unittest discover -s tests
"""
import copy
import io
import json
import pathlib
import sys
import tempfile
import unittest
from contextlib import redirect_stderr

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import validate  # noqa: E402

ARTICLE = {
    "brand": "SAMSUNG",
    "title": "Samsung rappelle des lave-linge : « un risque d'incendie » < 1 %",
    "url": "https://www.example.fr/article?id=1",
    "domain": "example.fr",
    "language": "fr",
    "seenAt": "2026-12-15T08:30:00Z",
    "collectedFrom": "GDELT",
    "review": {"by": "goulven", "at": "2026-12-22T10:15:00Z",
               "ref": "GOU-4481/3f0c2a6e-1b2c-4d5e-8f90-a1b2c3d4e5f6"},
}


def article(**changes):
    """ARTICLE with fields replaced (None removes a field); review.<field> for the review."""
    result = copy.deepcopy(ARTICLE)
    for key, value in changes.items():
        target, field = (result["review"], key[len("review_"):]) if key.startswith("review_") else (result, key)
        if value is None:
            target.pop(field, None)
        else:
            target[field] = value
    return result


class NewsRejectionTest(unittest.TestCase):

    def test_valid_article_is_accepted(self):
        self.assertIsNone(validate.news_rejection(ARTICLE))

    def test_accepted_variants(self):
        for variant in (article(seenAt="2026-12-15T09:30:00+01:00", review_at="2026-12-15T08:30Z"),
                        article(url="https://EXAMPLE.fr/a", domain="example.fr"),
                        article(url="https://actu.example.fr/a#top", domain="actu.example.fr"),
                        article(title="x" * 300)):
            with self.subTest(variant=variant):
                self.assertIsNone(validate.news_rejection(variant))

    def assertRejected(self, candidate, reason):
        self.assertIsNotNone(validate.news_rejection(candidate))
        self.assertIn(reason, validate.news_rejection(candidate))

    def test_brand_missing(self):
        self.assertRejected(article(brand=None), "missing brand")
        self.assertRejected(article(brand="  "), "missing brand")

    def test_review_by_not_goulven(self):
        self.assertRejected(article(review_by="Goulven"), "review.by")
        self.assertRejected(article(review_by="qa"), "review.by")
        self.assertRejected(article(review=None), "review.by")

    def test_review_ref_not_issue_and_interaction(self):
        for ref in ("GOU-4481", "GOU-0/3f0c2a6e-1b2c-4d5e-8f90-a1b2c3d4e5f6", "gou-4481/3f0c2a6e-1b2c-4d5e-8f90-a1b2c3d4e5f6",
                    "https://paperclip/GOU-4481/3f0c2a6e-1b2c-4d5e-8f90-a1b2c3d4e5f6", "GOU-4481/not-a-uuid"):
            with self.subTest(ref=ref):
                self.assertRejected(article(review_ref=ref), "review.ref")

    def test_review_at_not_date_time_with_offset(self):
        for at in ("2026-12-22", "2026-12-22T10:15:00", "22/12/2026", ""):
            with self.subTest(at=at):
                self.assertRejected(article(review_at=at), "review.at is not")

    def test_seen_at_not_date_time_with_offset(self):
        self.assertRejected(article(seenAt="20261215T083000Z"), "seenAt is not")
        self.assertRejected(article(seenAt=None), "seenAt is not")

    def test_review_before_seen_at(self):
        self.assertRejected(article(review_at="2026-12-15T08:29:59Z"), "review.at is before seenAt")
        self.assertRejected(article(review_at="2026-12-15T09:00:00+01:00"), "review.at is before seenAt")

    def test_url_not_https(self):
        for url in ("http://www.example.fr/article", "//example.fr/a", "https:example.fr", "https://ex_ample.fr/a",
                    "https://example.fr/un article", "javascript:alert(1)", "https:///a"):
            with self.subTest(url=url):
                self.assertRejected(article(url=url), "url is not")

    def test_domain_not_recomputed_from_url(self):
        self.assertRejected(article(domain="www.example.fr"), "does not match url host")
        self.assertRejected(article(domain="other.fr"), "does not match url host")
        self.assertRejected(article(domain=None), "does not match url host")

    def test_title_not_plain_text(self):
        for title in ("", "   ", "x" * 301, "Samsung <b>rappelle</b>", "</a>", "<!-- x -->", "a\nb", "a\u0085b", 12):
            with self.subTest(title=title):
                self.assertRejected(article(title=title), "title is blank")

    def test_collected_from_not_gdelt(self):
        self.assertRejected(article(collectedFrom="gdelt"), "collectedFrom")

    def test_language_not_fr(self):
        self.assertRejected(article(language="French"), "language")

    def test_not_an_object(self):
        self.assertRejected("https://example.fr", "not an object")


class HttpsHostTest(unittest.TestCase):
    """https_host against the loader's BrandNews.httpsHost (java.net.URI): the Java verdicts below were measured
    with JDK 21 on 2026-12-18. https_host must never accept an URL the loader refuses."""

    # (url, host the loader reads, None when it refuses the url); \u212a is the Kelvin sign, \u017f the long s.
    SAME_AS_JAVA = (
        ("https://www.example.fr/a?b=1", "example.fr"),
        ("https://EXAMPLE.FR/x", "example.fr"),
        ("HTTPS://example.fr/x", "example.fr"),
        ("https://example.fr", "example.fr"),
        ("https://example.fr?x=1", "example.fr"),
        ("https://example.fr#", "example.fr"),
        ("https://example.fr/?#", "example.fr"),
        ("https://example.fr/x?y#", "example.fr"),
        ("https://example.fr/a%20b", "example.fr"),
        ("https://example.fr/a%2Fb", "example.fr"),
        ("https://example.fr/a/b?c=%e9", "example.fr"),
        ("https://example.fr/~user/(a)!*'$,;=+&@:x", "example.fr"),
        ("https://example.fr/@x:y;z", "example.fr"),
        ("https://example.fr/x?a=b?c", "example.fr"),
        ("https://example.fr/x?a[]=1", "example.fr"),
        ("https://example.fr/x#a[1]", "example.fr"),
        ("https://example.fr/x?a=[b]#[c]", "example.fr"),
        ("https://example.fr:/x", "example.fr"),
        ("https://example.fr:443/x", "example.fr"),
        ("https://example.fr:99999/x", "example.fr"),
        ("https://www.example.fr:8443/x", "example.fr"),
        ("https://a.b.c.example.fr/x", "a.b.c.example.fr"),
        ("https://example.f-r/x", "example.f-r"),
        ("https://exa--mple.fr/x", "exa--mple.fr"),
        ("https://localhost/x", "localhost"),
        ("https://example", "example"),
        ("https://e/x", "e"),
        # "%" not followed by two hexadecimal digits
        ("https://example.fr/a%zz", None),
        ("https://example.fr/a%2", None),
        ("https://example.fr/x?q=%", None),
        ("https://example.fr/x#%G1", None),
        ("https://ex%41mple.fr/x", None),
        # "[" or "]" in the path
        ("https://example.fr/x[1]", None),
        ("https://example.fr/a]", None),
        # two "#"
        ("https://example.fr/x#a#b", None),
        ("https://example.fr/x?a=1#b#c", None),
        # port not made of digits, or beyond an int
        ("https://example.fr:abc/x", None),
        ("https://example.fr:+80/x", None),
        ("https://example.fr:80:90/x", None),
        ("https://example.fr:99999999999/x", None),
        # no host as java.net.URI reads it
        ("https://a@b@example.fr/x", None),
        ("https://example.123/x", None),
        ("https://1.2.3.400/x", None),
        ("https://1.2.3/x", None),
        ("https://ex_ample.fr/x", None),
        ("https://-example.fr/x", None),
        ("https://example-.fr/x", None),
        ("https://\u212aexample.fr/x", None),
        ("https:///example.fr/x", None),
        ("https:/example.fr/x", None),
        ("http\u017f://example.fr/x", None),
        # character java.net.URI refuses unescaped
        ("https://example.fr/a b", None),
        ('https://example.fr/a"b', None),
        ("https://example.fr/a{b}", None),
        ("https://example.fr/a\\b", None),
        ("https://example.fr/a^b", None),
        ("https://example.fr/a|b", None),
        ("https://example.fr/a?b=c|d", None),
        ("https://example.fr/a`b", None),
        ("https://example.fr/a<b>", None),
    )
    # Accepted by java.net.URI, refused here on purpose: forms no press article uses.
    STRICTER_THAN_JAVA = (
        "https://user@example.fr/x",
        "https://1.2.3.4/x",
        "https://[::1]/x",
        "https://example.fr./x",
        "https://example.fr/é",
        "https://example.fr/\u212a",
    )

    def test_same_verdict_as_java_net_uri(self):
        for url, host in self.SAME_AS_JAVA:
            with self.subTest(url=url):
                self.assertEqual(host, validate.https_host(url))

    def test_stricter_than_java_net_uri(self):
        for url in self.STRICTER_THAN_JAVA:
            with self.subTest(url=url):
                self.assertIsNone(validate.https_host(url))

    def test_article_with_an_url_the_loader_refuses_is_rejected(self):
        for url in ("https://example.fr/a%zz", "https://example.fr/x[1]", "https://example.fr/x#a#b",
                    "https://example.fr:abc/x"):
            with self.subTest(url=url):
                self.assertIn("url is not", validate.news_rejection(article(url=url, domain="example.fr")) or "")


class ValidateRepositoryTest(unittest.TestCase):
    """The schema and the cross-file rules on a company file."""

    @classmethod
    def setUpClass(cls):
        cls.root, cls.company = validate.validators()

    def company_file(self, news):
        directory = tempfile.TemporaryDirectory(dir=validate.REPO)
        self.addCleanup(directory.cleanup)
        path = pathlib.Path(directory.name) / "samsung-electronics-co-ltd.json"
        path.write_text(json.dumps({"schemaVersion": 3, "id": path.stem, "name": "Samsung", "news": news}),
                        encoding="utf-8")
        return path

    def errors(self, path):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            count = validate.validate(path, self.company) + validate.check_news(
                path, {"SAMSUNG": "samsung-electronics-co-ltd", "LG": "lg-electronics-inc"})
        return count, stderr.getvalue()

    def test_valid_news_passes(self):
        self.assertEqual((0, ""), self.errors(self.company_file([ARTICLE])))

    def test_each_rule_violation_is_reported(self):
        news = [article(review_by="qa"), article(url="http://example.fr/a"), article(title="<i>x</i>")]
        count, stderr = self.errors(self.company_file([ARTICLE] + news))
        self.assertEqual(3, count)
        for i in (1, 2, 3):
            self.assertIn(f"news/{i}:", stderr)

    def test_brand_of_another_company_is_refused(self):
        count, stderr = self.errors(self.company_file([article(brand="LG"), article(brand="UNKNOWN")]))
        self.assertEqual(2, count)
        self.assertIn("is not a canonicalName with company-id", stderr)

    def test_schema_refuses_missing_and_unknown_fields(self):
        count, _ = self.errors(self.company_file([article(collectedFrom=None), article(socialimage="https://x.fr/i.jpg")]))
        self.assertGreaterEqual(count, 2)

    def test_news_query_needs_a_company_file(self):
        referential = {"version": 3, "brands": [
            {"canonicalName": "SAMSUNG", "company-id": "samsung-electronics-co-ltd", "newsQuery": '"Samsung"'},
            {"canonicalName": "BEKO", "company-id": "arcelik-as", "newsQuery": '"Beko"'},
            {"canonicalName": "AEG", "company-id": None, "newsQuery": '"AEG"'},
            {"canonicalName": "ACER", "company-id": "acer-inc"}]}
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            count = validate.check_news_queries(referential, {"samsung-electronics-co-ltd"})
        self.assertEqual(2, count)
        self.assertIn("BEKO/newsQuery: company-id 'arcelik-as' has no brands/arcelik-as.json", stderr.getvalue())
        self.assertIn("AEG/newsQuery: company-id None", stderr.getvalue())

    def test_news_query_syntax_is_checked(self):
        referential = {"version": 3, "brands": [
            {"canonicalName": "APPLE", "company-id": "apple-inc", "newsQuery": 'Apple (iPhone OR "Apple Watch")'},
            {"canonicalName": "SAMSUNG", "company-id": "samsung", "newsQuery": "Samsung sourcelang:french"}]}
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            self.assertEqual(1, validate.check_news_queries(referential, {"apple-inc", "samsung"}))
        self.assertIn("SAMSUNG/newsQuery: unsupported syntax at 'sourcelang:french'", stderr.getvalue())

    def test_news_query_is_optional_non_empty_string(self):
        def referential(**brand):
            return {"version": 3, "brands": [dict({"canonicalName": "SAMSUNG"}, **brand)]}
        self.assertEqual([], list(self.root.iter_errors(referential())))
        self.assertEqual([], list(self.root.iter_errors(referential(newsQuery='"Samsung"'))))
        for bad in ("", "   ", 3, None):
            with self.subTest(newsQuery=bad):
                self.assertNotEqual([], list(self.root.iter_errors(referential(newsQuery=bad))))


if __name__ == "__main__":
    unittest.main()
