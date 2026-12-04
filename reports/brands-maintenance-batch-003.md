# Brands maintenance batch 003

- Date: 2026-12-04
- Mode: fix (manufacturer by category only)
- Scope: the brands of batch 002 whose manufacturer depends on the category: PHILIPS, THOMSON, SCHNEIDER, SHARP, TOSHIBA (BOSCH and SIEMENS checked, nothing to add)
- Tracking: GOU-3476 (lot 1, card F)
- JSON shape: additive field `manufacturers` on brand entries. Nudger reads it since release v1.0.97 (deployed 2026-12-04, contains GOU-3472, SHA `ef38fa9`).

## Validator and schema

- `schema/brands-company-mapping.schema.json` accepts `manufacturers`: `categories` (at least one, each a known open4goods vertical id), `company-id`, `sources` (at least one, same shape as company sources).
- The known vertical ids are listed in `$defs/verticalId`: the 9 ids of `verticals/src/main/resources/verticals/*.yml` in open4goods on 2026-12-04, enabled or not (`freezer` and `wine-cooler` are hidden but exist).
- `scripts/validate.py` adds two cross-file checks: `company-id` has a `brands/<id>.json` file, and a vertical appears once per brand. It now lists every violation, not only schema ones.
- Checked with a wrong entry (unknown vertical, empty sources, missing company, vertical listed twice): 4 violations reported, exit code 1.

## Manufacturers written

Nudger product counts measured on 2026-12-04 (`products-moustik`, brand × vertical).

| Brand | Vertical | Manufacturer | Sources | Nudger products |
| --- | --- | --- | --- | --- |
| PHILIPS | `tv` | `tp-vision-europe-bv` | [TP Vision, about us](https://www.tpvision.com/about-us): "We focus on developing, manufacturing, marketing and supporting Philips-branded TV and Audio products across Europe, LATAM, and APMEA regions." | 700 |
| SHARP | `tv` | `sharp-consumer-electronics-poland-sp-z-o-o` | [sharpconsumer.com terms](https://www.sharpconsumer.com/terms-conditions/): "sharpconsumer.eu and sharpconsumer.com is a site operated by Sharp Consumer Electronics Poland sp. z o.o."; [UMC, 22 Feb 2017](https://www.prnewswire.co.uk/news-releases/stronger-together-sharp-corporation-acquires-majority-stake-in-skytec-umc-ltd-614451973.html): new Sharp subsidiary "to promote the manufacturing and sale of Sharp branded audio-visual products in Europe", "Skytec UMC's fully owned plant in Poland will become part of the new Sharp subsidiary"; [GLEIF](https://api.gleif.org/api/v1/lei-records/259400N7RQN7AJKH2V14): direct parent Sharp Corporation | 152 |

PHILIPS keeps `koninklijke-philips-nv` for its other verticals (2 smartphones, 1 washing machine). SHARP keeps `sharp-corp` for its appliances.

## Companies added (identity only)

All sources retrieved on 2026-12-04. `provenance.batch` = `003`. Coordinates not written: no source gives them.

| Id | Legal name | HQ | Parent | LEI |
| --- | --- | --- | --- | --- |
| `tp-vision-europe-bv` | TP Vision Europe B.V. | NL, Amsterdam (GLEIF, tpvision.com) | not written, see doubts | 724500YTVL7DJ2FFRE25 |
| `sharp-consumer-electronics-poland-sp-z-o-o` | Sharp Consumer Electronics Poland sp. z o.o. | PL, Łysomice (GLEIF, terms page; KRS 0000255768) | `sharp-corp` (GLEIF direct parent: Sharp Corporation, LEI 353800YEPK9PD7QO3449) | 259400N7RQN7AJKH2V14 |

## Doubts (data not written)

- **TP Vision parent**: GLEIF gives TP Vision Holding B.V. (LEI 549300B3F9JGTD2KMF92) as direct parent; tpvision.com says "TP Vision is fully owned by TPV" (TPV Technology). Neither has a file here; `parentCompanyId` stays empty. The GLEIF record of TP Vision Europe is `LAPSED` (not renewed), the entity is `ACTIVE`.
- **SHARP TV**: no source states in one sentence that Sharp Consumer Electronics Poland makes the TVs. The entry rests on the three sources above (European Sharp TV operator, Sharp's 2017 takeover of UMC with its Polish plant, GLEIF parent). The plant address is not written as a manufacturing site: the link between the UMC plant and the Łysomice address is an inference.
- **THOMSON** (223 TVs, 276 appliances): TVue (Vienna) is the EMEA TV licensee since August 2026 ([AVCesar, 5 Aug 2026](https://www.avcesar.com/tv-thomson-tvue-prend-la-releve-en-europe-avec-un-accord-de-15-ans-48217)), but only trade press says so, its legal name is unknown, and mythomson.com does not name it. The TVs on Nudger were mostly made under StreamView GmbH (insolvent, [mythomson.com](https://www.mythomson.com/press-release)), so TVue would be wrong for them. Appliance licensee not found. Nothing written.
- **SCHNEIDER** (63 TVs, 273 appliances): the [licence page](https://www.schneiderconsumer.com/en/information-about-the-license/) says "SCHNEIDER licensees are solely responsible for the SCHNEIDER branded products manufactured, distributed and sold under license" but names no licensee. Admea / Schneider Consumer Group appear only in old distributor documents. Nothing written.
- **TOSHIBA** (259 TVs): Vestel held the European Toshiba TV licence from 2015, and Hisense owns 95% of Toshiba Visual Solutions since 2018, with a 40-year worldwide brand licence. Only trade press from 2016–2018 was found; toshiba-tv.com and vestel.com could not be read. The current European licensee is not confirmed. Nothing written. `toshiba-tec-corp` (printers, point of sale) is probably the wrong `company-id` for the brand: not changed, out of scope.
- **SIEMENS / BOSCH**: BSH is owner of record and manufacturer of every Nudger product of these brands (batch 002). No entry needed.

## Sources ignored

- Search-engine snippets (Sharp 100% of Skytec UMC, Vestel licence term): not used.
- EC merger decisions M.8263 and M.9194 (Sharp / UMC): downloaded but not readable as text here; not cited.

## Check after merge

Nudger reads `main` daily. On the beta, the PHILIPS and SHARP brand pages should show the TV manufacturer (TP Vision Europe, Sharp Consumer Electronics Poland) once the referential is reloaded.
