# Brands maintenance batch 005

- Date: 2026-12-14
- Mode: identity, sourced commitments and official decisions (lot 2 shape, no schema change)
- Tracking: GOU-4233 (weekly routine, approval 562cabeb)
- `provenance`: `{ "maintainedBy": "maintenance-marques", "batch": "005", "updatedAt": "2026-12-14" }` on the 5 files below.
- Prerequisites: the `services/brand` loader (open4goods `562c85c7b`) is in the release in production (`v1.0.102`,
  checked with `git merge-base --is-ancestor`); `scripts/validate.py` accepts `commitments` (batch 004).
- `validate.py`: `OK: referential + 87 company files valid against v3 schema`, before and after.

## Choice of the 5 companies (coverage)

Measured on 2026-12-14, prod (connector), `products-moustik`, products with `scores.ECOSCORE.value` (22,208), `terms` on
`attributes.referentielAttributes.BRAND`, brands mapped to their `company-id` and summed. First 5 companies without
`provenance.maintainedBy: "maintenance-marques"`:

| Rank | Company | Brands (rated products) | Total |
| --- | --- | --- | --- |
| 1 | `bsh-hausgerate-gmbh` | BOSCH 1033, SIEMENS 424 (NEFF 80, outside the top 60 used for the sum) | 1,457 |
| 2 | `haier-smart-home-co-ltd` | CANDY 839, HAIER 577 | 1,416 |
| 3 | `hisense-home-appliances-group-co-ltd` | HISENSE 835, GORENJE 150 | 985 |
| 4 | `whirlpool-corp` | WHIRLPOOL 791 | 791 |
| 5 | `apple-inc` | APPLE 687 | 687 |

Skipped because already treated (batch 004): Samsung, LG, Arçelik, Electrolux. DOOGEE, CECOTEC, ULEFONE and KAISER
(825 rated products together) have no company in the mapping: out of scope for this batch, to link in a later batch.

## Additions

| Company | Identity | Commitments | Official decisions (`xmetas`, `controversy`) |
| --- | --- | --- | --- |
| `bsh-hausgerate-gmbh` | unchanged (batch 002) | none (see doubts) | AdlC 18-D-24, AdlC 24-D-11 |
| `haier-smart-home-co-ltd` | Wikidata Q17028574, LEI 3003002BYTNGNJTWSH07, HQ Qingdao (CN) | none | none |
| `hisense-home-appliances-group-co-ltd` | LEI 529900PRGESPUBUBN103, HQ Foshan (CN) | none | none |
| `whirlpool-corp` | Wikidata Q1471346, LEI WHENKOULSSK7WUM60H03, HQ Benton Harbor (US) | SBTi validated (1.5°C, net zero) | AdlC 18-D-24, AdlC 24-D-11 |
| `apple-inc` | GLEIF source added to `hq` | SBTi validated (1.5°C) | AdlC 25-D-02 |

Count: manufacturers 0, commitments 2, agency scores 0, xmetas 5, factories 0 (lot 3 not started), identities 3.
No HQ coordinates were written: no source gives the site.

## Sources

All read on 2026-12-14.

