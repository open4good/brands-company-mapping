# Brands maintenance batch 007

- Date: 2026-12-28
- Mode: identity, sourced commitments, company-published agency scores and official decisions (lot 2 shape, no schema
  change)
- Tracking: GOU-5391 (weekly routine)
- `provenance`: `{ "maintainedBy": "maintenance-marques", "batch": "007", "updatedAt": "2026-12-28" }` on the 5 files below.
- Prerequisites: the `services/brand` loader (open4goods `562c85c7b`) is in the latest release tag (`v1.0.114`, checked
  with `git merge-base --is-ancestor`); `scripts/validate.py` accepts `commitments`.
- `validate.py`: `OK: referential + 90 company files valid against v3 schema`, before and after.

## Choice of the 5 companies (coverage)

Measured on 2026-12-28 in Elasticsearch, prod (connector), index `products-verticals`: products with
`scores.ECOSCORE.value`, by brand (27,074 rated products, 100 first brands; 1,455 products in the other brands are not
looked at). First 5 companies without `provenance.maintainedBy: "maintenance-marques"`:

| Rank | Company | Brand (rated products) |
| --- | --- | --- |
| 1 | `koninklijke-philips-nv` | PHILIPS 382 (380 TVs, 2 smartphones) |
| 2 | `cafom-sa` | BRANDT 245 |
| 3 | `talisman-brands-inc` | THOMSON 233 |
| 4 | `cdiscount-sa` | CONTINENTAL EDISON 225 |
| 5 | `miele-cie-kg` | MIELE 209 |

Next in order: ASUS 176, XIAOMI 151, PANASONIC 144, SCHNEIDER 139, PROLINE 134, FRIGELUX 126, SONY 111.

Brands that the referential does not link, so not counted above:

- **REDMI 507 and POCO 191 are absent from the referential.** With XIAOMI (151) they add up to 849 products:
  `xiaomi-corp` would rank first. To link before the next batch.
- Brands without a company: DOOGEE 432, KAISER 366, MOTOROLA 340, CECOTEC 240, CUBOT 195, ULEFONE 189, HONOR 181,
  GOOGLE 163, OPPO 147, REALME 143, ESSENTIEL B 106, TEKA 105, VALBERG 102.

## Additions

| Company | Identity | Commitments | Agency scores | Official decisions | Factories |
| --- | --- | --- | --- | --- | --- |
| `koninklijke-philips-nv` | Wikidata Q170416, LEI H1FJE8H61JGM1JSGM897, HQ Amsterdam (NL) | SBTi 1.5°C and net zero, CDP A (2026), ESRS sustainability statement 2025 | none | none | none |
| `miele-cie-kg` | unchanged (batch 002) | SBTi 1.5°C | EcoVadis 84/100, gold | none, see doubts | unchanged (6 sites) |
| `cafom-sa` | unchanged (batch 002) | none | none | none | none |
| `talisman-brands-inc` | unchanged (batch 002) | none | none | none | none |
| `cdiscount-sa` | unchanged (batch 002) | none | none | none, see doubts | none |

Count: manufacturers 0, commitments 4, agency scores 1, xmetas 0, factories 0, identities 1. For Cafom, Talisman Brands
and Cdiscount, the sources read gave nothing to write: only `provenance` changes. No HQ coordinates were written.

## Sources

All read on 2026-12-28.

