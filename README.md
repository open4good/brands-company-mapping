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
- `brands/<id>.json` — one file per company, holding the enriched v3 record.
- `schema/*.json` — JSON Schema (draft 2020-12) for both files. CI validates
  every file against them (`scripts/validate.py`), plus the cross-file rules of
  `manufacturers`.
- `scripts/migrate_v2_to_v3.py` — one-shot v2 → v3 migration (already applied).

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
  the merchant is known) or `unknown` (the default when absent).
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
