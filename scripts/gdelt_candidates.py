#!/usr/bin/env python3
"""Collect candidate press articles from GDELT for the brands that have a
`newsQuery`, for the weekly review by Goulven (lot 4, GOU-3727).

"French sources" means `sourcelang:french` AND `sourcecountry:france`: both
filters are appended to the brand's `newsQuery`, and the returned `language`
and `sourcecountry` are checked again. Only the last 7 days are asked
(`timespan=7d`), through the GDELT DOC 2.0 API in `mode=artlist`,
`format=json`.

Each candidate is `{brand, title, url, domain, seenAt}`: `brand` is the
canonicalName, `domain` is recomputed from `url` (host without `www.`), `seenAt`
is GDELT's `seendate` (collection date, not publication) in ISO 8601 UTC.
`socialimage` and the other GDELT fields are ignored. A candidate is kept only
when `scripts/validate.py` (rules of the nudger loader) would accept it as is in
the company file once reviewed: an https URL that java.net.URI parses, a
plain-text title of 300 characters at most, and a brand whose company has a file
under `brands/` (a brand without one is reported as an error, without calling
GDELT). Candidates are deduplicated per brand by URL and by title. `counts` gives,
per brand, the articles received, kept and dropped by reason.

The script only reads the referential: it prints the candidates on stdout or
writes them to `--output`, never under `brands/`. A candidate is not an article
of the referential: it is written to a company file only after Goulven has
validated it (with a `review`).

Rate: two calls are at least 10 s apart. A refusal (HTTP 429 or GDELT's
"Please limit requests" message) is retried after 20 s, then 40 s; at the third
refusal the script stops, writes the candidates already collected, lists the
brands not called in `errors` and exits 3.

Exit codes: 0 all brands collected; 1 a brand failed (HTTP error, invalid JSON,
empty answer, no company file), the others are written; 2 usage error; 3 stopped
on GDELT's rate limit.

Usage:
  python3 scripts/gdelt_candidates.py [--output FILE] [--brand NAME ...]
  python3 scripts/gdelt_candidates.py --brand SAMSUNG --query '"Samsung"'   # trial query
No dependency besides the standard library.
"""
import argparse
import collections
import datetime
import http.client
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from validate import NEWS_LANGUAGE, NEWS_REVIEWER, NEWS_SOURCE, https_host, news_rejection  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parent.parent
REFERENTIAL = REPO / "brands-company-mapping.json"
BRANDS_DIR = REPO / "brands"

API_URL = "https://api.gdeltproject.org/api/v2/doc/doc"
FRENCH_SOURCES = "sourcelang:french sourcecountry:france"
TIMESPAN = "7d"
MAX_RECORDS = 75
MIN_INTERVAL_SECONDS = 10
RETRY_DELAYS_SECONDS = (20, 40)
MAX_REFUSALS = len(RETRY_DELAYS_SECONDS) + 1
TIMEOUT_SECONDS = 60
USER_AGENT = "open4good-brands-company-mapping/gdelt_candidates (+https://github.com/open4good/brands-company-mapping)"
RATE_LIMIT_MESSAGE = "please limit requests"

EXIT_OK, EXIT_BRAND_FAILED, EXIT_USAGE, EXIT_RATE_LIMITED = 0, 1, 2, 3


NOT_CALLED = "not called: stopped on GDELT's rate limit"


class RateLimited(Exception):
    """GDELT refused MAX_REFUSALS times in a row."""


class BrandFailed(Exception):
    """GDELT answered something else than a list of articles."""


