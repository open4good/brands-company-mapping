# Manufacturing sites, lot 3 D2: brands 16 to 30 of the top 30, final coverage

- Date: 2026-12-18
- Tracking: GOU-4415 (parent GOU-3726, decisions D6 of GOU-3433). Follows D1 (GOU-4414, PR #11,
  `reports/manufacturing-sites-lot3-d1.md`): same rules, same sources, same validator.
- Scope: brands 16 to 30 of the top 30 (`cadrage-lot1`: PHILIPS → OUKITEL), every vertical where the brand has rated
  products (`GET /brands/{slug}` on beta, new snapshot `reports/data/top30-brand-verticals-2026-12-18-final.json`).
- Sites are written on the company the brand resolves to for the vertical (`manufacturers`, else `company-id`):
  PHILIPS × tv on `tp-vision-europe-bv` (its `manufacturers` entry), the other brands on their `company-id`.
- Distributor brands (CONTINENTAL EDISON, PROLINE) and licensed brands (THOMSON, SCHNEIDER) have no `manufacturers`
  entry: nothing is written on the brand owner or the retailer (the page shows "unknown").
- No schema or validator change; `provenance` left unchanged (not a `maintenance-marques` batch).
- Display only, behind `front.brands.enabled` / `brandPagesEnabled`; nothing enters the ImpactScore.
- Merge order: the loader of GOU-4411 (`525606d15`) is in the release in production (ancestor of `v1.0.106`, checked
  for D1 on 2026-12-18), so this PR has no merge prerequisite.

## Sources and rules applied

Same as D1:

- `group_factory` only: a site published by the company on its own domain (report, fact sheet, corporate page, own
  newsroom), licence `Données publiées par la société`, kept only with a verbatim quote naming the place and the
  product category.
- `merchant_declared_country`: none (no "made in" field in `products-moustik`, Icecat needs an account; see D1).
- Wikidata: no factory item for these companies. EEA industrial emissions portal: HTTP 503 again on 2026-12-18, hence
  no coordinates; a city is written only as the source names it.
- Mapping: "fridges and freezers" → `refrigerator` and `freezer`; `wine-cooler` only when the source names wine
  fridges; `oven` only for ovens or range cookers (not hobs nor steam cookers); washer-dryers → `washing-machine`.
- At most 5 sites per company × vertical; plants closed, sold, or serving only another market are not written.

## Additions (17 sites, 6 company files)

| Company | Brands (rank) | Sites | Verticals with a site |
| --- | --- | --- | --- |
| `tp-vision-europe-bv` | PHILIPS (16), tv only | 1 (country) | tv |
| `liebherr-international-ag` | LIEBHERR (19) | 3 | refrigerator, freezer, wine-cooler |
| `miele-cie-kg` | MIELE (22) | 6 | oven, dishwasher, washing-machine |
| `panasonic-holdings-corp` | PANASONIC (25) | 3 | air-conditioner |
| `sony-group-corp` | SONY (29) | 2 | tv |
| `shenzhen-yunji-intelligent-technology-co-ltd` | OUKITEL (30) | 1 | smartphones |

INDESIT, HOTPOINT (`arcelik-as`) and GORENJE (`hisense-home-appliances-group-co-ltd`) were already displayed with the
sites written in D1; nothing new was found for GORENJE × dishwasher and washing-machine. No data was removed.

## Sample for the reviewer (10 sites)

| Company | Site | Source, quote |
| --- | --- | --- |
| `liebherr-international-ag` | DE Ochsenhausen, refrigerator + freezer | liebherr.com, virtual tours of the factories: "In Ochsenhausen (Germany). […] produce modern, energy-efficient fridges and freezers, in both the stand-alone and integrated ranges" |
| `liebherr-international-ag` | AT Lienz, wine-cooler | liebherr.com (UK), PSTI page: "As a guide, most wine fridges and Monolith appliances are built in Lienz, integrated appliances in Ochsenhausen, and freestanding in Marica." |
| `liebherr-international-ag` | BG Marica, refrigerator + freezer | virtual tours: "Our factory in Marica […] manufacture high-quality fridges and freezers"; PSTI page: "freestanding in Marica" |
| `miele-cie-kg` | DE Gütersloh, washing-machine | "Miele at a glance" 2025 (PDF of 2026-03-31), p. 1: "Gütersloh (washing machines, washer-dryers, electronic components)" |
| `miele-cie-kg` | CZ Uničov, dishwasher | same, p. 2: "Unicov, Czech Republic (washing machines, tumble dryers, dishwashers)" |
| `miele-cie-kg` | DE Oelde, oven | same, p. 2: "Oelde (ovens, dialog ovens)" |
| `tp-vision-europe-bv` | CN (country), tv | TP Vision CSR and sustainability report 2023, p. 14: stock "for European markets" from Gorzów warehouse, "shipments from the TP Vision factories in China are made by sea rather than rail" |
| `sony-group-corp` | MY (country), tv | sony.co.jp, release of 2026-03-31: "Sony EMCS (Malaysia) Sdn. Bhd.("SOEM"), a subsidiary responsible for the manufacturing function of Sony's home entertainment products", which "includes […] Consumer TVs (BRAVIA)" |
| `panasonic-holdings-corp` | MY Shah Alam, air-conditioner | news.panasonic.com, 2026-02-12: "PAPAMY operates a production factory for room air conditioners" |
| `shenzhen-yunji-intelligent-technology-co-ltd` | CN Guanlan, smartphones | oukitel.com, "Team & Partners": "a professional mobile phone manufacturing line […] Modern factory with advance equipment in Guanlan,Baoan" |