- **Identity**: Wikidata ([Q17028574](https://www.wikidata.org/wiki/Q17028574) Haier Smart Home, LEI P1278 =
  3003002BYTNGNJTWSH07; [Q1471346](https://www.wikidata.org/wiki/Q1471346) Whirlpool Corporation, HQ Benton Harbor,
  LEI WHENKOULSSK7WUM60H03). GLEIF: [海尔智家股份有限公司](https://api.gleif.org/api/v1/lei-records/3003002BYTNGNJTWSH07)
  (青岛市, ISSUED); [Hisense Home Appliances Group Co. Ltd](https://api.gleif.org/api/v1/lei-records/529900PRGESPUBUBN103)
  (No. 8 Ronggang Road, Foshan City, registration LAPSED since 2019-11-29: the LEI still identifies the entity);
  [WHIRLPOOL CORPORATION](https://api.gleif.org/api/v1/lei-records/WHENKOULSSK7WUM60H03) (Benton Harbor);
  [Apple Inc.](https://api.gleif.org/api/v1/lei-records/HWUPKR0MPOU8FGXBT394) (Cupertino).
- **SBTi**: [Target Dashboard](https://sciencebasedtargets.org/target-dashboard), same data in the
  [companies export](https://files.sciencebasedtargets.org/production/files/companies-excel.xlsx):
  - Whirlpool Corporation (SBTi 40006317, LEI WHENKOULSSK7WUM60H03): near-term, long-term and net-zero "Validated Targets", 1.5°C, 2030 / 2050.
  - Apple, Inc. (40003329, LEI HWUPKR0MPOU8FGXBT394): near-term "Validated Targets", 1.5°C, FY2030; no net-zero target.
- **CDP**: [public scores page](https://www.cdp.net/en/data/scores), [2026 table](https://flo.uri.sh/visualisation/30934050/embed).
  Climate 2026: Apple Inc. "Not scored"; Haier Smart Home, Hisense Home Appliances Group, Whirlpool Corporation
  "Did not disclose". No `cdp_score` written (no score to write; absence is not written as `false`).
- **Autorité de la concurrence**:
  - [Décision 18-D-24 du 5 décembre 2018](https://www.autoritedelaconcurrence.fr/fr/decision/relative-des-pratiques-mises-en-oeuvre-dans-le-secteur-des-produits-electromenagers)
    (horizontal agreement on recommended retail prices, 2006-2009). Companies concerned include BSH Hausgeräte GmbH and
    Whirlpool Corporation; "Cette décision est définitive". Amounts from the
    [press release](https://www.autoritedelaconcurrence.fr/en/communiques-de-presse/06-december-2018-household-applianceswhite-goods):
    BSH €23,000,000; Whirlpool €56,000,000; Indesit (absorbed by Whirlpool after the practices) €46,000,000.
  - [Décision 24-D-11 du 19 décembre 2024](https://www.autoritedelaconcurrence.fr/fr/decision/relative-des-pratiques-mises-en-oeuvre-dans-le-secteur-de-la-fabrication-et-de-la-1)
    (vertical price agreements, 2007-2014); "Cette décision fait l'objet d'un recours devant la cour d'appel de Paris".
    Amounts from the [press release](https://www.autoritedelaconcurrence.fr/en/press-release/autorite-imposes-fines-eu611-million-10-manufacturers-and-2-distributors-household):
    BSH €54,000,000; Whirlpool €44,500,000; Whirlpool (as successor to Indesit) €27,750,000.
  - [Decision 25-D-02 of 31 March 2025](https://www.autoritedelaconcurrence.fr/en/decision/regarding-practices-implemented-sector-mobile-application-advertising-ios-devices)
    (App Tracking Transparency, April 2021 - July 2023), companies include Apple Inc.; under appeal before the Paris
    Court of Appeal. €150,000,000 from the [press release](https://www.autoritedelaconcurrence.fr/en/press-release/targeted-advertising-autorite-de-la-concurrence-imposes-fine-eu150000000-apple).

The `controversy` entries state the decision, the amount, the period and the appeal status, without a qualifier.

## URL check

| Checked at (UTC) | HTTP | URL |
| --- | --- | --- |
| 2026-12-14T07:07:14Z | 200 text/html | https://sciencebasedtargets.org/target-dashboard |
| 2026-12-14T07:07:14Z | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | https://files.sciencebasedtargets.org/production/files/companies-excel.xlsx |
| 2026-12-14T07:07:14Z | 200 text/html | https://www.cdp.net/en/data/scores |
| 2026-12-14T07:07:14Z | 200 text/html | https://flo.uri.sh/visualisation/30934050/embed |
| 2026-12-14T07:07:15Z | 200 text/html | https://www.autoritedelaconcurrence.fr/fr/decision/relative-des-pratiques-mises-en-oeuvre-dans-le-secteur-des-produits-electromenagers |
| 2026-12-14T07:07:15Z | 200 text/html | https://www.autoritedelaconcurrence.fr/en/communiques-de-presse/06-december-2018-household-applianceswhite-goods |
| 2026-12-14T07:07:15Z | 200 text/html | https://www.autoritedelaconcurrence.fr/fr/decision/relative-des-pratiques-mises-en-oeuvre-dans-le-secteur-de-la-fabrication-et-de-la-1 |
| 2026-12-14T07:07:15Z | 200 text/html | https://www.autoritedelaconcurrence.fr/en/press-release/autorite-imposes-fines-eu611-million-10-manufacturers-and-2-distributors-household |
| 2026-12-14T07:07:15Z | 200 text/html | https://www.autoritedelaconcurrence.fr/en/decision/regarding-practices-implemented-sector-mobile-application-advertising-ios-devices |
| 2026-12-14T07:07:15Z | 200 text/html | https://www.autoritedelaconcurrence.fr/en/press-release/targeted-advertising-autorite-de-la-concurrence-imposes-fine-eu150000000-apple |
| 2026-12-14T07:07:15Z | 200 text/html | https://www.wikidata.org/wiki/Q17028574 |
| 2026-12-14T07:07:16Z | 200 text/html | https://www.wikidata.org/wiki/Q1471346 |
| 2026-12-14T07:07:16Z | 200 application/vnd.api+json | https://api.gleif.org/api/v1/lei-records/3003002BYTNGNJTWSH07 |
| 2026-12-14T07:07:16Z | 200 application/vnd.api+json | https://api.gleif.org/api/v1/lei-records/529900PRGESPUBUBN103 |
| 2026-12-14T07:07:17Z | 200 application/vnd.api+json | https://api.gleif.org/api/v1/lei-records/WHENKOULSSK7WUM60H03 |
| 2026-12-14T07:07:17Z | 200 application/vnd.api+json | https://api.gleif.org/api/v1/lei-records/HWUPKR0MPOU8FGXBT394 |
| 2026-12-14T07:07:17Z | 200 text/html | https://www.whirlpoolcorp.com/whirlpool-corporation-completes-major-milestone-in-its-portfolio-transformation-with-closing-of-emea-transaction/ |

## Data removed

None. `apple-inc` keeps its two `fact` xmetas from batch 001 (source: Apple's own pages); not re-checked.

## Sources ignored

- **economie.gouv.fr (DGCCRF)**: 403 to scripted requests, not bypassed. The 2020 DGCCRF settlement with Apple (iPhone
  slowdown) was therefore not written.
- **B Corp directory**: not consulted (403 to scripted requests in batch 004). No `bcorp` entry.
- **Rating agencies** (MSCI, Sustainalytics, S&P, EcoVadis): not consulted, as decided on 2026-12-02. No company
  publication with a rating was used in this batch.
- **CSRD / ESRS**: no sustainability report read for these five companies in this run. No `csrd_report` entry; next batch.
- Search-engine summaries: used only to find official URLs; every written value comes from the official page itself.

## Doubts (data not written)

- **CANDY / Candy Hoover (Haier)**: the SBTi lists "Candy Spa" (LEI 8156006BEAA911EC0A47, "Candy SpA (Haier Europe)")
  with near-term 1.5°C validated targets (2030). It is a subsidiary, not Haier Smart Home Co., Ltd.: not written on
  `haier-smart-home-co-ltd`. Same rule as BSH/Bosch in batch 004. A separate company file for Candy/Haier Europe
  would need its own card.
- **Candy Hoover in AdlC 18-D-24 and 24-D-11** (€15,000,000 and €22,750,000): the 18-D-24 page names Groupe Candy Hoover SA
  and Candy SpA, not Haier Smart Home, and the ownership of Candy at the time of the practices was not checked. Not written on
  `haier-smart-home-co-ltd`.
- **WHIRLPOOL brand in Europe**: since April 2024, Whirlpool's European major domestic appliance business is part of
  Beko Europe B.V. (75% Arçelik) ([Whirlpool, closing of the EMEA transaction](https://www.whirlpoolcorp.com/whirlpool-corporation-completes-major-milestone-in-its-portfolio-transformation-with-closing-of-emea-transaction/)).
  Recent WHIRLPOOL appliances sold in France are thus probably made by Beko Europe, older ones by Whirlpool EMEA. A
  `manufacturers` entry has no date, so writing `arcelik-as` for all WHIRLPOOL products would be wrong for the older
  ones. Not written; to decide with the reviewer (owner of the WHIRLPOOL trademark in Europe and licence terms not read
  in a primary source).
- **Hisense Home Appliances Group**: Wikidata Q5772527 is labelled "Hisense Kelon" (former name). CDP lists "Hisense
  Home Appliances Group" and "Hisense Kelon Electrical Holdings" as two rows. The match is not certain: no `wikidata`
  identifier written. Parent (Hisense group) not written: no company file and no primary source read.
- **Haier Smart Home parent**: Wikidata gives Haier Group (Q1143211, P749). There is no company file for Haier Group:
  `parentCompanyId` stays `null`.
- **SBTi Hisense / Haier subsidiaries**: Qingdao Haier Special Freezer and Qingdao Hisense Hitachi (validated),
  Hisense Visual Technology and Hisense Commercial Cold Chain (commitment): subsidiaries, not written on the parents.
- **BSH commitments**: none of its own (batch 004); the Bosch group entries stay on `robert-bosch-gmbh`.

## Check after merge

The day after the merge, check that production reads the new files: open a Whirlpool or Apple product page on nudger.fr
and confirm the SBTi badge, or read `brands/whirlpool-corp.json` on `main` through the `services/brand` reload log.