def fetch(url):
    """GET url, return (status, body). Network errors raise BrandFailed."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return response.status, response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, http.client.HTTPException, OSError) as e:
        raise BrandFailed(f"network error: {e}") from e


class Client:
    """Calls GDELT at most once every MIN_INTERVAL_SECONDS, with retries on refusal."""

    def __init__(self, fetch=fetch, sleep=time.sleep, clock=time.monotonic, log=None):
        self.fetch, self.sleep, self.clock = fetch, sleep, clock
        self.log = log or (lambda message: print(message, file=sys.stderr))
        self.last_call = None

    def _wait(self, seconds):
        if self.last_call is not None:
            remaining = self.last_call + seconds - self.clock()
            if remaining > 0:
                self.sleep(remaining)

    def articles(self, query):
        """Articles of the query in the last TIMESPAN, from French sources."""
        url = API_URL + "?" + urllib.parse.urlencode({
            "query": f"{query} {FRENCH_SOURCES}", "mode": "artlist", "format": "json",
            "timespan": TIMESPAN, "maxrecords": MAX_RECORDS, "sort": "datedesc",
        })
        for refusal in range(MAX_REFUSALS):
            self._wait(RETRY_DELAYS_SECONDS[refusal - 1] if refusal else MIN_INTERVAL_SECONDS)
            self.last_call = self.clock()
            status, body = self.fetch(url)
            if status == 429 or RATE_LIMIT_MESSAGE in body[:200].lower():
                self.log(f"GDELT rate limit (HTTP {status}, refusal {refusal + 1}/{MAX_REFUSALS}) for {query!r}")
                continue
            if status != 200:
                raise BrandFailed(f"HTTP {status}: {body[:200].strip()}")
            if not body.strip():  # GDELT says "no article" with {}: an empty answer may be a silent rate limit
                raise BrandFailed(f"HTTP {status} with an empty body {body[:80]!r}, not GDELT's {{}} for no article")
            try:
                payload = json.loads(body, strict=False)  # a raw tab in a title must not fail the brand
            except json.JSONDecodeError:
                raise BrandFailed(f"invalid JSON: {body[:200].strip()}") from None
            if not isinstance(payload, dict) or not isinstance(payload.get("articles", []), list):
                raise BrandFailed("JSON without an articles list")
            if not payload.get("articles"):
                self.log(f"GDELT HTTP {status}: no article, body {body.strip()[:80]!r}, for {query!r}")
            return payload.get("articles", [])
        raise RateLimited(f"GDELT refused {MAX_REFUSALS} times in a row (rate limit); stopped")


def seen_at(seendate):
    """GDELT seendate (20261215T083000Z) as ISO 8601 UTC, None if unreadable."""
    try:
        parsed = datetime.datetime.strptime(seendate, "%Y%m%dT%H%M%SZ")
    except (TypeError, ValueError):
        return None
    return parsed.strftime("%Y-%m-%dT%H:%M:%SZ")


# The review the weekly checklist adds to a validated candidate. Only its form matters here: news_rejection
# then judges what the candidate brings (brand, title, url, domain, seenAt) as validate.py will judge the article.
REVIEW_PLACEHOLDER = {"by": NEWS_REVIEWER, "ref": "GOU-1/00000000-0000-0000-0000-000000000000"}


def written_article(found):
    """The company-file article a candidate becomes once Goulven validated it (review stamped at seenAt)."""
    return dict(found, language=NEWS_LANGUAGE, collectedFrom=NEWS_SOURCE,
                review=dict(REVIEW_PLACEHOLDER, at=found["seenAt"]))


def uri(url):
    """url with each non-ASCII character as its UTF-8 %XX escapes (an IRI written as an URI, RFC 3987 3.1):
    java.net.URI reads a raw accent in the path, query or fragment, validate.py only its escapes, so the
    written article passes both. A non-ASCII host becomes escapes that both refuse. A lone surrogate is left
    as is, so the url is refused."""
    if not isinstance(url, str):
        return url
    try:
        return "".join(c if c.isascii() else urllib.parse.quote(c, safe="") for c in url)
    except UnicodeEncodeError:
        return url


def candidate(brand, article):
    """(candidate, None) of a GDELT article that validate.py would accept as is once reviewed, else
    (None, reason). A non-ASCII character of the url is written as escapes (uri)."""
    if not isinstance(article, dict):
        return None, "not an object"
    if article.get("language") != "French" or str(article.get("sourcecountry", "")).lower() != "france":
        return None, "not a French source"
    seen = seen_at(article.get("seendate"))
    if seen is None:
        return None, "seendate is not a GDELT date"
    title, url = article.get("title"), uri(article.get("url"))
    found = {"brand": brand, "title": " ".join(title.split()) if isinstance(title, str) else "", "url": url,
             "domain": https_host(url), "seenAt": seen}
    try:
        found["title"].encode("utf-8")
    except UnicodeEncodeError:  # a lone surrogate: the candidates file could not be written
        return None, "title is not UTF-8 text"
    reason = news_rejection(written_article(found))
    return (None, reason) if reason else (found, None)


def collect(queries, client):
    """(candidates, counts, errors, rate_limited) for {brand: newsQuery}; counts gives, per collected brand,
    the articles received, kept and dropped by reason ("duplicate", "not a French source" or the rule of
    validate.py the article breaks). Every brand is in counts or in errors, those not called after a
    rate-limit stop included."""
    candidates, counts, errors = [], [], []
    brands = list(queries)
    for i, brand in enumerate(brands):
        query = queries[brand]
        try:
            articles = client.articles(query)
        except BrandFailed as e:
            errors.append({"brand": brand, "error": str(e)})
            client.log(f"{brand}: {e}")
            continue
        except RateLimited as e:
            errors.append({"brand": brand, "error": str(e)})
            errors += [{"brand": later, "error": NOT_CALLED} for later in brands[i + 1:]]
            return candidates, counts, errors, True
        urls, titles, dropped = set(), set(), collections.Counter()
        for article in articles:
            found, reason = candidate(brand, article)
            if found is not None and (found["url"] in urls or found["title"].casefold() in titles):
                found, reason = None, "duplicate"
            if found is None:
                dropped[reason] += 1
                continue
            urls.add(found["url"])
            titles.add(found["title"].casefold())
            candidates.append(found)
        counts.append({"brand": brand, "received": len(articles), "kept": len(urls),
                       "dropped": dict(sorted(dropped.items()))})
        client.log(f"{brand}: {len(articles)} article(s) received, {len(urls)} kept, dropped {dict(dropped)}")
    return candidates, counts, errors, False


def news_queries(referential, brands=None, query=None):
    """{canonicalName: newsQuery} of the brands to collect; the trial query replaces it for one brand."""
    known = {b.get("canonicalName"): b for b in referential.get("brands", [])}
    if query is not None:
        if brands[0] not in known:
            raise ValueError(f"{brands[0]} is not a canonicalName of the referential")
        return {brands[0]: query}
    queries = {name: b["newsQuery"] for name, b in known.items() if b.get("newsQuery")}
    if brands:
        missing = [b for b in brands if b not in queries]
        if missing:
            raise ValueError(f"no newsQuery for {', '.join(missing)}")
        return {b: queries[b] for b in brands}
    return queries


def with_company_file(referential, queries, brands_dir):
    """(queries of the brands whose company has a file under brands_dir, errors for the others): validate.py
    refuses an article whose brand's company-id is not the company file, so none of theirs could be written."""
    company_ids = {path.stem for path in brands_dir.glob("*.json")}
    company_of = {b.get("canonicalName"): b.get("company-id") for b in referential.get("brands", [])}
    writable = {brand: query for brand, query in queries.items() if company_of.get(brand) in company_ids}
    errors = [{"brand": brand, "error": f"no company file brands/{company_of.get(brand)}.json: "
                                        f"its articles could not be written, GDELT not called"}
              for brand in queries if brand not in writable]
    return writable, errors


