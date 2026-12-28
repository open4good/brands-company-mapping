#!/usr/bin/env python3
"""Collect candidate press articles from GDELT for the brands that have a
`newsQuery`, for the weekly review by Goulven (lot 4, GOU-3727).

The source is the GDELT Article List (GAL): one static gzip file per minute, one
JSON article per line. The files of the last 7 complete UTC days are read once
for all the brands, over 12 connections at most, without anything written on
disk. Most minutes have no file: a 404 is normal.

"French sources" means `lang` = `fr` AND a url host listed in
`scripts/french_media.txt`, a list reviewed in PR (GAL has no country). The
`newsQuery` is evaluated here, on the title and the description
(`scripts/news_query.py`).

Each candidate is `{brand, title, url, domain, seenAt}`: `brand` is the
canonicalName, `domain` is recomputed from `url` (host without `www.`), `seenAt`
is the minute of the file (collection date, not publication: GAL's `date` may be
weeks older) in ISO 8601 UTC. The other GAL fields are ignored. A candidate is
kept only when `scripts/validate.py` (rules of the nudger loader) would accept it
as is in the company file once reviewed: an https URL that java.net.URI parses, a
plain-text title of 300 characters at most, and a brand whose company has a file
under `brands/` (a brand without one is reported as an error). Candidates are
deduplicated per brand by URL and by title, the first collected wins. `counts`
gives, per brand, the French-language articles its query matches (received), kept
and dropped by reason; `days` gives, per day, the files, French-language articles
and invalid lines read.

The script only reads the referential: it prints the candidates on stdout or
writes them to `--output`, never under `brands/`. A candidate is not an article
of the referential: it is written to a company file only after Goulven has
validated it (with a `review`).

Missing data shows in `errors`: a file still unreadable after 3 attempts, a day
without any file or without any French-language article, a brand whose `newsQuery`
has an unsupported syntax or whose company has no file. The candidates of the
rest are written all the same.

Exit codes: 0 everything read; 1 `errors` is not empty; 2 usage error.

Usage:
  python3 scripts/gdelt_candidates.py [--output FILE] [--brand NAME ...]
  python3 scripts/gdelt_candidates.py --brand SAMSUNG --query '"Samsung"'   # trial query
No dependency besides the standard library.
"""
import argparse
import collections
import concurrent.futures
import datetime
import gzip
import http.client
import io
import json
import pathlib
import sys
import threading
import time
import urllib.parse
import zlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from news_query import Query, QuerySyntaxError, searchable  # noqa: E402
from validate import NEWS_LANGUAGE, NEWS_REVIEWER, NEWS_SOURCE, https_host, news_rejection  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parent.parent
REFERENTIAL = REPO / "brands-company-mapping.json"
BRANDS_DIR = REPO / "brands"
FRENCH_MEDIA = REPO / "scripts" / "french_media.txt"

GAL_URL = "https://storage.googleapis.com/data.gdeltproject.org/gdeltv3/gal/"
DAYS = 7
CONNECTIONS = 12
RETRY_DELAYS_SECONDS = (2, 10)
MAX_UNREAD_FILES = 50
TIMEOUT_SECONDS = 30
USER_AGENT = "open4good-brands-company-mapping/gdelt_candidates (+https://github.com/open4good/brands-company-mapping)"

EXIT_OK, EXIT_INCOMPLETE, EXIT_USAGE = 0, 1, 2


class Unread(Exception):
    """A GAL file exists, or may exist, and could not be read."""