- **Philips, HQ**: [Annual Report 2025](https://www.results.philips.com/app/uploads/2026/04/PhilipsFullAnnualReport2025-English.pdf),
  PDF p. 96: "Philips is headquartered at Prinses Irenestraat 59, 1077 WV Amsterdam, the Netherlands and has its registered
  address at High Tech Campus 52, 5656 AG Eindhoven". `hq` is the headquarters, so Amsterdam. This explains the two cities of
  [Wikidata Q170416](https://www.wikidata.org/wiki/Q170416) and Eindhoven in
  [GLEIF](https://api.gleif.org/api/v1/lei-records/H1FJE8H61JGM1JSGM897) (ISSUED).
- **Philips, ESRS**: same report, PDF p. 172: "Royal Philips has prepared the accompanying sustainability statement in
  accordance with the European Sustainability Reporting Standards (ESRS)". The CSRD is not transposed in Dutch law: the
  statement is not a legal duty, but it is a full ESRS statement (same rule as Liebherr in batch 006).
- **CDP**: [public scores page](https://www.cdp.net/en/data/scores),
  [2026 table](https://flo.uri.sh/visualisation/30934050/embed), climate column: Philips A. Water A, not written.
- **SBTi**: [Target Dashboard](https://sciencebasedtargets.org/target-dashboard) and its
  [companies export](https://files.sciencebasedtargets.org/production/files/companies-excel.xlsx):
  - Philips: validated targets, near term 1.5°C (2030), long term (2045), net zero 2045.
  - Miele & Cie. KG (same LEI as here): validated targets, near term 1.5°C (2030). No net zero target.
- **Miele, EcoVadis**: [Sustainability at Miele, Insights from 2025/2026](https://media.miele.com/ex/com/media/sustainability/Miele_NHB2025-2026_Digital_EN_22102026.pdf),
  published by Miele & Cie. KG, PDF p. 4: "Miele received the accolade of the EcoVadis gold medal in 2026. A score of 84 out
  of a possible 100 points". The source gives the scale.
- **Autorité de la concurrence**: [Décision 24-D-11](https://www.autoritedelaconcurrence.fr/fr/decision/relative-des-pratiques-mises-en-oeuvre-dans-le-secteur-de-la-fabrication-et-de-la-1)
  and its [full text](https://www.autoritedelaconcurrence.fr/sites/default/files/integral_texts/2025-01/24-D-11.pdf): see doubts.

## URL check

206 is the normal answer to the partial request used for this check.

| Checked at (UTC) | HTTP | URL |
| --- | --- | --- |
| 2026-12-28T07:04:45Z | 200 text/html | https://sciencebasedtargets.org/target-dashboard |
| 2026-12-28T07:04:45Z | 206 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | https://files.sciencebasedtargets.org/production/files/companies-excel.xlsx |
| 2026-12-28T07:04:45Z | 200 text/html | https://www.cdp.net/en/data/scores |
| 2026-12-28T07:04:45Z | 200 text/html | https://flo.uri.sh/visualisation/30934050/embed |
| 2026-12-28T07:04:45Z | 206 application/pdf | https://www.results.philips.com/app/uploads/2026/04/PhilipsFullAnnualReport2025-English.pdf |
| 2026-12-28T07:04:45Z | 200 text/html | https://www.wikidata.org/wiki/Q170416 |
| 2026-12-28T07:04:45Z | 200 application/vnd.api+json | https://api.gleif.org/api/v1/lei-records/H1FJE8H61JGM1JSGM897 |
| 2026-12-28T07:04:45Z | 206 application/pdf | https://media.miele.com/ex/com/media/sustainability/Miele_NHB2025-2026_Digital_EN_22102026.pdf |
| 2026-12-28T07:04:45Z | 200 application/vnd.api+json | https://api.gleif.org/api/v1/lei-records/529900IZ8AYE18GURC54 |
| 2026-12-28T07:04:45Z | 200 application/vnd.api+json | https://api.gleif.org/api/v1/lei-records/529900C87UL7JVJ7LY56 |
| 2026-12-28T07:04:45Z | 200 application/vnd.api+json | https://api.gleif.org/api/v1/lei-records/529900CFX97FJT8DNG10/direct-parent |
| 2026-12-28T07:04:45Z | 206 text/html | https://www.autoritedelaconcurrence.fr/fr/decision/relative-des-pratiques-mises-en-oeuvre-dans-le-secteur-de-la-fabrication-et-de-la-1 |
| 2026-12-28T07:04:45Z | 206 application/pdf | https://www.autoritedelaconcurrence.fr/sites/default/files/integral_texts/2025-01/24-D-11.pdf |
| 2026-12-28T07:04:45Z | 206 application/pdf | https://cafom.com/ashymuzu/2026/01/CAFOM-Rapport-Financier-Annuel-30-septembre-2025.pdf |
| 2026-12-28T07:04:45Z | 200 text/html | https://www.mythomson.com/legal-notice |
| 2026-12-28T07:04:45Z | 200 text/html | https://www.mythomson.com/press-release/the-thomson-brand-announces-that-its-tv-partner-in-europe-is-about-to-change |
| 2026-12-28T07:04:45Z | 206 application/pdf | https://www.cnova.com/wp-content/uploads/2025/04/Cnova-NV-Dutch-Annual-Report-2024.pdf |

## Data removed

None.

## Sources ignored

- **economie.gouv.fr (DGCCRF)**: 403 to scripted requests, not bypassed (see the Cdiscount doubt).
- **miele.com and miele.de**: 403 to scripted requests, not bypassed. Only the PDF of media.miele.com was read.
- **B Corp directory**: 403 to scripts in batch 006, not tried again. No `bcorp` entry.
- **CNIL** list of sanctions: read; none of the five companies is named on the page.
- **SBTi export**: no row for Cafom, Talisman Brands or Cdiscount.
- **CDP 2026 table**: Cafom and Cnova "Did not disclose"; Miele, Talisman Brands and Cdiscount absent. Absence is not
  written as `false`.
- **GLEIF**: no record found for Talisman Brands or Cdiscount.
- **Rating agencies**: not consulted, as decided on 2026-12-02.
- Search-engine summaries and press: used only to find official URLs.

## Doubts (data not written)

- **Miele, AdlC 24-D-11** (€14,250,000, 17 March 2009 to 31 December 2014, small and large appliances): the item carried over
  since batch 006 was checked. The decision fines Miele société par actions simplifiée (author), Imanto AG and Miele
  Beteiligungs GmbH (parent companies), PDF p. 298-299. Miele & Cie. KG is not named. GLEIF gives Miele Beteiligungs-GmbH
  as parent of [Imanto AG](https://api.gleif.org/api/v1/lei-records/529900CFX97FJT8DNG10/direct-parent), and the same address
  for [Miele Beteiligungs-GmbH](https://api.gleif.org/api/v1/lei-records/529900C87UL7JVJ7LY56) and
  [Miele & Cie. KG](https://api.gleif.org/api/v1/lei-records/529900IZ8AYE18GURC54), but no link between these two. Same group
  very likely, no official source for it: not written (same rule as Eberhardt in batch 006). For the reviewer: the entry can
  be added, naming the three fined companies, if the group link is judged sufficient.
- **Cdiscount, DGCCRF fine** for late payment of suppliers (€2,100,000 according to a search result that points to
  [the DGCCRF page](https://www.economie.gouv.fr/dgccrf/laction-de-la-dgccrf/injonctions-et-sanctions/amende-de-2-100-000-eu-prononcee-lencontre-de)):
  the page answers 403, so the decision was not read. The
  [Cnova annual report 2024](https://www.cnova.com/wp-content/uploads/2025/04/Cnova-NV-Dutch-Annual-Report-2024.pdf), PDF p. 16,
  mentions "a penalty of € 3 million due to a control of DGCCRF", on 2019 payment delays of Cdiscount SA: another amount. To
  read in a browser before writing.
- **Cdiscount, parents**: the ESRS statement of the same report is that of Cnova N.V., which has no file here, and the
  validated SBTi target is that of Casino, Guichard-Perrachon. Neither is written on `cdiscount-sa`.
- **Cafom, CSRD**: the [annual report at 30 September 2025](https://cafom.com/ashymuzu/2026/01/CAFOM-Rapport-Financier-Annuel-30-septembre-2025.pdf)
  has a "déclaration de performance extra-financière" (chapter 4, third-party report PDF p. 115), the regime before the CSRD.
  No `csrd_report` entry.
- **BRANDT, real manufacturer**: Cafom took over the Brandt, De Dietrich, Sauter and Vedette brands in 2026, after the
  liquidation of Groupe Brandt. Most rated products were likely made before that. The new industrial partners are known from
  the press only. No `manufacturers` entry, no factory. DE DIETRICH (67) and VEDETTE (48) have no company here: linking them
  to `cafom-sa` is possible, with a source, in a dedicated change.
- **THOMSON, TV manufacturer**: [the brand owner says](https://www.mythomson.com/press-release/the-thomson-brand-announces-that-its-tv-partner-in-europe-is-about-to-change)
  that StreamView GmbH, its partner for televisions in Europe, filed for insolvency and that it is looking for a new one.
  StreamView is called a partner, not a manufacturer: no `manufacturers` entry.
- **Talisman Brands, HQ city**: the [legal notice](https://www.mythomson.com/legal-notice) gives a registered office in
  Wilmington (Delaware), not a headquarters. `hq.city` stays `null`.
- **Philips, AdlC 24-D-11**: Koninklijke Philips is a party to the case (PDF p. 17) but is not in the articles that find an
  infringement or set a fine. Nothing to write.

## Existing data, not changed

- **PHILIPS TVs**: the `tv` manufacturer is already `tp-vision-europe-bv`. The SBTi, CDP and ESRS entries of this batch are
  those of the brand owner, not of the TV maker.

## Carried over

Not read in this run (one batch, 5 companies), still open:

- `csrd_report` of BSH, Haier Smart Home, Hisense Home Appliances, Whirlpool and Apple (since batch 005).
- Arçelik `csrd_report`: decision left open by batch 004.
- **AdlC 24-D-11**, SEB (€189,500,000): `seb-sa` does not carry the decision. Groupe SEB France and Groupe SEB Retailing are
  fined as authors, SEB SA as parent company, jointly, for small appliances, 12 November 2008 to 15 October 2013 (full text,
  articles 2 and 4, PDF p. 298-299).

## Check after merge

The day after the merge, open the PHILIPS and MIELE brand pages on nudger.fr and confirm the SBTi, CDP and CSRD badges, and
the EcoVadis score on MIELE.
