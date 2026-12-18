# Manufacturing sites, lot 3 D1: brands 1 to 15 of the top 30

- Date: 2026-12-18
- Tracking: GOU-4414 (parent GOU-3726, decisions D6 of GOU-3433)
- Scope: brands 1 to 15 of the top 30 (`cadrage-lot1`: SAMSUNG → SIEMENS), every vertical where the brand has rated
  products (`GET /brands/{slug}` on beta, snapshot `reports/data/top30-brand-verticals-2026-12-18.json`).
- Sites are written on the company the brand resolves to for the vertical (`manufacturers`, else `company-id`);
  none of the 15 brands has a `manufacturers` entry, so on its `company-id`.
- `provenance` is left unchanged: this is not a `maintenance-marques` batch.
- Display only, behind `front.brands.enabled` / `brandPagesEnabled`; nothing enters the ImpactScore.
- Merge order (hard rule): the open4goods loader of GOU-4411 (`525606d15`, licence of the sources and displayed sites)
  must be in the release in production (`git merge-base --is-ancestor 525606d15 <latest v1.0.* tag>`). On 2026-12-18
  the latest tag is `v1.0.105` (`c33dc309`), which does not contain it yet.

## Schema and validator (additive)

- `sources[]` (every source of the referential) may carry `license` and `licenseUrl`.
- A manufacturing site source requires `url`, `label`, `license` and `retrievedAt` (`YYYY-MM-DD`); `services/brand`
  drops a site without a licensed source.
- A site `country` is an ISO 3166-1 alpha-2 code: `^[A-Z]{2}$` in the schema, assigned code in `scripts/validate.py`.
- A `merchant_declared_country` site has no `city`, `lat` or `lon` (country level only).
- Site `categories` are known vertical ids (`$defs/verticalId` of the referential schema), without duplicates.
- `validate.py` on `main` (old JSON): OK before the change and after it (no site existed). Negative check on a scratch
  copy: a source without licence, a city on a merchant country, `XX`, `tr`, an unknown vertical and a non-ISO date are
  the 7 violations reported.
- Loader check (not committed): the branch files, loaded by `BrandReferentialCompatibilityTest.loadWithoutLosingAField`
  of open4goods `main` (`8f1fd773f`), keep every value for the 12 companies; `displayedManufacturingSites` gives 5
  sites for BEKO × washing-machine, 4 for SIEMENS × oven, 2 for FALCON × oven, none for APPLE × smartphones, with
  the licence `Données publiées par la société`.

## Sources and rules applied

- `group_factory` only: a site published by the company (annual, sustainability or non-financial report, plant
  leaflet, corporate page or press release on its own domain), licence `Données publiées par la société`. Each site
  was kept only with a verbatim quote of its source naming the place and the product category.
- `merchant_declared_country`: none. `products-moustik` (prod, connector, 2026-12-18) has no "made in" field: no
  indexed attribute (`get-mapping attributes.indexed`, 613 fields) and none in `attributes.all` on a BOSCH
  washing-machine sample (EPREL, merchant and durability-index attributes only). Icecat needs an account: not read.
- Wikidata: no factory item owned or operated by these 13 companies (SPARQL on P127, P137, P749); company items only.
- EEA industrial emissions portal (`industry.eea.europa.eu`, `discodata.eea.europa.eu`): HTTP 503 "Temporary
  disruption" on 2026-12-18, several attempts. Hence **no coordinates**: `lat` / `lon` are absent everywhere, and a
  city is written only as the source names it.
- Mapping: "refrigeration / cold appliances" → `refrigerator` and `freezer`; "cooking" → `oven` only when the source
  names ovens, cookers or ranges; washer-dryers → `washing-machine`; `wine-cooler` only when the source says so (never).
- At most 5 sites per company × vertical, those the source ties to the category first, then those serving Europe.
- Closed, sold or announced-to-close plants are not written (see "Ignored").

## Additions (64 sites, 10 company files)