Other sites: Miele Ksawerów (p. 2, "washing machines"), Bielefeld (p. 1, "dishwashers"), Opelika (p. 2, "ovens, range
cookers"); Liebherr Lienz for fridges and freezers (virtual tours); Sony Shanghai (same release: "Shanghai Suoguang
Visual Products Co., Ltd. ("SSVE"), also a subsidiary responsible for the manufacturing function of Sony's home
entertainment products"); Panasonic Kusatsu (news.panasonic.com/jp, 2025-10-01: "冷蔵庫、エアコン […] の開発・生産を行う
草津拠点") and Guangzhou (release of 2023-06-22: "日本向けルームエアコンは現在、草津工場と中国広州工場にて生産しています",
and the 2026 HVAC & CC sites page: "Panasonic Appliances Air-Conditioning (Guangzhou) […] 拠点機能：製造・販売").

## Ignored sources

| Source | Reason |
| --- | --- |
| www.miele.com, .de, .fr (all pages) | HTTP 403, not bypassed; the fact sheets are served by Miele's own media server `media.miele.com` |
| www.sony.com, sony.net and Sony regional sites (sustainability report, securities report) | HTTP 403, not bypassed |
| holdings.panasonic, www.panasonic.com (data book, integrated report) | HTTP 403, not bypassed |
| gorenje.com, Hisense Europe sustainability report 2025 | HTTP 403, not bypassed |
| brandt.com, streamview.com, cdiscount.com | HTTP 403; brandt.fr and tv.mythomson.com: timeout |
| TPV Displays Polska (tpvpolska.pl), Gorzów | TV contract manufacturing of the TPV group, but no source ties it to Philips TVs; TP Vision's own reports name Gorzów as its European warehouse only |
| TPV ESG report 2024 (Xiamen TV products) | TPV group plant, not tied to Philips nor TP Vision |
| Liebherr Aurangabad (IN) | fridges and freezers "for the Indian market": not written for a French brand page |
| Liebherr Kluang (MY) | commercial refrigerators and freezers only |
| Miele Bünde | steam cookers and hobs, not ovens |
| Panasonic Pilsen (CZ) and Utsunomiya (JP) | former TV plants, TV production ended |
| Panasonic Tillières-sur-Avre (FR), Barlassina (IT) | commercial chillers and rooftop units, not room air conditioners |
| Liebherr annual reports 2024 and 2025 | subsidiaries without products |
| Press articles, Wikipedia | press alone is not a source |
| Open Supply Hub | forbidden (paid, D6) |

## Doubts, not written (to review)