class Gal:
    """Downloads GAL files, with one kept-alive connection per thread."""

    def __init__(self, url=GAL_URL, sleep=time.sleep):
        self.url, self.sleep = urllib.parse.urlsplit(url), sleep
        self.local = threading.local()

    def _get(self, path):
        connection = getattr(self.local, "connection", None)
        if connection is None:
            kind = http.client.HTTPSConnection if self.url.scheme == "https" else http.client.HTTPConnection
            connection = self.local.connection = kind(self.url.netloc, timeout=TIMEOUT_SECONDS)
        try:
            connection.request("GET", path, headers={"User-Agent": USER_AGENT})
            response = connection.getresponse()
            return response.status, response.read()
        except BaseException:
            connection.close()
            self.local.connection = None
            raise

    def file(self, minute):
        """The gzip bytes of the file of a minute, None when there is none (404)."""
        path = f"{self.url.path}{minute:%Y%m%d%H%M}00.gal.json.gz"
        for delay in (*RETRY_DELAYS_SECONDS, None):
            try:
                status, body = self._get(path)
                if status == 200:
                    return body
                if status == 404:
                    return None
                failure = f"HTTP {status}"
            except (OSError, http.client.HTTPException) as e:
                failure = f"network error: {type(e).__name__} {e}".strip()
            if delay is not None:
                self.sleep(delay)
        raise Unread(failure)


class FileContent:
    """What one GAL file holds for the brands: matches is [(brand, article)]."""

    def __init__(self, body, queries):
        self.matches, self.french, self.invalid = [], 0, 0
        try:
            with gzip.open(io.BytesIO(body)) as lines:
                for line in lines:
                    self._read(line, queries)
        except (OSError, EOFError, zlib.error) as e:
            raise Unread(f"invalid gzip: {e}") from e

    def _read(self, line, queries):
        try:
            article = json.loads(line, strict=False)  # a raw tab in a title must not lose the article
        except (ValueError, RecursionError):
            article = None
        if not isinstance(article, dict):
            self.invalid += 1
        elif article.get("lang") == NEWS_LANGUAGE:
            self.french += 1
            text = searchable(article.get("title"), article.get("desc"))
            self.matches += [(brand, article) for brand, query in queries.items() if query.matches(text)]


def read_media(path=FRENCH_MEDIA):
    """The domains of french_media.txt: one per line, `#` starts a comment."""
    lines = (line.split("#")[0].strip() for line in path.read_text(encoding="utf-8").splitlines())
    return {line for line in lines if line}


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


def candidate(brand, article, minute, media):
    """(candidate, None) of a GAL article that validate.py would accept as is once reviewed, else
    (None, reason). A non-ASCII character of the url is written as escapes (uri)."""
    title, url = article.get("title"), uri(article.get("url"))
    found = {"brand": brand, "title": " ".join(title.split()) if isinstance(title, str) else "", "url": url,
             "domain": https_host(url), "seenAt": f"{minute:%Y-%m-%dT%H:%M:%SZ}"}
    if found["domain"] is not None and found["domain"] not in media:
        return None, "not a listed French media"
    try:
        found["title"].encode("utf-8")
    except UnicodeEncodeError:  # a lone surrogate: the candidates file could not be written
        return None, "title is not UTF-8 text"
    reason = news_rejection(written_article(found))
    return (None, reason) if reason else (found, None)


def read_files(gal, first_day, queries):
    """(minute, FileContent, None when the minute has no file, or Unread) of the DAYS days, in order.
    After MAX_UNREAD_FILES failures the source is down: the files left are not asked."""
    failures = []  # append is atomic, the threads share it

    def read(minute):
        if len(failures) >= MAX_UNREAD_FILES:
            return minute, Unread(f"not asked after {MAX_UNREAD_FILES} unread files")
        try:
            body = gal.file(minute)
            return minute, None if body is None else FileContent(body, queries)
        except Unread as e:
            failures.append(minute)
            return minute, e

    minutes = [first_day + datetime.timedelta(minutes=i) for i in range(DAYS * 24 * 60)]
    with concurrent.futures.ThreadPoolExecutor(CONNECTIONS) as pool:
        yield from pool.map(read, minutes)