| Company | Brands (rank) | Sites | Verticals with a site |
| --- | --- | --- | --- |
| `samsung-electronics-co-ltd` | SAMSUNG (1) | 9 | tv, smartphones, refrigerator |
| `lg-electronics-inc` | LG (2) | 12 | tv, refrigerator, washing-machine, air-conditioner |
| `bsh-hausgerate-gmbh` | BOSCH (3), SIEMENS (15) | 8 | oven, dishwasher, washing-machine, refrigerator, freezer |
| `electrolux-ab` | ELECTROLUX (4) | 1 | refrigerator, freezer |
| `hisense-home-appliances-group-co-ltd` | HISENSE (5) | 2 | oven, refrigerator, freezer |
| `arcelik-as` | BEKO (6) | 17 | oven, dishwasher, washing-machine, refrigerator, freezer, air-conditioner |
| `haier-smart-home-co-ltd` | CANDY (7), HAIER (12) | 6 | oven, dishwasher, washing-machine, refrigerator, freezer, air-conditioner |
| `smeg-spa` | SMEG (9) | 1 | dishwasher, washing-machine, refrigerator, freezer |
| `tcl-electronics-holdings-ltd` | TCL (11) | 6 | tv, smartphones |
| `aga-rangemaster-group-ltd` | FALCON (13) | 2 | oven |
| `whirlpool-corp` | WHIRLPOOL (8) | 0 | — (see doubts) |
| `apple-inc` | APPLE (10) | 0 | — |
| `hong-kong-lelegao-technology-co-ltd` | BLACKVIEW (14) | 0 | — |

No data was removed.

## Sample for the reviewer (10 sites)

| Company | Site | Source, page |
| --- | --- | --- |
| `arcelik-as` | PL Radomsko, washing-machine | Arçelik annual report 2025, p. 32: "Poland Radomsko Beko Europe Radomsko Washing Machine Plant" |
| `arcelik-as` | TR Bolu, oven | Arçelik annual report 2025, p. 108: "Production of Whirlpool, Hotpoint, Bauknecht, and Indesit standalone ovens begins at the Bolu plant" |
| `bsh-hausgerate-gmbh` | DE Dillingen, dishwasher | BSH Dillingen leaflet 09/2024, p. 2: "Seit 1976 fertigt die BSH Hausgeräte GmbH hier Geschirrspüler" |
| `bsh-hausgerate-gmbh` | PL Łódź, washing-machine + dishwasher | siemens-home.bsh-group.com/pl/wyprodukowano-w-polsce, FAQ 2: "W trzech łódzkich zakładach powstają pralki, zmywarki i suszarki" |
| `haier-smart-home-co-ltd` | IT Brugherio, washing-machine | Haier Europe sustainability report 2025, p. 83: "Brugherio Italy Washing machines and laundry solutions" |
| `haier-smart-home-co-ltd` | RO Ploiești, refrigerator + freezer | Haier Europe sustainability report 2024, p. 49: "Ploiești, Romania Haier Tech Plant, production of refrigerators" |
| `samsung-electronics-co-ltd` | VN Thai Nguyen, smartphones | Samsung half-year report 2026, p. 17: "SEV and SEVT (Vietnam) for smartphones"; p. 58: "Samsung Electronics Vietnam THAINGUYEN Co., Ltd. (SEVT)" |
| `lg-electronics-inc` | CN Nanjing, washing-machine | LG sustainability report 2025-2026, p. 114 and p. 136: "LGEPN(Nanjing (Washing Machine))" |
| `tcl-electronics-holdings-ltd` | CN Huizhou, tv | TCL Electronics annual report 2025, p. 144: "TCL King Electrical Appliances (Huizhou) … Manufacture and sale of TV products" |
| `hisense-home-appliances-group-co-ltd` | RS Valjevo, refrigerator + freezer | hisense-europe.com news 2022: "we have produced more than 9 million refrigerators and freezers" (Valjevo) |

## Ignored sources

