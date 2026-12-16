# Baromètre SAV Fnac Darty, 9th edition (2026)

- Date: 2026-12-16
- Mode: additive schema (`serviceBarometerEditions`, `serviceBarometer`) and data of one edition
- Tracking: GOU-4002 (brand lot 2, card L); loader in open4goods `services/brand` (GOU-3998, commit 8d5b0ea6)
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
- **No `routing` is written.** The routing values must be measured on the products of each vertical, which belongs
  to the score card (GOU-3914). Until then, a family covers its vertical only when it is the vertical's single
  family (`dishwasher`, `smartphones`, `wine-cooler`, `air-conditioner`); in `tv`, `washing-machine`, `refrigerator`,
  `freezer` and `oven`, no product can be given a family. Candidate attributes for GOU-3914:
  `DISPLAY_TECHNOLOGY` (`OLED` against the LCD-based values) for TV; `LOADING_TYPE` (`FRONTAL`, `TOP`) for washing
  machines, without a known attribute for washer-dryers; `REFRIGERATOR_TYPE` (`CONGÉLATEUR BAS`,
  `CONGÉLATEUR HAUT`, `TABLE TOP`, `PORTE FRANÇAISE`, `STYLE AMÉRICAIN`, `CÔTE-À-CÔTE`) for fridges and
  (`CONGÉLATEUR VERTICAL`, `CONGÉLATEUR COFFRE`) for freezers; `OVEN_INSTALLATION_TYPE` (`ENCASTRABLE`) and
  `OVEN_ENERGY_TYPE` for ovens and cookers.

## Real coverage by vertical

Measured on 2026-12-16 on production (`products-moustik`, Elasticsearch read connector): rated products
(`scores.ECOSCORE.value` present) by vertical and `attributes.referentielAttributes.BRAND`, the brand resolved through
the canonical names and synonyms of this referential. "Covered" counts the rated products whose brand has a note
in at least one family of the vertical. It is an upper bound: with the routing above, a product only gets the note of
its own family, and multi-family verticals get none until the routing exists.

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

- Routing of products to families, and any use in a score (GOU-3914).
- i18n labels of the new family ids (open4goods, before card M).
- Brand entries for the 10 brands above.
