# Brands maintenance batch 006

- Date: 2026-12-22
- Mode: identity, sourced commitments and official decisions (lot 2 shape, no schema change)
- Tracking: GOU-4777 (weekly routine)
- `provenance`: `{ "maintainedBy": "maintenance-marques", "batch": "006", "updatedAt": "2026-12-22" }` on the 5 files below.
- Prerequisites: the `services/brand` loader (open4goods `562c85c7b`) is in the latest release tag (`v1.0.110`, checked
  with `git merge-base --is-ancestor`); `scripts/validate.py` accepts `commitments` (batch 004).
- `validate.py`: `OK: referential + 90 company files valid against v3 schema`, before and after.

## Choice of the 5 companies (coverage)

Measured on 2026-12-22 on the public site, read anonymously: `GET https://nudger.fr/api/brands/{slug}?domainLanguage=fr`
for each `canonicalName` of the referential, `productCount` summed over the verticals, then summed by `company-id`.
Not the Elasticsearch measure of batch 005 (22,208 rated products): this run had no production connector and
`api.nudger.fr` answers 401 without a key. The counts are those of the brand pages (12,412 products for all brands of
the referential), so they are lower than in batch 005, and comparable with
`reports/data/top30-brand-verticals-2026-12-18-final.json`, which gives the same order.

First 5 companies without `provenance.maintainedBy: "maintenance-marques"`:

| Rank | Company | Brand (products) | Total |
| --- | --- | --- | --- |
| 1 | `shenzhen-yunji-intelligent-technology-co-ltd` | OUKITEL 551 | 551 |
| 2 | `smeg-spa` | SMEG 479 | 479 |
| 3 | `aga-rangemaster-group-ltd` | FALCON 401 | 401 |
| 4 | `tcl-electronics-holdings-ltd` | TCL 307 | 307 |
| 5 | `liebherr-international-ag` | LIEBHERR 205 | 205 |

Skipped because already treated: Samsung, BSH, Haier, Arçelik, LG, Electrolux, Hisense, Apple, Whirlpool (batches 004 and
005), DOKE / Blackview (GOU-4441). Next in order: PHILIPS 186 (`koninklijke-philips-nv`, all TVs made by
`tp-vision-europe-bv`), CONTINENTAL EDISON 129, MIELE 127, FRIGELUX 109, BRANDT 105. Brands without a company add up to
1,648 products (DOOGEE 233, ULEFONE 157, KAISER 148, CECOTEC 144, MOTOROLA 127…): to link in a later batch.

## Additions

| Company | Identity | Commitments | Official decisions (`xmetas`, `controversy`) | Factories |
| --- | --- | --- | --- | --- |
| `shenzhen-yunji-intelligent-technology-co-ltd` | unchanged (batch 002) | none | none | unchanged |
| `smeg-spa` | Wikidata Q1995486, LEI 81560026E8709B24C402, HQ Guastalla (IT) | CDP B (2025 cycle) | AdlC 24-D-11 | unchanged |
| `aga-rangemaster-group-ltd` | unchanged (batch 002) | none | none | 1 source added to Leamington Spa |
| `tcl-electronics-holdings-ltd` | Wikidata Q29468800, LEI 5299000Y9D001SNNTJ48, HQ Hong Kong, parent `tcl-industries-holdings-co-ltd` | CDP B (2026) | none | unchanged |
| `liebherr-international-ag` | LEI 52990074N8ID7UPV7A95, HQ Bulle (CH) | ESRS sustainability statement 2025 | none | unchanged |

Count: manufacturers 0, commitments 3, agency scores 0, xmetas 1, factories 0 (one source added to an existing site),
identities 3. For Oukitel, every source consulted gave nothing to write: only `provenance` changes. No HQ coordinates were
written. Factories of the five companies were sourced in lot 3 (D1, D2); manufacturers by category were checked: only TCL
needs an entry, already written (GOU-4441).

## Sources

All read on 2026-12-22.

