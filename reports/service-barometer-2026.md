# Baromètre SAV Fnac Darty, 9th edition (2026)

- Date: 2026-12-16
- Mode: additive schema (`serviceBarometerEditions`, `serviceBarometer`) and data of one edition
- Tracking: GOU-4002 (brand lot 2, card L); loader in open4goods `services/brand` (GOU-3998, commit 8d5b0ea6);
  routing GOU-4407 (2026-12-18), updated by GOU-4440
- Display only: nothing here enters the ImpactScore. The `BRAND_RELIABILITY` criterion is a separate decision (GOU-3914).

## Source and transfer

- Entry made by hand on 2026-12-16 in Goulven's browser (darty.com answers 403 to automated reads), from the data
  of the barometer pages themselves; document `saisie-barometre-2026` of GOU-3999, revision 1.
- Edition: number 9, period June 2025 to May 2026, published on 2026-10-08,
  <https://www.darty.com/barometre-sav>, methodology <https://www.darty.com/barometre-sav/methodologie>.
- 22 families, 180 brand × family rows, three notes out of 200 per row (reliability, repairability, durability), all
  integers, none missing. Each note carries the URL of its family page and `retrievedAt: 2026-12-16`.
- Written with `scripts/import_service_barometer.py 2026 <csv>`: 165 rows on 37 brands of the referential; the 15
  rows of 10 brands absent from the referential are listed below and not written.
- Sums checked against the entry: reliability 19 021 = 17 377 written + 1 644 not written; repairability
  28 493 = 26 585 + 1 908; durability 23 755 = 21 979 + 1 776.
- `publisherBrands: ["PROLINE"]`: Darty's own brand, canonical name of the referential (nudger compares
  sanitized names, so `Proline` reads the same).

## Family → vertical table

Family ids are kebab-case without accents; the site labels them with the i18n key
`brands.barometer.families.<id>`. Ids already labelled in open4goods are reused; the others need their i18n
labels before the beta check (card M). `label` keeps the family name exactly as the barometer writes it.

| Vertical | Family id | Barometer label | Brands | i18n key |
| --- | --- | --- | --- | --- |
| `tv` | `tv-led` | TV LED | 10 | exists |
| `tv` | `tv-oled` | TV OLED | 4 | exists |
| `washing-machine` | `lave-linge-hublot` | LAVE LINGE HUBLOT | 14 | exists |
| `washing-machine` | `lave-linge-top` | LAVE LINGE OUVERTURE DESSUS | 8 | exists ("Lave-linge top") |
| `washing-machine` | `lave-linge-sechant` | LAVE LINGE SECHANT | 12 | new |
| `dishwasher` | `lave-vaisselle` | LAVE VAISSELLE | 10 | exists |
| `refrigerator` | `refrigerateur-americain` | REFRIGERATEUR AMERICAIN | 7 | exists |
| `refrigerator` | `refrigerateur-armoire` | REFRIGERATEUR ARMOIRE | 6 | new |
| `refrigerator` | `refrigerateur-congelateur-en-bas` | REFRIGERATEUR CONGELATEUR EN BAS | 13 | new |
| `refrigerator` | `refrigerateur-congelateur-en-haut` | REFRIGERATEUR CONGELATEUR EN HAUT | 5 | new |
| `refrigerator` | `refrigerateur-sous-plan` | REFRIGERATEUR SOUS PLAN | 5 | new |
| `refrigerator` | `refrigerateur-multi-portes` | RÉFRIGÉRATEUR MULTI-PORTES | 8 | new |
| `freezer` | `congelateur-armoire` | CONGÉLATEUR ARMOIRE | 7 | exists |
| `freezer` | `congelateur-coffre` | CONGÉLATEUR COFFRE | 4 | exists |
| `oven` | `four-encastrable` | FOUR ENCASTRABLE | 11 | exists |
| `oven` | `cuisiniere-induction` | CUISINIÈRE INDUCTION | 9 | new |
| `oven` | `cuisiniere-mixte` | CUISINIÈRE MIXTE | 8 | new |
| `oven` | `cuisiniere-vitroceramique` | CUISINIÈRE VITROCÉRAMIQUE | 8 | new |
| `oven` | `gaziniere` | GAZINIERE | 9 | new |
| `smartphones` | `smartphone` | SMARTPHONE | 8 | exists |
| `wine-cooler` | `cave-de-service` | CAVE DE SERVICE | 6 | new |
| `air-conditioner` | `climatiseur` | CLIMATISEUR | 8 | new |

