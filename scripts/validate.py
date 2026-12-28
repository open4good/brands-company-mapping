#!/usr/bin/env python3
"""Validate the brands-company-mapping referential and every company file
against the v3 JSON schemas, then check the cross-file rules a schema cannot
express: each `manufacturers[].company-id` exists in brands/, a vertical is
listed at most once per brand, a company lists each commitment type at most
once, every manufacturing site country is an assigned ISO 3166-1 alpha-2 code,
every Baromètre SAV note points to a declared edition and family, every
press article (`news`) follows the rules of the nudger loader and belongs to a
brand of its company, and a `newsQuery` has a supported syntax and a brand with a
company file.
Reports every violation, exits non-zero if any.

Usage: python3 scripts/validate.py
Requires: pip install jsonschema (>= 4.18); the news rules alone (importable by
other scripts) need the standard library only.
"""
import datetime
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from news_query import Query, QuerySyntaxError  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parent.parent
SCHEMA_DIR = REPO / "schema"


def load(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(path: pathlib.Path, validator) -> int:
    errors = sorted(validator.iter_errors(load(path)), key=lambda e: e.path)
    for err in errors:
        location = "/".join(str(p) for p in err.path) or "<root>"
        print(f"  {path.relative_to(REPO)} :: {location}: {err.message}", file=sys.stderr)
    return len(errors)


def check_manufacturers(referential: dict, company_ids: set) -> int:
    """Cross-file rules on the optional `manufacturers` array of each brand."""
    errors = 0
    for brand in referential.get("brands", []):
        seen = set()
        for i, entry in enumerate(brand.get("manufacturers", [])):
            where = f"brands-company-mapping.json :: {brand.get('canonicalName')}/manufacturers/{i}"
            company_id = entry.get("company-id")
            if company_id not in company_ids:
                print(f"  {where}: company-id {company_id!r} has no brands/{company_id}.json", file=sys.stderr)
                errors += 1
            for vertical in entry.get("categories", []):
                if vertical in seen:
                    print(f"  {where}: vertical {vertical!r} already has a manufacturer", file=sys.stderr)
                    errors += 1
                seen.add(vertical)
    return errors


def check_news_queries(referential: dict, company_ids: set) -> int:
    """A brand with a `newsQuery` has a company file: its articles go there, and the GDELT collector reports
    a brand without one as an error every week, like a `newsQuery` it cannot evaluate."""
    errors = 0
    for brand in referential.get("brands", []):
        company_id = brand.get("company-id")
        if brand.get("newsQuery") and company_id not in company_ids:
            print(f"  brands-company-mapping.json :: {brand.get('canonicalName')}/newsQuery: company-id "
                  f"{company_id!r} has no brands/{company_id}.json", file=sys.stderr)
            errors += 1
        try:
            if isinstance(brand.get("newsQuery"), str):  # the schema reports the other types
                Query(brand["newsQuery"])
        except QuerySyntaxError as e:
            print(f"  brands-company-mapping.json :: {brand.get('canonicalName')}/newsQuery: {e}", file=sys.stderr)
            errors += 1
    return errors


def check_service_barometer(referential: dict) -> int:
    """Cross-entry rules of the Baromètre SAV: unique edition and family ids,
    publisher brands present in the referential, one routing attribute per
    vertical with values given to one family only, and each brand note pointing
    to a declared edition and to a family of that edition, once per brand."""
    errors = 0
    families_by_edition = {}
    canonical_names = {brand.get("canonicalName") for brand in referential.get("brands", [])}
    for i, edition in enumerate(referential.get("serviceBarometerEditions", [])):
        where = f"brands-company-mapping.json :: serviceBarometerEditions/{i}"
        edition_id = edition.get("edition")
        if edition_id in families_by_edition:
            print(f"  {where}: edition {edition_id!r} already declared", file=sys.stderr)
            errors += 1
        families = set()
        routing_by_vertical = {}
        for family in edition.get("families", []):
            if family.get("family") in families:
                print(f"  {where}: family {family.get('family')!r} already declared", file=sys.stderr)
                errors += 1
            families.add(family.get("family"))
            routing = family.get("routing")
            if not routing:
                continue
            for vertical in family.get("verticalIds", []):
                attribute, values = routing_by_vertical.setdefault(vertical, (routing.get("attribute"), set()))
                if routing.get("attribute") != attribute:
                    print(f"  {where}: family {family.get('family')!r} routes {vertical!r} on "
                          f"{routing.get('attribute')!r}, another family on {attribute!r}", file=sys.stderr)
                    errors += 1
                    continue
                shared = values & set(routing.get("values", []))
                if shared:
                    print(f"  {where}: family {family.get('family')!r} routes {vertical!r} values "
                          f"{sorted(shared)} already given to another family", file=sys.stderr)
                    errors += 1
                values.update(routing.get("values", []))
        families_by_edition[edition_id] = families
        for publisher in edition.get("publisherBrands", []):
            if publisher not in canonical_names:
                print(f"  {where}: publisher brand {publisher!r} is not a canonicalName", file=sys.stderr)
                errors += 1
    for brand in referential.get("brands", []):
        seen = set()
        for i, rating in enumerate(brand.get("serviceBarometer", [])):
            where = f"brands-company-mapping.json :: {brand.get('canonicalName')}/serviceBarometer/{i}"
            edition_id, family = rating.get("edition"), rating.get("family")
            if edition_id not in families_by_edition:
                print(f"  {where}: edition {edition_id!r} is not declared", file=sys.stderr)
                errors += 1
            elif family not in families_by_edition[edition_id]:
                print(f"  {where}: family {family!r} is not in edition {edition_id!r}", file=sys.stderr)
                errors += 1
            if (edition_id, family) in seen:
                print(f"  {where}: edition {edition_id!r} family {family!r} already listed", file=sys.stderr)
                errors += 1
            seen.add((edition_id, family))
    return errors


# ISO 3166-1 alpha-2 officially assigned codes (ISO 3166 Maintenance Agency, 249 codes).
ISO_3166_ALPHA2 = frozenset("""
AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BV BW
BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI
FJ FK FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY HK HM HN HR HT HU ID IE IL IM IN
IO IQ IR IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME
MF MG MH MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF
PG PH PK PL PM PN PR PS PT PW PY QA RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV
SX SY SZ TC TD TF TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ VA VC VE VG VI VN VU WF WS YE
YT ZA ZM ZW
""".split())


def check_manufacturing(path: pathlib.Path) -> int:
    """Each manufacturing site country is an assigned ISO 3166-1 alpha-2 code
    (the schema only checks the two-capital-letter form)."""
    errors = 0
    for i, site in enumerate(load(path).get("manufacturing", [])):
        country = site.get("country")
        if isinstance(country, str) and country not in ISO_3166_ALPHA2:
            print(f"  {path.relative_to(REPO)} :: manufacturing/{i}/country: {country!r} is not an "
                  f"assigned ISO 3166-1 alpha-2 code", file=sys.stderr)
            errors += 1
    return errors


def check_commitments(path: pathlib.Path) -> int:
    """A company lists each commitment type at most once."""
    errors = 0
    seen = set()
    for i, commitment in enumerate(load(path).get("commitments", [])):
        kind = commitment.get("type")
        if kind in seen:
            print(f"  {path.relative_to(REPO)} :: commitments/{i}: type {kind!r} already listed", file=sys.stderr)
            errors += 1
        seen.add(kind)
    return errors


# Rules of the nudger loader (open4goods services/brand, BrandNews.rejectionReason()), kept identical (the URL
# rule at most stricter): an article that breaks one of them is never shown, so the referential refuses it.
NEWS_REVIEWER = "goulven"
NEWS_SOURCE = "GDELT"
NEWS_LANGUAGE = "fr"
NEWS_MAX_TITLE_LENGTH = 300
NEWS_REVIEW_REF = re.compile(r"GOU-[1-9][0-9]*/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
# "<" directly followed by a letter, "/", "!" or "?": a markup tag as HTML reads it; "a < b" is plain text.
NEWS_HTML_TAG = re.compile(r"<(?:[/!?]?[a-zA-Z]|!--)")
# ISO 8601 date-time with offset, as java.time.OffsetDateTime.parse reads it (seconds optional).
NEWS_DATE_TIME = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:Z|[+-]\d{2}:\d{2})")
# Host name as java.net.URI reads it (RFC 2396): dot-separated labels of letters, digits and inner hyphens,
# the last one starting with a letter ("example.123" has no host), never an underscore or a space.
NEWS_HOST = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)*[a-z](?:[a-z0-9-]*[a-z0-9])?")
# Absolute https URL as java.net.URI parses it (RFC 2396 with the RFC 2732 brackets): "%" only as an escape
# pair, no "[" or "]" in the path (the query and the fragment accept them), one "#" at most, a port of digits
# only. Stricter than java.net.URI on forms no press article uses: user info, IP address, trailing dot in the
# host, port of more than 5 digits, non-ASCII character (the GDELT collector writes one of the path, query or
# fragment as UTF-8 %XX escapes; a non-ASCII host stays refused).
_URL_ESCAPE = r"%[0-9A-Fa-f]{2}"
_URL_UNRESERVED = r"A-Za-z0-9\-_.!~*'()"
NEWS_URL = re.compile(
    rf"https://(?P<host>[A-Za-z0-9.-]*)(?::[0-9]{{0,5}})?"
    rf"(?:/(?:[{_URL_UNRESERVED}:@&=+$,;/]|{_URL_ESCAPE})*)?"
    rf"(?:\?(?:[{_URL_UNRESERVED};/?:@&=+$,\[\]]|{_URL_ESCAPE})*)?"
    rf"(?:#(?:[{_URL_UNRESERVED};/?:@&=+$,\[\]]|{_URL_ESCAPE})*)?",
    re.ASCII | re.IGNORECASE)  # ASCII: no case folding of "K" (Kelvin sign) to "k", nor of "ſ" to "s"