- **Identity**:
  - Smeg: [Wikidata Q1995486](https://www.wikidata.org/wiki/Q1995486) (HQ Guastalla, LEI P1278 = 81560026E8709B24C402),
    [GLEIF](https://api.gleif.org/api/v1/lei-records/81560026E8709B24C402) (Guastalla, ISSUED).
  - TCL Electronics: [Annual Report 2025](https://doc.irasia.com/listco/hk/tclelectronics/annual/2025/ar2025.pdf), p. 142
    (PDF p. 144), note 1: "The Company's principal place of business in Hong Kong is located at […] Hong Kong Science Park";
    "the ultimate holding company of the Company has changed to TCL Industries Holdings" (the immediate one is T.C.L.
    Industries Holdings (H.K.) Limited, no file here). [Wikidata Q29468800](https://www.wikidata.org/wiki/Q29468800)
    (HQ Hong Kong, preferred rank). [GLEIF](https://api.gleif.org/api/v1/lei-records/5299000Y9D001SNNTJ48): same registered
    office as the annual report (Ugland House, Grand Cayman), registration LAPSED.
  - Liebherr: [organizational structure](https://www.liebherr.com/en-int/group/about-liebherr/company-profile/organizational-structure/organizational-structure-3935087):
    "The central parent company of the Liebherr Group is Liebherr-International AG in Bulle, Switzerland".
    [GLEIF](https://api.gleif.org/api/v1/lei-records/52990074N8ID7UPV7A95) (Bulle, ISSUED).
- **CDP**:
  - TCL Electronics Holdings Limited: [public scores page](https://www.cdp.net/en/data/scores),
    [2026 table](https://flo.uri.sh/visualisation/30934050/embed), climate column B. Water C, not written.
  - Smeg: [Sustainability Report 2025](https://www.smeg.com/binaries/content/assets/smeg/sustainability-report/smeg_sustainability_report_2025_en.pdf),
    p. 80 (PDF p. 82): "In 2025, Smeg achieved a score of B - Management" (the dash separates the score from the CDP level
    name: p. 22 shows a plain "B", "SCORE CDP 2025", checked on the rendered page, so B, not B-). Smeg is not in the public CDP tables 2025 and 2026: the source is
    the company.
- **CSRD / ESRS**: [Liebherr sustainability statement 2025](https://www-assets.liebherr.com/media/bu-media/lhbu-corp/documents/brochures/corporate-responsibility/files/2025/liebherr-sustainability-statement-2025_en.pdf),
  p. 5: "The sustainability statement was prepared in accordance with the currently adopted European Sustainability
  Reporting Standards (ESRS Set 1)"; scope: Liebherr-International AG and its consolidated subsidiaries; external assurance
  by EY (p. 6).
- **Autorité de la concurrence**: [Décision 24-D-11 du 19 décembre 2024](https://www.autoritedelaconcurrence.fr/fr/decision/relative-des-pratiques-mises-en-oeuvre-dans-le-secteur-de-la-fabrication-et-de-la-1),
  "Smeg : 4 800 000 euros", under appeal before the Paris Court of Appeal. The
  [full text](https://www.autoritedelaconcurrence.fr/sites/default/files/integral_texts/2025-01/24-D-11.pdf) names Smeg
  France SAS (author) and Smeg S.p.A. (parent company), jointly fined, for 22 February 2007 to 31 December 2014.
- **FALCON brand**: [AGA Rangemaster, "Our Brands"](https://www.agarangemaster.co.uk/our-brands): "Rangemaster models are
  sold in the USA under the AGA brand name and in Europe under the Falcon brand name". This settles the doubt of lot 3 D1
  on Leamington Spa (Rangemaster cookers).
- **SBTi**: [Target Dashboard](https://sciencebasedtargets.org/target-dashboard) and its
  [companies export](https://files.sciencebasedtargets.org/production/files/companies-excel.xlsx): no row for any of the
  five companies themselves (subsidiaries: see doubts). No `sbti_validated` written.

## URL check

| Checked at (UTC) | HTTP | URL |
| --- | --- | --- |
| 2026-12-22T03:01:16Z | 200 text/html | https://sciencebasedtargets.org/target-dashboard |
| 2026-12-22T03:01:18Z | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | https://files.sciencebasedtargets.org/production/files/companies-excel.xlsx |
| 2026-12-22T03:01:19Z | 200 text/html | https://www.cdp.net/en/data/scores |
| 2026-12-22T03:01:21Z | 200 text/html | https://flo.uri.sh/visualisation/30934050/embed |
| 2026-12-22T03:01:22Z | 200 text/html | https://www.autoritedelaconcurrence.fr/fr/decision/relative-des-pratiques-mises-en-oeuvre-dans-le-secteur-de-la-fabrication-et-de-la-1 |
| 2026-12-22T03:01:24Z | 200 application/pdf | https://www.autoritedelaconcurrence.fr/sites/default/files/integral_texts/2025-01/24-D-11.pdf |
| 2026-12-22T03:01:26Z | 200 application/pdf | https://www.smeg.com/binaries/content/assets/smeg/sustainability-report/smeg_sustainability_report_2025_en.pdf |
| 2026-12-22T03:01:31Z | 200 application/pdf | https://doc.irasia.com/listco/hk/tclelectronics/annual/2025/ar2025.pdf |
| 2026-12-22T03:01:33Z | 200 application/pdf | https://www-assets.liebherr.com/media/bu-media/lhbu-corp/documents/brochures/corporate-responsibility/files/2025/liebherr-sustainability-statement-2025_en.pdf |
| 2026-12-22T03:01:34Z | 200 text/html | https://www.liebherr.com/en-int/group/about-liebherr/company-profile/organizational-structure/organizational-structure-3935087 |
| 2026-12-22T03:01:36Z | 200 text/html | https://www.agarangemaster.co.uk/our-brands |
| 2026-12-22T03:01:38Z | 200 text/html | https://www.wikidata.org/wiki/Q1995486 |
| 2026-12-22T03:01:39Z | 200 text/html | https://www.wikidata.org/wiki/Q29468800 |
| 2026-12-22T03:01:42Z | 200 application/vnd.api+json | https://api.gleif.org/api/v1/lei-records/81560026E8709B24C402 |
| 2026-12-22T03:01:43Z | 200 application/vnd.api+json | https://api.gleif.org/api/v1/lei-records/5299000Y9D001SNNTJ48 |
| 2026-12-22T03:01:45Z | 200 application/vnd.api+json | https://api.gleif.org/api/v1/lei-records/52990074N8ID7UPV7A95 |
| 2026-12-22T03:01:47Z | 200 text/html | https://www.middleby.com/newsroom/middleby-announces-completion-of-transaction-to-sell-51-stake-in-residential-kitchen-business-to-26north/ |

## Data removed

None.

## Sources ignored

- **B Corp directory**: 403 to scripted requests, not bypassed. No `bcorp` entry.
- **economie.gouv.fr (DGCCRF)**: 403 to scripted requests, not bypassed. No DGCCRF decision could be looked for.
- **SEC EDGAR** (Middleby filings): 403 to scripted requests, not bypassed.
- **CNIL** list of sanctions and **Autorité de la concurrence** search: read; none of the other four companies is named.
- **CDP 2026 table**: Liebherr-International AG "Did not disclose"; AGA Rangemaster and Oukitel absent. Absence is not
  written as `false`.
- **GLEIF**: no record found for Shenzhen Yunji Intelligent Technology (English and Chinese names). Wikidata Q31086474 is
  the OUKITEL brand, not the company.
- **Rating agencies**: not consulted, as decided on 2026-12-02.
- Search-engine summaries: used only to find official URLs.

## Doubts (data not written)

- **Liebherr, [Wikidata Q662090](https://www.wikidata.org/wiki/Q662090)**: labelled "Liebherr Group", HQ Bulle, no LEI.
  The match with Liebherr-International AG is not certain: no `wikidata` identifier written (same rule as Hisense in
  batch 005).
- **Eberhardt in AdlC 24-D-11** (€100,000): the distributor of the Liebherr brand in France until 1 January 2024. The
  decision fines Eberhardt SAS and Société civile Fineb, not a Liebherr company: not written on `liebherr-international-ag`.
- **Liebherr-Hausgeräte, EcoVadis Platinum** (89 points,
  [Liebherr news](https://www.liebherr.com/en-int/n/liebherr-hausgeraete-goes-ecovadis-platinum-for-the-first-time-292928-3935641)):
  the medal of the appliance subsidiary, which has no file here. Not written on the parent. Same rule for Liebherr-EMtec
  (SBTi commitment).
- **TCL subsidiaries**: Huizhou TCL Mobile Communication has validated SBTi targets, TCL King (Huizhou) has "Commitment
  Removed", TCL Communication has an EcoVadis gold medal: not written on `tcl-electronics-holdings-ltd`.
- **TCL Electronics, agency ratings**: the ESG Report 2025 (p. 6) states Hang Seng ESG "A" and Wind ESG "AA". A `scores` entry
  needs the scale, which the report does not give: not written.
- **Smeg CSRD**: the Sustainability Report 2025 is "a voluntary exercise", with reference to GRI; ESRS serves only the
  materiality analysis. No `csrd_report` entry.
- **Smeg ovens** (190 products, no factory shown): the report ties Guastalla to "cooking products and some small
  appliances" which are "developed" there, and Bonferraro to "cooking". Neither names ovens or cookers, as the lot 3 rule
  requires. Not written.
- **AGA Rangemaster parent**: Middleby completed the sale of 51% of its Residential Kitchen business to 26North
  ([Middleby release](https://www.middleby.com/newsroom/middleby-announces-completion-of-transaction-to-sell-51-stake-in-residential-kitchen-business-to-26north/)),
  while agarangemaster.co.uk still says it belongs to Middleby. The release does not name AGA Rangemaster and no company
  file exists for either owner: `parentCompanyId` stays `null`. Middleby's CDP score (C) is not written either.

## Existing data, not changed

- **FALCON and Telford**: the Telford plant makes AGA and Rayburn cookers; only Leamington Spa is tied to Falcon by a
  source. The site is correct for the company, but the FALCON page shows both: a site cannot be limited to a brand.

## Carried over

Not read in this run (one batch, 5 companies), still open:

- `csrd_report` of BSH, Haier Smart Home, Hisense Home Appliances, Whirlpool and Apple (left to "next batch" by batch 005).
- Arçelik `csrd_report`: decision left open by batch 004.
- **AdlC 24-D-11**, LG and Electrolux: done on 2026-12-22 (GOU-4846). `lg-electronics-inc` (€15,500,000, 18 September 2009
  to 31 December 2014) and `electrolux-ab` (€44,500,000, 3 July 2009 to 31 December 2014) carry the decision; LG Electronics
  Inc. and AB Electrolux are fined as parent companies, jointly with their subsidiaries (full text, articles 2 and 4, PDF
  p. 298-299). The `smeg-spa` wording is corrected: one vertical agreement between Smeg and its distributors, on large
  appliances, not several.
- **AdlC 24-D-11**, Miele (€14,250,000): still open, `miele-cie-kg` does not carry the decision and comes up in the next
  batches. The decision fines Miele société par actions simplifiée, Imanto AG and Miele Beteiligungs GmbH, not a company
  named Miele & Cie. KG: check the link first.
- **AdlC 24-D-11**, SEB (€189,500,000): still open, for the next batch. Groupe SEB France and Groupe SEB Retailing are fined
  as authors, SEB SA as parent company, jointly, for small appliances, 12 November 2008 to 15 October 2013 (full text,
  articles 2 and 4, PDF p. 298-299).
- **AdlC 24-D-11**, BSH and Whirlpool: wording of batch 005 corrected on 2026-12-22 (GOU-4876). "2007-2014" was wrong for
  both: 16 April 2009 to 31 December 2014 for BSH (one agreement), 1 January 2008 to 31 December 2014 for Whirlpool and
  2 March 2009 to 31 December 2014 for Indesit (two agreements), all on large appliances (full text, table 8 and article 2,
  PDF p. 292 and 298-299).

## Check after merge

The day after the merge, open the SMEG, TCL and LIEBHERR brand pages on nudger.fr and confirm the CDP and CSRD badges, and
the 24-D-11 decision on SMEG.