Choices:

- **LAVE LINGE SECHANT** (`washing-machine`) and **GAZINIERE** (`oven`), offered as extras by the entry, are kept:
  the open4goods verticals already take these categories (`washing-machine.yml` matches "LAVE-LINGE SECHANT" for
  Boulanger, Darty, Electro Depot, Fnac and others; `oven.yml` matches "GAZINIERE" and the three cookers).
- The barometer has no family for pose libre / encastrable dishwashers, combined, one-door fridges or mobile air
  conditioners: those ids of the open4goods list are not used. "Cave de service" and "Climatiseur" are the
  barometer's own families; they are not renamed to "cave à vin" or "climatiseur mobile".
- **Routing**: written by GOU-4407 (2026-12-18) on 9 families, see "Routing" below. Families without `routing` in
  a multi-family vertical receive no product.

## Real coverage by vertical

Measured on 2026-12-16 on production (`products-moustik`, Elasticsearch read connector): rated products
(`scores.ECOSCORE.value` present) by vertical and `attributes.referentielAttributes.BRAND`, the brand resolved through
the canonical names and synonyms of this referential. "Covered" counts the rated products whose brand has a note
in at least one family of the vertical. It is an upper bound: a product only gets the note of its own family. Coverage after routing is in the next
section.

| Vertical | Rated products | Families | Noted brands | Top 30 ≥ 2 % noted | Top 30 ≥ 2 % without a note | Covered (upper bound) | 2026-12-07 cap (study § 2.1) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| refrigerator | 4 126 | 6 | 14 | 9 / 13 | Bosch, Electrolux, Frigelux, Smeg | 51 % | ≥ 62 % |
| tv | 4 427 | 2 | 10 | 6 / 7 | Panasonic | 79 % | 78 % |
| washing-machine | 3 596 | 3 | 15 | 10 / 11 | Siemens | 79 % | 76 % |
| smartphones | 4 165 | 1 | 7 | 2 / 4 | Blackview, Oukitel | 39 % | 87 % |
| oven | 2 686 | 5 | 17 | 7 / 10 | Bosch, Candy, Falcon | 43 % | 73 % |
| dishwasher | 2 073 | 1 | 10 | 9 / 15 | Brandt, Hisense, Hotpoint Ariston, LG, Samsung, Smeg | 64 % | ≥ 75 % |
| wine-cooler | 663 | 1 | 3 | 2 / 4 | Candy, Miele | 11 % | ≥ 69 % |
| freezer | 579 | 2 | 8 | 6 / 13 | Bosch, Brandt, Candy, Gorenje, Hisense, Indesit, Samsung | 37 % | ≥ 58 % |
| air-conditioner | 230 | 1 | 6 | 1 / 5 | Haier, Hisense, LG, Panasonic | 5 % | — |

"Noted brands" counts the referential brands with a note in the vertical, products or not. "Top 30 ≥ 2 %" are the
brands of the top 30 (batch 002) that weigh at least 2 % of the vertical's rated products, the rule of the study's
cap. The barometer lists a brand from 2 % of Fnac Darty's sales in a family, so brands little sold there (Blackview,
Oukitel, Falcon) are absent, as the study expected.

## Routing (GOU-4407)

Measured on 2026-12-18 on production (`products-moustik`, Elasticsearch read connector, `target: "prod"`): rated
products (`scores.ECOSCORE.value` present) of each multi-family vertical, `terms` and `missing` aggregations on
`attributes.indexed.<key>.value`, and an export of the 14 880 rated products of `tv`, `washing-machine`,
`refrigerator` and `oven` (brand, routing attributes, merchant categories) for the coverage. Values are written
exactly as indexed, accents kept. Rule of the study (GOU-3874 § 3): a product gets the note of its family; when the
attribute cannot choose between families, or is missing, it gets none. All families of a vertical route on one
attribute and a value belongs to one family only (`scripts/validate.py`).

### `tv`: `DISPLAY_TECHNOLOGY`

| Value | Rated products | Family |
| --- | --- | --- |
| `LED` | 2 518 | `tv-led` |
| `QLED` | 1 004 | `tv-led` |
| `OLED` | 549 | `tv-oled` |
| `LCD` | 261 | `tv-led` |
| `QNED` | 12 | `tv-led` |
| `MINI LED` | 1 | `tv-led` |
| missing | 92 | none |