def collect(queries, media, gal, first_day):
    """(candidates, counts, days, errors) for {brand: Query}. counts gives, per brand, the French-language
    articles received, kept and dropped by reason ("duplicate", "not a listed French media" or the rule of
    validate.py the article breaks); errors gives the days with missing data."""
    candidates = []
    received, dropped = collections.Counter(), collections.defaultdict(collections.Counter)
    urls, titles = set(), set()
    names = [f"{first_day + datetime.timedelta(days=i):%Y-%m-%d}" for i in range(DAYS)]
    days = {name: {"files": 0, "frenchArticles": 0, "invalidLines": 0} for name in names}
    unread = collections.defaultdict(list)
    for minute, content in read_files(gal, first_day, queries):
        name = f"{minute:%Y-%m-%d}"
        if content is None:
            continue
        if isinstance(content, Unread):
            unread[name].append(f"{minute:%H:%M} {content}")
            continue
        days[name]["files"] += 1
        days[name]["frenchArticles"] += content.french
        days[name]["invalidLines"] += content.invalid
        for brand, article in content.matches:
            received[brand] += 1
            found, reason = candidate(brand, article, minute, media)
            if found is not None:
                url, title = (brand, found["url"]), (brand, found["title"].casefold())
                if url in urls or title in titles:
                    found, reason = None, "duplicate"
                else:
                    urls.add(url)
                    titles.add(title)
                    candidates.append(found)
            if found is None:
                dropped[brand][reason] += 1

    errors = []
    for name, day in days.items():
        if unread[name]:
            errors.append({"day": name, "error": f"{len(unread[name])} unread file(s), first: {unread[name][0]}"})
        if not day["files"]:
            errors.append({"day": name, "error": "no file read"})
        elif not day["frenchArticles"]:
            errors.append({"day": name, "error": f"no French-language article in {day['files']} file(s)"})
    kept = collections.Counter(found["brand"] for found in candidates)
    counts = [{"brand": brand, "received": received[brand], "kept": kept[brand],
               "dropped": dict(sorted(dropped[brand].items()))} for brand in queries]
    return candidates, counts, [dict(day=name, **day) for name, day in days.items()], errors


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


def parsed(queries):
    """({brand: Query}, errors of the brands whose query has an unsupported syntax)."""
    readable, errors = {}, []
    for brand, query in queries.items():
        try:
            readable[brand] = Query(query)
        except QuerySyntaxError as e:
            errors.append({"brand": brand, "error": f"newsQuery {query!r}: {e}"})
    return readable, errors


def with_company_file(referential, queries, brands_dir):
    """(queries of the brands whose company has a file under brands_dir, errors for the others): validate.py
    refuses an article whose brand's company-id is not the company file, so none of theirs could be written."""
    company_ids = {path.stem for path in brands_dir.glob("*.json")}
    company_of = {b.get("canonicalName"): b.get("company-id") for b in referential.get("brands", [])}
    writable = {brand: query for brand, query in queries.items() if company_of.get(brand) in company_ids}
    errors = [{"brand": brand, "error": f"no company file brands/{company_of.get(brand)}.json: "
                                        f"its articles could not be written"}
              for brand in queries if brand not in writable]
    return writable, errors


def inside(path, directory):
    resolved, directory = path.resolve(), directory.resolve()
    return resolved == directory or directory in resolved.parents


def main(argv=None, gal=None, now=None):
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
    readable, syntax_errors = parsed(writable)
    errors += syntax_errors
    today = (now or datetime.datetime.now(datetime.timezone.utc)).replace(hour=0, minute=0, second=0, microsecond=0)
    candidates, counts, days = [], [], []
    if readable:
        candidates, counts, days, data_errors = collect(readable, read_media(), gal or Gal(),
                                                        today - datetime.timedelta(days=DAYS))
        errors += data_errors
    for error in errors:
        print(f"{error.get('brand') or error['day']}: {error['error']}", file=sys.stderr)
    for count in counts:
        print(f"{count['brand']}: {count['received']} article(s) received, {count['kept']} kept, "
              f"dropped {count['dropped']}", file=sys.stderr)
    candidates.sort(key=lambda c: c["seenAt"], reverse=True)
    candidates.sort(key=lambda c: c["brand"])
    result = {
        "generatedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "GDELT Article List (GAL)",
        "filter": f"lang {NEWS_LANGUAGE}, domains of scripts/{FRENCH_MEDIA.name}",
        "days": days,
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
    return EXIT_INCOMPLETE if errors else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