- **THOMSON**: Talisman Brands owns the brand and licenses it ("THOMSON licensees are solely responsible for the
  THOMSON branded products manufactured", mythomson.com); in France, large appliances go through Darty as exclusive
  distributor, TVs through StreamView. No licensee publishes its plants. Without a `manufacturers` entry, nothing.
- **SCHNEIDER**: same licence model (schneiderconsumer.com, "Information about the license"); the plants on the brand
  site (Ivry-sur-Seine, Le Mans) are historical. Nothing written.
- **CONTINENTAL EDISON** (Cnova / Cdiscount) and **PROLINE** (Fnac Darty): the groups publish only aggregate supplier
  plant counts (Fnac Darty URD 2025, p. 183: "189 active plants […] 177 in China"), without brand, category nor site.
  Nothing written.
- **BRANDT**: Cafom bought the brands, patents and stock of Groupe Brandt in 2025, not the plants (Cafom half-year
  report 2026, p. 8); the only French production is De Dietrich induction hobs by Arpa, an oven line is "prévue"
  (p. 14). No operating plant for Brandt products: nothing written.
- **FRIGELUX** (Frio Entreprise): no production place published.
- **GORENJE**: the Gorenje companies (Gorenje d.o.o., Valjevo, Mora Moravia) are subsidiaries of Hisense Europe
  Holding GmbH (Hisense Europe sustainability report 2024, p. 8-9); Hisense Home Appliances lists "gorenje" among its
  brands (annual report 2025) but does not consolidate them. The `company-id` of GORENJE may need a correction (to
  check with the D1 doubt on HISENSE × tv). Velenje and Mariánské údolí are production centres, but no reachable
  source ties them to a category.
- **PANASONIC × tv**: no Panasonic source confirms a current TV plant or the outsourcing of Panasonic TVs for Europe.
- **SONY**: the release ties the two plants to "home entertainment products" including BRAVIA TVs, not word by word to
  TVs; SOEM is to be transferred to TCL with the joint venture expected in April 2027, SSVE under discussion. The
  sites will need a `manufacturers` update then.
- **TP Vision**: country only (China); the 2023 report is the latest TP Vision report naming its factories (the 2025
  TPV Europe report: "TPV has 11 global manufacturing bases […] China, Thailand, Mexico, Argentina, Brazil and Poland",
  without products).
- **Miele Gütersloh**: Miele announced in 02/2024 moving "almost all domestic washing machine" assembly to Ksawerów
  by 2027, washer-dryers staying in Gütersloh "until further notice"; the 03/2026 fact sheet still lists washing
  machines. Kept. **Miele Uničov**: the German fact sheet lists only tumble dryers and dishwashers, so only
  `dishwasher` is written. **Miele cold appliances**: no Miele plant is listed for them; nothing written.
- **OUKITEL**: the page is undated and does not name the legal entity owning the factory.

## After merge

The prod reads `main` the next day: check on beta, with the flag on, that `GET /brands/liebherr` lists the Lienz site
for wine-cooler with its source and licence, that `GET /brands/philips` shows China for tv, and that THOMSON,
CONTINENTAL EDISON and PROLINE stay "unknown".

## Coverage (final, 30 brands)

Generated with `python3 scripts/manufacturing_coverage.py --pairs reports/data/top30-brand-verticals-2026-12-18-final.json`.
The new snapshot (read on beta on 2026-12-18, after D1) has the same 142 pairs except SCHNEIDER × washing-machine,
replaced by BRANDT × wine-cooler. Before this PR, `main` gave 65 / 142 on this snapshot (D1 and the WHIRLPOOL, TCL
mapping fixes of #12 and #14). Brands 16 to 30: 23 / 60 pairs covered.

Brand × vertical pairs: **75 / 142 covered (52.8 %)**.

- Pairs: `reports/data/top30-brand-verticals-2026-12-18-final.json` (https://beta.nudger.fr/api/brands/{slug}?domainLanguage=fr, read 2026-12-18).
- A pair is covered when the brand page displays at least one site for it (`BrandService.displayedManufacturingSites`).

| Confidence (strongest of the pair, covered pairs) | Pairs |
|---|---|
| `group_factory` | 75 |
| `merchant_declared_country` | 0 |
| not covered | 67 |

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
| 5 | HISENSE | tv | `hisense-visual-technology-co-ltd` | 0 | unknown | — |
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
| 8 | WHIRLPOOL | oven | `arcelik-as` | 3 | group_factory | EG, IT, TR |
| 8 | WHIRLPOOL | dishwasher | `arcelik-as` | 2 | group_factory | PL, TR |
| 8 | WHIRLPOOL | washing-machine | `arcelik-as` | 5 | group_factory | IT, PL, RO, SK, TR |
| 8 | WHIRLPOOL | refrigerator | `arcelik-as` | 5 | group_factory | EG, IT, RO, TR |
| 8 | WHIRLPOOL | air-conditioner | `arcelik-as` | 3 | group_factory | BD, PK, TR |
| 8 | WHIRLPOOL | freezer | `arcelik-as` | 2 | group_factory | EG, IT |
| 9 | SMEG | oven | `smeg-spa` | 0 | unknown | — |
| 9 | SMEG | dishwasher | `smeg-spa` | 1 | group_factory | IT |
| 9 | SMEG | washing-machine | `smeg-spa` | 1 | group_factory | IT |
| 9 | SMEG | refrigerator | `smeg-spa` | 1 | group_factory | IT |
| 9 | SMEG | wine-cooler | `smeg-spa` | 0 | unknown | — |
| 9 | SMEG | freezer | `smeg-spa` | 1 | group_factory | IT |
| 10 | APPLE | smartphones | `apple-inc` | 0 | unknown | — |
| 11 | TCL | tv | `tcl-electronics-holdings-ltd` | 5 | group_factory | BR, CN, MX, PL, VN |
| 11 | TCL | smartphones | `tcl-electronics-holdings-ltd` | 1 | group_factory | CN |
| 11 | TCL | washing-machine | `tcl-industries-holdings-co-ltd` | 0 | unknown | — |
| 11 | TCL | refrigerator | `tcl-industries-holdings-co-ltd` | 0 | unknown | — |
| 11 | TCL | air-conditioner | `tcl-electronics-holdings-ltd` | 0 | unknown | — |
| 11 | TCL | freezer | `tcl-industries-holdings-co-ltd` | 0 | unknown | — |
| 12 | HAIER | tv | `haier-smart-home-co-ltd` | 0 | unknown | — |
| 12 | HAIER | oven | `haier-smart-home-co-ltd` | 2 | group_factory | IT, TR |
| 12 | HAIER | dishwasher | `haier-smart-home-co-ltd` | 1 | group_factory | TR |
| 12 | HAIER | washing-machine | `haier-smart-home-co-ltd` | 2 | group_factory | CN, IT |
| 12 | HAIER | refrigerator | `haier-smart-home-co-ltd` | 1 | group_factory | RO |
| 12 | HAIER | wine-cooler | `haier-smart-home-co-ltd` | 0 | unknown | — |
| 12 | HAIER | air-conditioner | `haier-smart-home-co-ltd` | 1 | group_factory | TH |
| 12 | HAIER | freezer | `haier-smart-home-co-ltd` | 1 | group_factory | RO |
| 13 | FALCON | oven | `aga-rangemaster-group-ltd` | 2 | group_factory | GB |
| 14 | BLACKVIEW | smartphones | `doke-communication-hk-ltd` | 0 | unknown | — |
| 15 | SIEMENS | oven | `bsh-hausgerate-gmbh` | 4 | group_factory | DE, ES, PL, TR |
| 15 | SIEMENS | dishwasher | `bsh-hausgerate-gmbh` | 3 | group_factory | DE, PL, TR |
| 15 | SIEMENS | washing-machine | `bsh-hausgerate-gmbh` | 3 | group_factory | ES, PL, TR |
| 15 | SIEMENS | refrigerator | `bsh-hausgerate-gmbh` | 3 | group_factory | DE, PL, TR |
| 15 | SIEMENS | wine-cooler | `bsh-hausgerate-gmbh` | 0 | unknown | — |
| 15 | SIEMENS | freezer | `bsh-hausgerate-gmbh` | 1 | group_factory | DE |
| 16 | PHILIPS | tv | `tp-vision-europe-bv` | 1 | group_factory | CN |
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
| 19 | LIEBHERR | refrigerator | `liebherr-international-ag` | 3 | group_factory | AT, BG, DE |
| 19 | LIEBHERR | wine-cooler | `liebherr-international-ag` | 1 | group_factory | AT |
| 19 | LIEBHERR | freezer | `liebherr-international-ag` | 3 | group_factory | AT, BG, DE |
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
| 21 | BRANDT | wine-cooler | `cafom-sa` | 0 | unknown | — |
| 21 | BRANDT | freezer | `cafom-sa` | 0 | unknown | — |
| 22 | MIELE | oven | `miele-cie-kg` | 2 | group_factory | DE, US |
| 22 | MIELE | dishwasher | `miele-cie-kg` | 2 | group_factory | CZ, DE |
| 22 | MIELE | washing-machine | `miele-cie-kg` | 2 | group_factory | DE, PL |
| 22 | MIELE | refrigerator | `miele-cie-kg` | 0 | unknown | — |
| 22 | MIELE | wine-cooler | `miele-cie-kg` | 0 | unknown | — |
| 22 | MIELE | freezer | `miele-cie-kg` | 0 | unknown | — |
| 23 | HOTPOINT | oven | `arcelik-as` | 3 | group_factory | EG, IT, TR |
| 23 | HOTPOINT | washing-machine | `arcelik-as` | 5 | group_factory | IT, PL, RO, SK, TR |
| 23 | HOTPOINT | refrigerator | `arcelik-as` | 5 | group_factory | EG, IT, RO, TR |
| 23 | HOTPOINT | freezer | `arcelik-as` | 2 | group_factory | EG, IT |
| 24 | SCHNEIDER | tv | `schneider-consumer-ip-sas` | 0 | unknown | — |
| 24 | SCHNEIDER | oven | `schneider-consumer-ip-sas` | 0 | unknown | — |
| 24 | SCHNEIDER | refrigerator | `schneider-consumer-ip-sas` | 0 | unknown | — |
| 24 | SCHNEIDER | freezer | `schneider-consumer-ip-sas` | 0 | unknown | — |
| 25 | PANASONIC | tv | `panasonic-holdings-corp` | 0 | unknown | — |
| 25 | PANASONIC | air-conditioner | `panasonic-holdings-corp` | 3 | group_factory | CN, JP, MY |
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
| 29 | SONY | tv | `sony-group-corp` | 2 | group_factory | CN, MY |
| 30 | OUKITEL | smartphones | `shenzhen-yunji-intelligent-technology-co-ltd` | 1 | group_factory | CN |