QLED, QNED and Mini LED are LCD panels with an LED backlight; the barometer has no family for them, so they go to
TV LED. Darty's family pages could not be read to confirm it (403 to automated reads).

### `washing-machine`: `LOADING_TYPE`

| Value | Rated products | Family |
| --- | --- | --- |
| `FRONTAL` | 2 050 | none (hublot or séchant) |
| `TOP` | 303 | `lave-linge-top` |
| missing | 1 255 | none |

No indexed attribute marks washer-dryers (`INSTALLATION_TYPE`: `POSE LIBRE` 3 240, `ENCASTRABLE` 128, `INTÉGRÉ` 6;
`PRODUCT_TYPE` and `TYPE_DE_PRODUIT` absent). `FRONTAL` holds both families: 405 of the 2 050 `FRONTAL` products have
a merchant category naming a washer-dryer ("LAVE-LINGE SECHANT", "MACHINES A LAVER AVEC SECHE LINGE", "WASHER
DRYERS"). Routing `FRONTAL` to `lave-linge-hublot` would give them the front-loader note, so `lave-linge-hublot` and
`lave-linge-sechant` get no routing. With `FRONTAL` routed to hublot, covered products would be 1 880 (52.1 %).

### `refrigerator`: `REFRIGERATOR_TYPE`

| Value | Rated products | Family |
| --- | --- | --- |
| `CONGÉLATEUR BAS` | 413 | `refrigerateur-congelateur-en-bas` |
| `TIROIR` | 103 | none |
| `CONGÉLATEUR HAUT` | 63 | `refrigerateur-congelateur-en-haut` |
| `CÔTE-À-CÔTE` | 27 | `refrigerateur-americain` |
| `PORTE FRANÇAISE` | 20 | `refrigerateur-multi-portes` |
| `TABLE TOP` | 20 | `refrigerateur-sous-plan` |
| `STYLE AMÉRICAIN` | 15 | `refrigerateur-americain` |
| `CONGÉLATEUR COFFRE` | 3 | none |
| `CONGÉLATEUR VERTICAL` | 3 | none |
| missing | 3 469 | none |

`refrigerateur-armoire` has no value of this attribute and gets no routing. Alternative measured: `OPENING_TYPE`
(`CONGÉLATEUR BAS` 396, `TIROIR` 155, `AMERICAIN` 153, `CONGÉLATEUR HAUT` 107, `ARMOIRE` 73, `1 PORTE` 51,
`2 PORTES` 31, `SIDE-BY-SIDE` 29, missing 3 141) would cover 396 products (9.6 %) and reach armoire, but loses
multi-portes and sous-plan, and the two attributes disagree on the same products (`OPENING_TYPE` `AMERICAIN`:
`REFRIGERATOR_TYPE` `TIROIR` 14, `STYLE AMÉRICAIN` 7, `PORTE FRANÇAISE` 3). Both are missing on 3 008 products (72.7 %).

### `oven`: `OVEN_INSTALLATION_TYPE`

| Value | Rated products | Family |
| --- | --- | --- |
| `ENCASTRABLE` | 337 | `four-encastrable` |
| `INTÉGRÉ` | 334 | none |
| `POSE LIBRE` | 241 | none (cookers and free-standing ovens) |
| missing | 1 787 | none |

The four cooker families (`cuisiniere-induction`, `cuisiniere-mixte`, `cuisiniere-vitroceramique`, `gaziniere`)
differ by hob type, which no indexed attribute holds (`OVEN_ENERGY_TYPE` is the oven's energy: `ELECTRIQUE` 2 640,
`GAZ` 59): no routing. `INTÉGRÉ` is left out: 38 of its 334 products are cookers by `TYPE_DE_PRODUIT` (`CUISINIÈRE`
24, `FREESTANDING COOKER` 14), against 1 of 337 for `ENCASTRABLE`; with it, covered products would be 305 (11.3 %).

### `freezer`: no routing

`INSTALLATION_TYPE` is `POSE LIBRE` (514) or `ENCASTRABLE` (65) on the 579 rated freezers and does not separate
upright from chest; `REFRIGERATOR_TYPE`, `OPENING_TYPE` and `PRODUCT_TYPE` are absent on all of them.
`congelateur-armoire` and `congelateur-coffre` get no routing.

### Update GOU-4440 (2026-12-18)

open4goods PR [#4359](https://github.com/open4good/open4goods/pull/4359) derives two routing attributes from the
merchant categories and offer titles when no datasource gives them (`valueDerivations`: a single value must remain,
merchants that disagree give none):

- `washing-machine` now routes on `WASHING_MACHINE_TYPE`: `FRONT_LOADING` to `lave-linge-hublot`, `TOP_LOADING` to
  `lave-linge-top`, `WASHER_DRYER` to `lave-linge-sechant`. A washer-dryer signal ("LAVE-LINGE SECHANT", "MACHINES A
  LAVER AVEC SECHE LINGE", "WASHER DRYERS", "lave-linge séchant" in two titles) wins over the loading type, so the
  405 washer-dryers among the `FRONTAL` products no longer go to hublot. Simulated on the 3 608 rated products
  (production export of 2026-12-18): 3 202 routed (88.7 %): hublot 2 253, washer-dryer 558, top 391; 47 with
  front and top signals stay without value.
- `freezer` routes on `FREEZER_TYPE`: `UPRIGHT_FREEZER` ("CONGELATEUR ARMOIRE", "CONGELATEUR PORTE", "CONGELATEUR
  TOP", "congélateur armoire / vertical" in two titles) to `congelateur-armoire`, `CHEST_FREEZER` ("CONGELATEUR
  COFFRE", "BAHUT") to `congelateur-coffre`. Simulated: 512 of the 579 rated freezers (88.4 %): armoire 354, coffre
  158; 23 with both signals stay without value. Under-counter freezers with a door ("congélateur top") are upright
  and go to armoire.
- The neutral codes of open4goods GOU-4417 (`AMERICAN_STYLE`, `SIDE_BY_SIDE`, `BOTTOM_FREEZER`, `TOP_FREEZER`,
  `TABLE_TOP`, `FRENCH_DOOR`, `BUILT_IN`, `MINI_LED`) are added next to the French values of the other families: the
  indexed values switch to the codes at the next aggregation of each product, the French ones are removed once no
  product holds them.

The values exist in production after the open4goods release and the next batch; the coverage is measured again on
beta after the batch (GOU-4440). `refrigerateur-armoire` and the refrigerator and oven derivations follow in
open4goods PR 2/2.

### Update GOU-4443 (2026-12-18)

open4goods PR [#4363](https://github.com/open4good/open4goods/pull/4363) (2/2 of GOU-4440) derives the refrigerator
and oven routing attributes the same way:

- `REFRIGERATOR_TYPE` gets the new code `ONE_DOOR` ("REFRIGERATEUR 1 PORTE", "REFRIGERATEUR ARMOIRE"), routed here to
  `refrigerateur-armoire`. Table-top wins over one-door and side-by-side over American; a "combiné",
  "réfrigérateur-congélateur" or "2 portes" signal vetoes one-door and table-top, a "multi-portes", "4 portes" or
  "French door" signal vetoes American. "Multi-portes" is not read as a value: Darty files combined fridges and
  one-door fridges there. Simulated on the 4 136 rated refrigerators (production export of 2026-12-18): 2 751 with a
  value (66.5 %, 667 before): bottom freezer 808, one-door 526, American 235, top freezer 260, table-top 206,
  side-by-side 41, French door 8; 34 with disagreeing signals stay without value.
- `OVEN_INSTALLATION_TYPE`: `BUILT_IN` ("FOUR ENCASTRABLE") and `FREE_STANDING` (cooker, gas cooker, range, free-standing
  oven; the parent "fours et cuisinières" is excluded). Simulated on the 2 699 rated ovens: 2 506 with a value (92.8 %,
  912 before), 15 without. `FREE_STANDING` routes nowhere: the four cooker families need the hob type.

The values exist in production after the open4goods release and the next batch; the coverage is measured again on
beta after the batch (GOU-4443).

### Coverage after routing

Covered: rated products routed to a family in which their brand (canonical name or synonym of this referential)
has a reliability note. Without Proline: the publisher's brand is left out of the score input (study § 5).
Single-family verticals are not changed by routing; their figures are those of 2026-12-16 above.

| Vertical | Rated products | Routed | Covered | Covered without Proline | No value, attribute missing | Upper bound (2026-12-16) |
| --- | --- | --- | --- | --- | --- | --- |
| tv | 4 437 | 4 345 | 3 452 (77.8 %) | 3 439 (77.5 %) | 92 (2.1 %) | 79 % |
| washing-machine | 3 608 | 303 | 241 (6.7 %) | 238 (6.6 %) | 1 255 (34.8 %), and 2 050 `FRONTAL` (56.8 %) | 79 % |
| refrigerator | 4 136 | 558 | 345 (8.3 %) | 336 (8.1 %) | 3 469 (83.9 %) | 51 % |
| oven | 2 699 | 337 | 165 (6.1 %) | 162 (6.0 %) | 1 787 (66.2 %) | 43 % |
| freezer | 579 | 0 | 0 | 0 | 579 (100 %, no separating attribute) | 37 % |
| dishwasher | single family | | | | | 64 % |
| smartphones | single family | | | | | 39 % |
| wine-cooler | single family | | | | | 11 % |
| air-conditioner | single family | | | | | 5 % |

Covered by family: `tv-led` 2 942, `tv-oled` 510, `lave-linge-top` 241, `refrigerateur-congelateur-en-bas` 291,
`refrigerateur-americain` 32, `refrigerateur-multi-portes` 17, `refrigerateur-congelateur-en-haut` 4,
`refrigerateur-sous-plan` 1, `four-encastrable` 165.

Outside TV, coverage is limited by attributes, not by the barometer: a washer-dryer marker, a fridge type filled on
more products, a freezer type (upright or chest) and a cooker hob type would each be an open4goods change.

## Barometer brands absent from the referential (not written)

No brand entry is created here. A later `maintenance-marques` batch can add them with a sourced company; the notes
below can then be written by running the import again. Rated products: production, 2026-12-16.

| Barometer brand | Family | Reliability | Repairability | Durability | Rated products (vertical) |
| --- | --- | --- | --- | --- | --- |
| CLIMADIFF | CAVE DE SERVICE | 130 | 131 | 130 | 36 (wine-cooler) |
| LA SOMMELIERE | CAVE DE SERVICE | 82 | 155 | 119 | 85 (wine-cooler) |
| TECNOLEC | CAVE DE SERVICE | 20 | 114 | 67 | 1 (wine-cooler) |
| AERIAN | CLIMATISEUR | 128 | 137 | 132 | 0 |
| DELONGHI | CLIMATISEUR | 75 | 125 | 100 | 2 (air-conditioner, as DE'LONGHI) |
| TECNOLEC | CUISINIÈRE INDUCTION | 86 | 93 | 89 | 4 (oven) |
| SAUTER | FOUR ENCASTRABLE | 91 | 182 | 137 | 19 (oven) |
| ELECTROLINE | GAZINIERE | 178 | 111 | 145 | 3 (oven) |
| TECNOLEC | LAVE LINGE HUBLOT | 154 | 151 | 153 | 7 (washing-machine) |
| ELECTROLINE | LAVE LINGE SECHANT | 136 | 153 | 145 | 4 (washing-machine) |
| FRIGIDAIRE | REFRIGERATEUR AMERICAIN | 10 | 165 | 87 | 9 (refrigerator) |
| TECNOLEC | REFRIGERATEUR CONGELATEUR EN BAS | 106 | 122 | 114 | 9 (refrigerator) |
| MOULINEX STUDIO | REFRIGERATEUR SOUS PLAN | 188 | 133 | 160 | 3 (refrigerator) |
| TECNOLEC | RÉFRIGÉRATEUR MULTI-PORTES | 159 | 126 | 143 | 9 (refrigerator, same brand as above) |
| LOGICOM | SMARTPHONE | 101 | 10 | 55 | 2 (smartphones) |

- La Sommelière and Climadiff weigh 18 % of the rated wine coolers: adding them would take `wine-cooler` from 11 % to
  29 % (upper bound).
- "MOULINEX STUDIO" is not written as a synonym of MOULINEX: nothing checked says Groupe SEB makes these fridges.
- "DELONGHI" is not written as a synonym either: the referential has no De'Longhi entry.

## Not done here

- Any use in a score (GOU-3914); the routing of products to families is data only (GOU-4407).
- i18n labels of the new family ids (open4goods, before card M).
- Brand entries for the 10 brands above.
