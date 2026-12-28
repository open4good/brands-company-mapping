# brands-company-mapping

This repository hosts the **brand / company referential** used by
[nudger](https://nudger.fr): it resolves raw brand names to the companies that
own them, and enriches those companies with **sourced** intelligence
(manufacturing places, ESG / ethics scores, certifications, controversies, facts).

## Purpose

The original goal was to resolve company names from brands so nudger could
integrate external ESG ratings into its ImpactScore. The referential now goes
further: it is the curated, auditable source of truth for brand intelligence,
maintained batch-by-batch by an AI agent (the `brands-maintenance` playbook),
with every fact carrying its source URL and retrieval date.

## Layout

- `brands-company-mapping.json` — versioned referential (`version: 3`). The
  `brands` array maps canonical brand names (and their synonyms / official
  domains) to a `company-id`.
  An optional `manufacturers` array gives the real manufacturer for some
  open4goods verticals, when it is not the brand owner (Philips TVs are made by
  TP Vision). It overrides `company-id` for the listed verticals only:

  ```json
  "manufacturers": [
    { "categories": ["tv"], "company-id": "tp-vision-europe-bv",
      "sources": [{ "url": "https://www.tpvision.com/about-us", "label": "...", "retrievedAt": "2026-12-04" }] }
  ]
  ```

  `categories` holds known vertical ids (list in the schema, `$defs/verticalId`),
  `company-id` must have a `brands/<id>.json` file, `sources` is never empty, and
  a vertical appears at most once per brand. Without a checked source, write
  nothing.
- **Baromètre SAV Fnac Darty** (display only, never part of the ImpactScore).
  The top-level `serviceBarometerEditions` array declares each edition and its
  family → vertical table; a brand's optional `serviceBarometer` array holds its
  notes, one entry per edition × family:

  ```json
  "serviceBarometerEditions": [
    { "edition": "2026", "number": 9, "period": "juin 2025 à mai 2026", "publishedAt": "2026-10-08",
      "url": "https://www.darty.com/barometre-sav", "methodologyUrl": "https://www.darty.com/barometre-sav/methodologie",
      "publisherBrands": ["PROLINE"],
      "families": [ { "family": "lave-linge-hublot", "label": "LAVE LINGE HUBLOT", "verticalIds": ["washing-machine"] } ] }
  ],
  "serviceBarometer": [
    { "edition": "2026", "family": "lave-linge-hublot", "reliability": 160, "repairability": 142, "durability": 151,
      "url": "https://www.darty.com/barometre-sav/...", "retrievedAt": "2026-12-16" }
  ]
  ```

  Notes are integers from 0 to 200, as published; a note the source does not
  publish is left out, never written as 0. `url` and `retrievedAt` are
  mandatory. A family id is kebab-case without accent (the site labels it with
  the i18n key `brands.barometer.families.<id>`); `label` keeps the barometer's
  exact wording. `publisherBrands` lists the publisher's own brands by
  `canonicalName`. An optional `routing` (`attribute`, `values`) splits a
  vertical between families: `attribute` is an open4goods attribute key and
  `values` its exact indexed values (`attributes.indexed.<key>.value`, accents
  kept) that belong to the family. Without it, a family covers its vertical
  only when it is the single family of that vertical in the edition; a product
  whose value is missing or routed to no family gets no note. Each routing cites
  its production measure in the edition's report.
  `scripts/validate.py` checks that each note points to a declared edition and
  to a family of it, once per brand, and that the families of a vertical route
  on one attribute with values given to one family only. A new edition is declared by hand, then
  `scripts/import_service_barometer.py <edition> <file.csv>` writes the notes
  from the hand-entered CSV; brands absent from the referential are printed, not
  created. Each edition has its report, e.g. `reports/service-barometer-2026.md`.
- **Press articles** (display only: never a controversy, never part of the
  ImpactScore). A brand's optional `newsQuery` is searched in the title and
  description of GDELT's articles, e.g. `"newsQuery": "Apple (iPhone OR \"Apple
  Watch\") -\"Apple Music\""`: plain words, expressions between straight quotes
  (anything with a hyphen, an apostrophe or a space), implicit AND, `OR` inside
  parentheses, `-` to exclude. Whole words are compared without case nor accents
  (`téléviseur` does not match `téléviseurs`); any other syntax is refused by
  `scripts/validate.py` (rules in `scripts/news_query.py`). The brand's
  company must have its `brands/<company-id>.json` file. A company file's
  optional `news` array holds the articles Goulven validated in the weekly
  Paperclip checklist:

  ```json
  "news": [
    { "brand": "SAMSUNG", "title": "...", "url": "https://www.example.fr/article", "domain": "example.fr",
      "language": "fr", "seenAt": "2026-12-15T08:30:00Z", "collectedFrom": "GDELT",
      "review": { "by": "goulven", "at": "2026-12-22T10:15:00Z", "ref": "GOU-4481/<interactionId>" } }
  ]
  ```

  `scripts/validate.py` applies the rules of the nudger loader: `review.by` is
  `goulven`, `review.ref` is `GOU-<n>/<interaction UUID>` (never a URL),
  `review.at` and `seenAt` are ISO 8601 date-times with offset and
  `review.at >= seenAt`, `url` is an absolute `https` URL that `java.net.URI`
  parses (`%` only as an escape pair, no `[` or `]` in the path, one `#` at most,
  a port of digits only), without user info, IP address, trailing dot in the
  host nor non-ASCII character (a non-ASCII host is refused), `domain` is its
  host lower-cased without `www.`, `title` is plain text of 300 characters at
  most, `collectedFrom` is `GDELT`, `language` is `fr`, and `brand` is a
  `canonicalName` whose `company-id` is this file. `seenAt` is the
  minute GDELT collected the article (not its publication). Without a valid `review`, an article
  never enters a company file.
  `scripts/gdelt_candidates.py [--output FILE] [--brand NAME]` collects the
  candidates of every brand with a `newsQuery` in the static files of the
  [GDELT Article List](https://blog.gdeltproject.org/announcing-the-gdelt-article-list-rss-feed/)
  (GAL, one file per minute at most) of the last 7 complete UTC days. French
  sources are the articles in French (`lang` = `fr`) whose host is listed in
  `scripts/french_media.txt`: French press only, no merchant, press release nor
  aggregator; add or remove a domain by PR. The output is JSON (`brand`, `title`,
  `url`, `domain`, `seenAt`), deduplicated by URL and title. The script writes a
  non-ASCII character of the URL path, query or fragment as UTF-8 `%XX` escapes
  (`/économie` becomes `/%C3%A9conomie`, as browsers do) and keeps only the
  candidates `scripts/validate.py` would accept as is once reviewed; `counts`
  gives per brand the articles received, kept and dropped by reason, `days` the
  files, French-language articles and invalid lines read per day. It never writes
  under `brands/`: a candidate enters a company file only with its `review`.
  Missing data is listed in `errors` with exit code 1, the other candidates being
  written: a file unread after 3 attempts (a 404 is normal: most minutes have no
  file), a day without any file or French-language article, a `newsQuery` with an
  unsupported syntax, a brand whose company has no file under `brands/` (2: usage
  error). The **GDELT candidates** workflow (`workflow_dispatch`) runs it on
  GitHub and publishes `gdelt-candidates.json` as an artifact:
  `gh run download <run-id> -n gdelt-candidates`.
- `brands/<id>.json` — one file per company, holding the enriched v3 record.
- `schema/*.json` — JSON Schema (draft 2020-12) for both files. CI validates
  every file against them (`scripts/validate.py`), plus the cross-file rules of
  `manufacturers`, of the Baromètre SAV and of `news`; `python3 -m unittest
  discover -s tests` tests the scripts.
- `scripts/migrate_v2_to_v3.py` — one-shot v2 → v3 migration (already applied).
- `scripts/manufacturing_coverage.py` — share of brand × vertical pairs for which
  the brand page displays at least one manufacturing site, by confidence, from a
  dated snapshot of `GET /brands/{slug}` (`--fetch` writes it under
  `reports/data/`). Reports of lot 3: `reports/manufacturing-sites-lot3-d1.md` (brands 1 to 15) and
  `reports/manufacturing-sites-lot3-d2.md` (brands 16 to 30, final coverage).

## Company schema (v3)

```json
{
  "schemaVersion": 3,
  "id": "apple-inc",
  "name": "Apple, Inc.",
  "aliases": [],
  "parentCompanyId": null,
  "identifiers": { "wikidata": "Q312" },
  "hq": { "country": "US", "city": "Cupertino", "lat": 37.33, "lon": -122.01, "sources": [] },
  "manufacturing": [
    { "categories": ["tv"], "country": "CN", "city": "Zhengzhou",
      "lat": 34.74, "lon": 113.62, "type": "factory", "confidence": "group_factory", "operator": "Foxconn",
      "sources": [{ "url": "https://...", "label": "Supplier list 2025", "retrievedAt": "2026-06-01" }] },
    { "categories": ["washing-machine"], "country": "TR", "type": "factory",
      "confidence": "merchant_declared_country",
      "sources": [{ "url": "https://...", "label": "Merchant offer", "retrievedAt": "2026-06-01" }] }
  ],
  "scores": {
    "cdp": { "value": 7, "rating": "A-", "scale": { "min": 0, "max": 8, "higherIsBetter": true },
             "url": "https://...", "retrievedAt": "2026-06-01" }
  },
  "xmetas": [
    { "key": "certification.bcorp", "type": "certification", "value": "Certified since 2022",
      "url": "https://...", "retrievedAt": "2026-06-01" }
  ],
  "commitments": [
    { "type": "sbti_validated", "value": true, "detail": "1.5°C",
      "url": "https://sciencebasedtargets.org/target-dashboard", "retrievedAt": "2026-12-06" },
    { "type": "cdp_score", "value": true, "detail": "A- (2026)",
      "url": "https://www.cdp.net/en/data/scores", "retrievedAt": "2026-12-06" }
  ],
  "provenance": { "maintainedBy": "maintenance-marques", "batch": "004", "updatedAt": "2026-12-06" }
}
```

Key rules enforced by the schema:

- **Manufacturing is category-aware**: `categories` holds open4goods vertical ids;
  an empty list means the site applies to all categories. A company can build TVs
  in one country and fridges in another.
- **Coordinates are optional** on a manufacturing site: a site known only at
  country level has no `lat` / `lon`. When present, they go together and are
  resolved at enrichment time; the runtime never geocodes.
- **Each site may carry a `confidence`**: `group_factory` (a factory of the group
  for this category), `merchant_declared_country` (only the country declared by
  the merchant is known) or `unknown` (the default when absent). A
  `merchant_declared_country` site has no `city`, `lat` or `lon`.
- **A site `country` is an ISO 3166-1 alpha-2 code** (`scripts/validate.py` checks
  that the code is assigned), and its `categories` are known vertical ids.
- **Every site source names its licence**: `url`, `label`, `license` and
  `retrievedAt` (`YYYY-MM-DD`) are mandatory, `licenseUrl` is optional, e.g.
  `"license": "Données publiées par la société"` for a company report or
  `"license": "CC0-1.0"` for Wikidata. Any other source may carry `license` and
  `licenseUrl` too. Nudger displays a site only when one of its sources has an
  `url` and a `license`, and never displays a site of `unknown` confidence.
- **`commitments` are sourced public commitments**, shown as yes / no badges:
  `type` is `sbti_validated` (SBTi Target Dashboard), `cdp_score` (CDP public
  scores or a score published by the company), `csrd_report` (sustainability
  statement prepared under the ESRS) or `bcorp` (B Corp directory). `value`,
  `url` and `retrievedAt` (`YYYY-MM-DD`) are mandatory; `detail` (short text, e.g.
  the CDP grade) and `validUntil` are optional. A type appears at most once per
  company. Write `value: false` only when the consulted source states it;
  otherwise write no entry. Commitments never enter the ImpactScore.
- **Everything is sourced**: manufacturing sites, scores, x-metas and commitments all require a
  source URL. No Sustainalytics score is curated here, and nudger no longer
  collects it: the Sustainalytics scraper was removed.

## Brand sanitization

Brand keys are upper-cased, trimmed and accent-stripped:

```java
public String sanitizeBrand(String name) {
  if (StringUtils.isEmpty(name)) return "";
  return StringUtils.stripAccents(StringUtils.normalizeSpace(name).toUpperCase()).trim();
}
```

## Contributing

Most enrichment is performed by the `brands-maintenance` agent. Manual PRs are
welcome: edit the relevant `brands/<id>.json`, keep every new fact sourced, and
make sure `python3 scripts/validate.py` passes before opening the PR.