| Source | Reason |
| --- | --- |
| EEA industrial emissions portal | unreachable (HTTP 503) on 2026-12-18 |
| electroluxgroup.com (reports, plant list), aeg.de, electrolux.it/.pl/.ro | 403 or timeout, not bypassed: Porcia (washing machines), Solaro (dishwashers), Forlì (ovens) are only in the press, not written |
| gorenje.com, asko.com, Hisense Europe sustainability report 2025 | 403, not bypassed |
| news.samsung.com (in, kr, us, global) | timeout then "Access Denied", not bypassed |
| lg.com/us (Clarksville washers) | 403 on direct read; the quote could not be checked word for word, not written |
| Whirlpool 10-K 2025, Item 2 | counts of plants only, no place nor product |
| Arçelik annual report 2025, "Wroclaw Cooking Appliances Plant" | contradicted in the same report (production stopped April 2025), not written |
| BSH Nauen (washing machines), BSH Bretten (ovens), BSH Esquíroz | closure announced for 2027 / 2028, or closed in 12/2025 |
| Electrolux Jászberény, Nyíregyháza | production ended 2026 / sold |
| Arçelik Siena, Łódź, Wrocław (cold), Rayong, Çayırova | closed or moved (annual report 2025, p. 349 and 390) |
| LG Qinhuangdao | withdrew in 12/2025 |
| Haier Kirov (Vesta, Wikidata Q4109567) | in the 2024 plant list, absent from the 2025 one: status unknown |
| Press articles (several) | press alone is not a source |
| Open Supply Hub | forbidden (paid, D6) |

## Doubts, not written (to review)