def inside(path, directory):
    resolved, directory = path.resolve(), directory.resolve()
    return resolved == directory or directory in resolved.parents


def main(argv=None, client=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--output", type=pathlib.Path, help="JSON file to write (default: stdout), never under brands/")
    parser.add_argument("--brand", action="append", help="canonicalName to collect (repeatable; default: all with a newsQuery)")
    parser.add_argument("--query", help="trial query instead of the newsQuery, with exactly one --brand")
    parser.add_argument("--referential", type=pathlib.Path, default=REFERENTIAL, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    brands_dir = args.referential.parent / "brands"
    if args.output is not None and any(inside(args.output, d) for d in (BRANDS_DIR, brands_dir)):
        print("error: --output must not be under brands/ (candidates are not reviewed articles)", file=sys.stderr)
        return EXIT_USAGE
    if args.query is not None and (not args.brand or len(args.brand) != 1 or not args.query.strip()):
        print("error: --query needs a non-empty query and exactly one --brand", file=sys.stderr)
        return EXIT_USAGE
    try:
        referential = json.loads(args.referential.read_text(encoding="utf-8"))
        queries = news_queries(referential, args.brand, args.query)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return EXIT_USAGE

    writable, errors = with_company_file(referential, queries, brands_dir)
    for error in errors:
        print(f"{error['brand']}: {error['error']}", file=sys.stderr)
    candidates, counts, collect_errors, rate_limited = collect(writable, client or Client())
    errors += collect_errors
    candidates.sort(key=lambda c: c["seenAt"], reverse=True)
    candidates.sort(key=lambda c: c["brand"])
    result = {
        "generatedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "GDELT DOC 2.0 artlist",
        "filter": FRENCH_SOURCES,
        "timespan": TIMESPAN,
        "brands": len(queries),
        "candidates": candidates,
        "counts": counts,
        "errors": errors,
    }
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output is None:
        sys.stdout.write(text)
    else:
        args.output.write_text(text, encoding="utf-8")
    print(f"{len(candidates)} candidate(s) for {len(queries)} brand(s), {len(errors)} error(s)", file=sys.stderr)
    if rate_limited:
        not_called = sum(error["error"] == NOT_CALLED for error in errors)
        print(f"STOPPED: GDELT rate limit reached 3 times in a row; the candidates already collected are written, "
              f"{not_called} brand(s) not called are listed in errors. "
              f"Run again later, or through the 'GDELT candidates' GitHub Actions workflow.", file=sys.stderr)
        return EXIT_RATE_LIMITED
    return EXIT_BRAND_FAILED if errors else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