def _text(value):
    return value if isinstance(value, str) else None


def _date_time(value):
    if not isinstance(value, str) or not NEWS_DATE_TIME.fullmatch(value):
        return None
    try:
        return datetime.datetime.fromisoformat(value)
    except ValueError:
        return None


def https_host(url):
    """Lower-case host of an absolute https URL that java.net.URI parses with a host (NEWS_URL), without
    `www.`; None otherwise."""
    match = NEWS_URL.fullmatch(url) if isinstance(url, str) else None
    host = match["host"].lower() if match else None
    if not host or not NEWS_HOST.fullmatch(host):
        return None
    return host[len("www."):] if host.startswith("www.") else host


def plain_title(title):
    """Not blank, NEWS_MAX_TITLE_LENGTH characters at most, no markup tag, no control character."""
    return (isinstance(title, str) and bool(title.strip()) and len(title) <= NEWS_MAX_TITLE_LENGTH
            and not any(ord(c) < 0x20 or 0x7F <= ord(c) <= 0x9F for c in title)
            and not NEWS_HTML_TAG.search(title))


def news_rejection(article):
    """First loader rule the article breaks, None when it can be shown."""
    if not isinstance(article, dict):
        return "article is not an object"
    brand = _text(article.get("brand"))
    if not brand or not brand.strip():
        return "missing brand"
    review = article.get("review") if isinstance(article.get("review"), dict) else {}
    if review.get("by") != NEWS_REVIEWER:
        return f"review.by is not {NEWS_REVIEWER}"
    ref = _text(review.get("ref"))
    if ref is None or not NEWS_REVIEW_REF.fullmatch(ref):
        return "review.ref is not GOU-<n>/<interactionId>"
    reviewed_at = _date_time(review.get("at"))
    if reviewed_at is None:
        return "review.at is not an ISO 8601 date-time with offset"
    seen_at = _date_time(article.get("seenAt"))
    if seen_at is None:
        return "seenAt is not an ISO 8601 date-time with offset"
    if reviewed_at < seen_at:
        return "review.at is before seenAt"
    host = https_host(article.get("url"))
    if host is None:
        return "url is not an absolute https URL"
    if host != article.get("domain"):
        return f"domain {article.get('domain')!r} does not match url host {host!r}"
    if not plain_title(article.get("title")):
        return (f"title is blank, longer than {NEWS_MAX_TITLE_LENGTH} characters "
                f"or holds markup or control characters")
    if article.get("collectedFrom") != NEWS_SOURCE:
        return f"collectedFrom is not {NEWS_SOURCE}"
    if article.get("language") != NEWS_LANGUAGE:
        return f"language is not {NEWS_LANGUAGE}"
    return None