- **WHIRLPOOL**: since 2024-04-01 Whirlpool's European appliance business belongs to Beko Europe (Arçelik 75 %), and
  the Whirlpool brand is licensed to Beko Europe for Europe (Whirlpool 10-K 2025, p. 10: "we agreed to a multi-year
  licensing of the Whirlpool brand to Beko Europe for sales in Europe"; whirlpool.fr footer: "European Appliances
  France SAS […] La marque Whirlpool est utilisée dans le cadre d'une licence"). The sourced US plants of
  `whirlpool-corp` (Clyde, Findlay, Amana, Ottawa, Tulsa) would be shown for Whirlpool appliances sold in France:
  misleading, so not written. Fix proposed separately: a `manufacturers` entry WHIRLPOOL → `arcelik-as` for the
  appliance verticals (D2), after which the Arçelik sites apply.
- **HISENSE × tv**: the Velenje TV plant belongs to Hisense Europe Electronics; its link to Hisense Home Appliances (the
  referential company) is not shown by a read source (Hisense TVs are made by Hisense Visual Technology). Not written.
- **Samsung Wronki × washing-machine**: the latest Samsung source tying Wronki to washing machines is from 2017. Only
  `refrigerator` is written (2026 source).
- **Samsung cities**: the half-year report gives the country and the subsidiary, not the city, for Hungary, Slovakia,
  Mexico, Brazil and India: country-level sites. The Slovak city (Galanta) was only the company's Wikidata
  headquarters, not the plant: not written.
- **"refrigeration" → freezer** (Electrolux Susegana, Haier Ploiești, Smeg Bonferraro, Hisense Valjevo): the sources say
  refrigeration products; the freezer category comes from the mapping rule above.
- **AGA Rangemaster / FALCON**: the company page ties Leamington Spa to Rangemaster cookers; Falcon is the Rangemaster
  name outside the UK, but agafalcon.com (403) could not be read. Middleby sold 51 % of its residential kitchen
  division (AGA, Rangemaster) to 26North in 02/2026 (press only): the group of `aga-rangemaster-group-ltd` may need a
  later update.
- **BLACKVIEW**: the official site mentions a 30,000 m² factory without a place; its "About" page names DOKE
  COMMUNICATION (HK) LIMITED, not Hong Kong Lelegao: the mapping is to check.
- **APPLE**: no Apple publication names where iPhones are assembled (the supplier list does not tie a site to a
  product). Nothing written.
- **TCL × washing-machine, refrigerator, freezer, air-conditioner**: TCL Electronics buys them from TCL Industries
  Holdings (annual report 2025): the real manufacturer is another company (D2). Nothing written.
- **Gebze (Arçelik × air-conditioner)**: joint venture Arçelik-LG Klima (Arçelik 45 %), written with this `operator`.

## After merge

The prod reads `main` the next day: check on beta, with the flag on, that `GET /brands/beko` lists the Radomsko
washing-machine site with its source and licence, and that WHIRLPOOL and APPLE stay "unknown".

## Coverage

Generated with `python3 scripts/manufacturing_coverage.py --pairs reports/data/top30-brand-verticals-2026-12-18.json --max-rank 15`.
INDESIT, HOTPOINT (→ `arcelik-as`) and GORENJE (→ `hisense-home-appliances-group-co-ltd`), ranked 16 to 30, are
displayed with these sites but counted as not covered here, as the card asks.

Brand × vertical pairs: **46 / 142 covered (32.4 %), brands ranked 1 to 15 only**.

All brands of the snapshot, as the brand page would display them: 59 / 142 (41.5 %).

- Pairs: `reports/data/top30-brand-verticals-2026-12-18.json` (https://beta.nudger.fr/api/brands/{slug}?domainLanguage=fr, read 2026-12-18).
- A pair is covered when the brand page displays at least one site for it (`BrandService.displayedManufacturingSites`).

| Confidence (strongest of the pair, covered pairs) | Pairs |
|---|---|
| `group_factory` | 46 |
| `merchant_declared_country` | 0 |
| not covered | 96 |

| Rank | Brand | Vertical | Company read | Sites | Confidence | Countries |
|---|---|---|---|---|---|---|
| 1 | SAMSUNG | tv | `samsung-electronics-co-ltd` | 5 | group_factory | BR, HU, MX, SK, VN |
| 1 | SAMSUNG | oven | `samsung-electronics-co-ltd` | 0 | unknown | — |
| 1 | SAMSUNG | smartphones | `samsung-electronics-co-ltd` | 4 | group_factory | BR, IN, KR, VN |
| 1 | SAMSUNG | dishwasher | `samsung-electronics-co-ltd` | 0 | unknown | — |
| 1 | SAMSUNG | washing-machine | `samsung-electronics-co-ltd` | 0 | unknown | — |
| 1 | SAMSUNG | refrigerator | `samsung-electronics-co-ltd` | 1 | group_factory | PL |
| 1 | SAMSUNG | air-conditioner | `samsung-electronics-co-ltd` | 0 | unknown | — |
| 1 | SAMSUNG | freezer | `samsung-electronics-co-ltd` | 0 | unknown | — |
| 2 | LG | tv | `lg-electronics-inc` | 4 | group_factory | ID, KR, MX, PL |
| 2 | LG | oven | `lg-electronics-inc` | 0 | unknown | — |
| 2 | LG | dishwasher | `lg-electronics-inc` | 0 | unknown | — |
| 2 | LG | washing-machine | `lg-electronics-inc` | 3 | group_factory | CN, TH, VN |
| 2 | LG | refrigerator | `lg-electronics-inc` | 4 | group_factory | CN, ID, IN, KR |
| 2 | LG | air-conditioner | `lg-electronics-inc` | 2 | group_factory | CN, TH |
| 2 | LG | freezer | `lg-electronics-inc` | 0 | unknown | — |
| 3 | BOSCH | oven | `bsh-hausgerate-gmbh` | 4 | group_factory | DE, ES, PL, TR |
| 3 | BOSCH | dishwasher | `bsh-hausgerate-gmbh` | 3 | group_factory | DE, PL, TR |
| 3 | BOSCH | washing-machine | `bsh-hausgerate-gmbh` | 3 | group_factory | ES, PL, TR |
| 3 | BOSCH | refrigerator | `bsh-hausgerate-gmbh` | 3 | group_factory | DE, PL, TR |
| 3 | BOSCH | wine-cooler | `bsh-hausgerate-gmbh` | 0 | unknown | — |
| 3 | BOSCH | freezer | `bsh-hausgerate-gmbh` | 1 | group_factory | DE |
| 4 | ELECTROLUX | oven | `electrolux-ab` | 0 | unknown | — |
| 4 | ELECTROLUX | dishwasher | `electrolux-ab` | 0 | unknown | — |
| 4 | ELECTROLUX | washing-machine | `electrolux-ab` | 0 | unknown | — |
| 4 | ELECTROLUX | refrigerator | `electrolux-ab` | 1 | group_factory | IT |
| 4 | ELECTROLUX | wine-cooler | `electrolux-ab` | 0 | unknown | — |
| 4 | ELECTROLUX | freezer | `electrolux-ab` | 1 | group_factory | IT |
| 5 | HISENSE | tv | `hisense-home-appliances-group-co-ltd` | 0 | unknown | — |
| 5 | HISENSE | oven | `hisense-home-appliances-group-co-ltd` | 1 | group_factory | CZ |
| 5 | HISENSE | dishwasher | `hisense-home-appliances-group-co-ltd` | 0 | unknown | — |
| 5 | HISENSE | washing-machine | `hisense-home-appliances-group-co-ltd` | 0 | unknown | — |
| 5 | HISENSE | refrigerator | `hisense-home-appliances-group-co-ltd` | 1 | group_factory | RS |
| 5 | HISENSE | wine-cooler | `hisense-home-appliances-group-co-ltd` | 0 | unknown | — |
| 5 | HISENSE | air-conditioner | `hisense-home-appliances-group-co-ltd` | 0 | unknown | — |
| 5 | HISENSE | freezer | `hisense-home-appliances-group-co-ltd` | 1 | group_factory | RS |
| 6 | BEKO | oven | `arcelik-as` | 3 | group_factory | EG, IT, TR |
| 6 | BEKO | dishwasher | `arcelik-as` | 2 | group_factory | PL, TR |
| 6 | BEKO | washing-machine | `arcelik-as` | 5 | group_factory | IT, PL, RO, SK, TR |
| 6 | BEKO | refrigerator | `arcelik-as` | 5 | group_factory | EG, IT, RO, TR |
| 6 | BEKO | air-conditioner | `arcelik-as` | 3 | group_factory | BD, PK, TR |
| 6 | BEKO | freezer | `arcelik-as` | 2 | group_factory | EG, IT |
| 7 | CANDY | oven | `haier-smart-home-co-ltd` | 2 | group_factory | IT, TR |
| 7 | CANDY | dishwasher | `haier-smart-home-co-ltd` | 1 | group_factory | TR |
| 7 | CANDY | washing-machine | `haier-smart-home-co-ltd` | 2 | group_factory | CN, IT |
| 7 | CANDY | refrigerator | `haier-smart-home-co-ltd` | 1 | group_factory | RO |
| 7 | CANDY | wine-cooler | `haier-smart-home-co-ltd` | 0 | unknown | — |
| 7 | CANDY | freezer | `haier-smart-home-co-ltd` | 1 | group_factory | RO |
| 8 | WHIRLPOOL | oven | `whirlpool-corp` | 0 | unknown | — |
| 8 | WHIRLPOOL | dishwasher | `whirlpool-corp` | 0 | unknown | — |
| 8 | WHIRLPOOL | washing-machine | `whirlpool-corp` | 0 | unknown | — |
| 8 | WHIRLPOOL | refrigerator | `whirlpool-corp` | 0 | unknown | — |
| 8 | WHIRLPOOL | air-conditioner | `whirlpool-corp` | 0 | unknown | — |
| 8 | WHIRLPOOL | freezer | `whirlpool-corp` | 0 | unknown | — |
| 9 | SMEG | oven | `smeg-spa` | 0 | unknown | — |
| 9 | SMEG | dishwasher | `smeg-spa` | 1 | group_factory | IT |
| 9 | SMEG | washing-machine | `smeg-spa` | 1 | group_factory | IT |
| 9 | SMEG | refrigerator | `smeg-spa` | 1 | group_factory | IT |
| 9 | SMEG | wine-cooler | `smeg-spa` | 0 | unknown | — |
| 9 | SMEG | freezer | `smeg-spa` | 1 | group_factory | IT |
| 10 | APPLE | smartphones | `apple-inc` | 0 | unknown | — |
| 11 | TCL | tv | `tcl-electronics-holdings-ltd` | 5 | group_factory | BR, CN, MX, PL, VN |
| 11 | TCL | smartphones | `tcl-electronics-holdings-ltd` | 1 | group_factory | CN |
| 11 | TCL | washing-machine | `tcl-electronics-holdings-ltd` | 0 | unknown | — |
| 11 | TCL | refrigerator | `tcl-electronics-holdings-ltd` | 0 | unknown | — |
| 11 | TCL | air-conditioner | `tcl-electronics-holdings-ltd` | 0 | unknown | — |
| 11 | TCL | freezer | `tcl-electronics-holdings-ltd` | 0 | unknown | — |
| 12 | HAIER | tv | `haier-smart-home-co-ltd` | 0 | unknown | — |
| 12 | HAIER | oven | `haier-smart-home-co-ltd` | 2 | group_factory | IT, TR |
| 12 | HAIER | dishwasher | `haier-smart-home-co-ltd` | 1 | group_factory | TR |
| 12 | HAIER | washing-machine | `haier-smart-home-co-ltd` | 2 | group_factory | CN, IT |
| 12 | HAIER | refrigerator | `haier-smart-home-co-ltd` | 1 | group_factory | RO |
| 12 | HAIER | wine-cooler | `haier-smart-home-co-ltd` | 0 | unknown | — |
| 12 | HAIER | air-conditioner | `haier-smart-home-co-ltd` | 1 | group_factory | TH |
| 12 | HAIER | freezer | `haier-smart-home-co-ltd` | 1 | group_factory | RO |
| 13 | FALCON | oven | `aga-rangemaster-group-ltd` | 2 | group_factory | GB |
| 14 | BLACKVIEW | smartphones | `hong-kong-lelegao-technology-co-ltd` | 0 | unknown | — |
| 15 | SIEMENS | oven | `bsh-hausgerate-gmbh` | 4 | group_factory | DE, ES, PL, TR |
| 15 | SIEMENS | dishwasher | `bsh-hausgerate-gmbh` | 3 | group_factory | DE, PL, TR |
| 15 | SIEMENS | washing-machine | `bsh-hausgerate-gmbh` | 3 | group_factory | ES, PL, TR |
| 15 | SIEMENS | refrigerator | `bsh-hausgerate-gmbh` | 3 | group_factory | DE, PL, TR |
| 15 | SIEMENS | wine-cooler | `bsh-hausgerate-gmbh` | 0 | unknown | — |
| 15 | SIEMENS | freezer | `bsh-hausgerate-gmbh` | 1 | group_factory | DE |
| 16 | PHILIPS | tv | `tp-vision-europe-bv` | 0 | unknown | — |
| 17 | INDESIT | oven | `arcelik-as` | 3 | group_factory | EG, IT, TR |
| 17 | INDESIT | dishwasher | `arcelik-as` | 2 | group_factory | PL, TR |
| 17 | INDESIT | washing-machine | `arcelik-as` | 5 | group_factory | IT, PL, RO, SK, TR |
| 17 | INDESIT | refrigerator | `arcelik-as` | 5 | group_factory | EG, IT, RO, TR |
| 17 | INDESIT | air-conditioner | `arcelik-as` | 3 | group_factory | BD, PK, TR |
| 17 | INDESIT | freezer | `arcelik-as` | 2 | group_factory | EG, IT |
| 18 | THOMSON | tv | `talisman-brands-inc` | 0 | unknown | — |
| 18 | THOMSON | oven | `talisman-brands-inc` | 0 | unknown | — |
| 18 | THOMSON | dishwasher | `talisman-brands-inc` | 0 | unknown | — |
| 18 | THOMSON | washing-machine | `talisman-brands-inc` | 0 | unknown | — |
| 18 | THOMSON | refrigerator | `talisman-brands-inc` | 0 | unknown | — |
| 18 | THOMSON | wine-cooler | `talisman-brands-inc` | 0 | unknown | — |
| 18 | THOMSON | freezer | `talisman-brands-inc` | 0 | unknown | — |
| 19 | LIEBHERR | refrigerator | `liebherr-international-ag` | 0 | unknown | — |
| 19 | LIEBHERR | wine-cooler | `liebherr-international-ag` | 0 | unknown | — |
| 19 | LIEBHERR | freezer | `liebherr-international-ag` | 0 | unknown | — |
| 20 | CONTINENTAL EDISON | tv | `cdiscount-sa` | 0 | unknown | — |
| 20 | CONTINENTAL EDISON | oven | `cdiscount-sa` | 0 | unknown | — |
| 20 | CONTINENTAL EDISON | dishwasher | `cdiscount-sa` | 0 | unknown | — |
| 20 | CONTINENTAL EDISON | washing-machine | `cdiscount-sa` | 0 | unknown | — |
| 20 | CONTINENTAL EDISON | refrigerator | `cdiscount-sa` | 0 | unknown | — |
| 20 | CONTINENTAL EDISON | freezer | `cdiscount-sa` | 0 | unknown | — |
| 21 | BRANDT | oven | `cafom-sa` | 0 | unknown | — |
| 21 | BRANDT | dishwasher | `cafom-sa` | 0 | unknown | — |
| 21 | BRANDT | washing-machine | `cafom-sa` | 0 | unknown | — |
| 21 | BRANDT | refrigerator | `cafom-sa` | 0 | unknown | — |
| 21 | BRANDT | freezer | `cafom-sa` | 0 | unknown | — |
| 22 | MIELE | oven | `miele-cie-kg` | 0 | unknown | — |
| 22 | MIELE | dishwasher | `miele-cie-kg` | 0 | unknown | — |
| 22 | MIELE | washing-machine | `miele-cie-kg` | 0 | unknown | — |
| 22 | MIELE | refrigerator | `miele-cie-kg` | 0 | unknown | — |
| 22 | MIELE | wine-cooler | `miele-cie-kg` | 0 | unknown | — |
| 22 | MIELE | freezer | `miele-cie-kg` | 0 | unknown | — |
| 23 | HOTPOINT | oven | `arcelik-as` | 3 | group_factory | EG, IT, TR |
| 23 | HOTPOINT | washing-machine | `arcelik-as` | 5 | group_factory | IT, PL, RO, SK, TR |
| 23 | HOTPOINT | refrigerator | `arcelik-as` | 5 | group_factory | EG, IT, RO, TR |
| 23 | HOTPOINT | freezer | `arcelik-as` | 2 | group_factory | EG, IT |
| 24 | SCHNEIDER | tv | `schneider-consumer-ip-sas` | 0 | unknown | — |
| 24 | SCHNEIDER | oven | `schneider-consumer-ip-sas` | 0 | unknown | — |
| 24 | SCHNEIDER | washing-machine | `schneider-consumer-ip-sas` | 0 | unknown | — |
| 24 | SCHNEIDER | refrigerator | `schneider-consumer-ip-sas` | 0 | unknown | — |
| 24 | SCHNEIDER | freezer | `schneider-consumer-ip-sas` | 0 | unknown | — |
| 25 | PANASONIC | tv | `panasonic-holdings-corp` | 0 | unknown | — |
| 25 | PANASONIC | air-conditioner | `panasonic-holdings-corp` | 0 | unknown | — |
| 26 | PROLINE | tv | `fnac-darty-sa` | 0 | unknown | — |
| 26 | PROLINE | oven | `fnac-darty-sa` | 0 | unknown | — |
| 26 | PROLINE | dishwasher | `fnac-darty-sa` | 0 | unknown | — |
| 26 | PROLINE | washing-machine | `fnac-darty-sa` | 0 | unknown | — |
| 26 | PROLINE | refrigerator | `fnac-darty-sa` | 0 | unknown | — |
| 26 | PROLINE | freezer | `fnac-darty-sa` | 0 | unknown | — |
| 27 | FRIGELUX | refrigerator | `frio-entreprise-sas` | 0 | unknown | — |
| 27 | FRIGELUX | freezer | `frio-entreprise-sas` | 0 | unknown | — |
| 28 | GORENJE | oven | `hisense-home-appliances-group-co-ltd` | 1 | group_factory | CZ |
| 28 | GORENJE | dishwasher | `hisense-home-appliances-group-co-ltd` | 0 | unknown | — |
| 28 | GORENJE | washing-machine | `hisense-home-appliances-group-co-ltd` | 0 | unknown | — |
| 28 | GORENJE | refrigerator | `hisense-home-appliances-group-co-ltd` | 1 | group_factory | RS |
| 28 | GORENJE | freezer | `hisense-home-appliances-group-co-ltd` | 1 | group_factory | RS |
| 29 | SONY | tv | `sony-group-corp` | 0 | unknown | — |
| 30 | OUKITEL | smartphones | `shenzhen-yunji-intelligent-technology-co-ltd` | 0 | unknown | — |
