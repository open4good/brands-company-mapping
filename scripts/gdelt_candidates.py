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
`socialimage` and the other GDELT fields are ignored. Articles without an https
URL or with a title the nudger loader would refuse are left out. Candidates are
deduplicated per brand by URL and by title.

The script only reads the referential: it prints the candidates on stdout or
writes them to `--output`, never under `brands/`. A candidate is not an article
of the referential: it is written to a company file only after Goulven has
validated it (with a `review`).

Rate: two calls are at least 10 s apart. A refusal (HTTP 429 or GDELT's
"Please limit requests" message) is retried after 20 s, then 40 s; at the third
refusal the script stops, writes the candidates already collected and exits 3.

Exit codes: 0 all brands collected; 1 a brand failed (HTTP error, invalid JSON),
the others are written; 2 usage error; 3 stopped on GDELT's rate limit.

Usage:
  python3 scripts/gdelt_candidates.py [--output FILE] [--brand NAME ...]
  python3 scripts/gdelt_candidates.py --brand SAMSUNG --query '"Samsung"'   # trial query
No dependency besides the standard library.
"""
import argparse
import datetime
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from validate import https_host, plain_title  # noqa: E402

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
    except (urllib.error.URLError, TimeoutError, OSError) as e:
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
                self.log(f"GDELT rate limit ({refusal + 1}/{MAX_REFUSALS}) for {query!r}")
                continue
            if status != 200:
                raise BrandFailed(f"HTTP {status}: {body[:200].strip()}")
            if not body.strip():
                return []
            try:
                payload = json.loads(body)
            except json.JSONDecodeError:
                raise BrandFailed(f"invalid JSON: {body[:200].strip()}") from None
            if not isinstance(payload, dict) or not isinstance(payload.get("articles", []), list):
                raise BrandFailed("JSON without an articles list")
            return payload.get("articles", [])
        raise RateLimited(f"GDELT refused {MAX_REFUSALS} times in a row (rate limit); stopped")


def seen_at(seendate):
    """GDELT seendate (20261215T083000Z) as ISO 8601 UTC, None if unreadable."""
    try:
        parsed = datetime.datetime.strptime(seendate, "%Y%m%dT%H%M%SZ")
    except (TypeError, ValueError):
        return None
    return parsed.strftime("%Y-%m-%dT%H:%M:%SZ")


def candidate(brand, article):
    """Candidate of a GDELT article, None when it cannot become a press article."""
    if not isinstance(article, dict):
        return None
    if article.get("language") != "French" or str(article.get("sourcecountry", "")).lower() != "france":
        return None
    title = " ".join(str(article.get("title") or "").split())
    url = article.get("url")
    domain = https_host(url)
    seen = seen_at(article.get("seendate"))
    if domain is None or seen is None or not plain_title(title):
        return None
    return {"brand": brand, "title": title, "url": url, "domain": domain, "seenAt": seen}


def collect(queries, client):
    """(candidates, counts, errors, rate_limited) for {brand: newsQuery};
    counts gives, per collected brand, the articles received and kept."""
    candidates, counts, errors = [], [], []
    for brand, query in queries.items():
        try:
            articles = client.articles(query)
        except BrandFailed as e:
            errors.append({"brand": brand, "error": str(e)})
            client.log(f"{brand}: {e}")
            continue
        except RateLimited as e:
            errors.append({"brand": brand, "error": str(e)})
            return candidates, counts, errors, True
        urls, titles = set(), set()
        for article in articles:
            found = candidate(brand, article)
            if found is None:
                continue
            title_key = found["title"].casefold()
            if found["url"] in urls or title_key in titles:
                continue
            urls.add(found["url"])
            titles.add(title_key)
            candidates.append(found)
        counts.append({"brand": brand, "received": len(articles), "kept": len(urls)})
        client.log(f"{brand}: {len(articles)} article(s) received, {len(urls)} kept")
    return candidates, counts, errors, False


def news_queries(referential, brands=None, query=None):
    """{canonicalName: newsQuery} of the brands to collect."""
    queries = {b["canonicalName"]: b["newsQuery"] for b in referential.get("brands", []) if b.get("newsQuery")}
    if query is not None:
        return {brands[0]: query}
    if brands:
        missing = [b for b in brands if b not in queries]
        if missing:
            raise ValueError(f"no newsQuery for {', '.join(missing)}")
        return {b: queries[b] for b in brands}
    return queries


def inside_brands_dir(path):
    resolved = path.resolve()
    return resolved == BRANDS_DIR or BRANDS_DIR in resolved.parents


def main(argv=None, client=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--output", type=pathlib.Path, help="JSON file to write (default: stdout), never under brands/")
    parser.add_argument("--brand", action="append", help="canonicalName to collect (repeatable; default: all with a newsQuery)")
    parser.add_argument("--query", help="trial query instead of the newsQuery, with exactly one --brand")
    parser.add_argument("--referential", type=pathlib.Path, default=REFERENTIAL, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    if args.output is not None and inside_brands_dir(args.output):
        print("error: --output must not be under brands/ (candidates are not reviewed articles)", file=sys.stderr)
        return EXIT_USAGE
    if args.query is not None and (not args.brand or len(args.brand) != 1 or not args.query.strip()):
        print("error: --query needs a non-empty query and exactly one --brand", file=sys.stderr)
        return EXIT_USAGE
    try:
        queries = news_queries(json.loads(args.referential.read_text(encoding="utf-8")), args.brand, args.query)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return EXIT_USAGE

    candidates, counts, errors, rate_limited = collect(queries, client or Client())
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
        print("STOPPED: GDELT rate limit reached 3 times in a row; the candidates already collected are written. "
              "Run again later, or through the 'GDELT candidates' GitHub Actions workflow.", file=sys.stderr)
        return EXIT_RATE_LIMITED
    return EXIT_BRAND_FAILED if errors else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