def check_news(path: pathlib.Path, company_of_brand: dict) -> int:
    """Each press article follows the loader rules and names a canonicalName
    whose company-id is this file (nudger shows it on that brand only)."""
    errors = 0
    news = load(path).get("news", [])
    for i, article in enumerate(news if isinstance(news, list) else []):
        where = f"{path.relative_to(REPO)} :: news/{i}"
        reason = news_rejection(article)
        if reason:
            print(f"  {where}: {reason}", file=sys.stderr)
            errors += 1
        elif company_of_brand.get(article["brand"]) != path.stem:
            print(f"  {where}: brand {article['brand']!r} is not a canonicalName with company-id "
                  f"{path.stem!r}", file=sys.stderr)
            errors += 1
    return errors


def validators():
    """Root and company validators of the v3 schemas."""
    try:
        from jsonschema import Draft202012Validator
        from referencing import Registry, Resource
    except ImportError:
        print("Missing dependency: pip install jsonschema", file=sys.stderr)
        sys.exit(2)
    company_schema = load(SCHEMA_DIR / "company.schema.json")
    root_schema = load(SCHEMA_DIR / "brands-company-mapping.schema.json")
    registry = Registry().with_resources(
        (schema["$id"], Resource.from_contents(schema)) for schema in (company_schema, root_schema)
    )
    return (Draft202012Validator(root_schema, registry=registry),
            Draft202012Validator(company_schema, registry=registry))


def main() -> int:
    root_validator, company_validator = validators()

    total = validate(REPO / "brands-company-mapping.json", root_validator)
    referential = load(REPO / "brands-company-mapping.json")
    company_of_brand = {brand.get("canonicalName"): brand.get("company-id") for brand in referential.get("brands", [])}
    company_ids = set()
    for path in sorted((REPO / "brands").glob("*.json")):
        total += validate(path, company_validator)
        total += check_commitments(path)
        total += check_manufacturing(path)
        total += check_news(path, company_of_brand)
        company_ids.add(path.stem)
    companies = len(company_ids)
    total += check_manufacturers(referential, company_ids)
    total += check_news_queries(referential, company_ids)
    total += check_service_barometer(referential)

    if total:
        print(f"FAILED: {total} violation(s)", file=sys.stderr)
        return 1
    print(f"OK: referential + {companies} company files valid against v3 schema")
    return 0


if __name__ == "__main__":
    sys.exit(main())
