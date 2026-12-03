# Brands maintenance batch 002

- Date: 2026-12-03
- Mode: fix (identity and brand → company links only)
- Scope: the 30 brands that cover most rated products on nudger (measured on 2026-12-03), plus NEFF and INDESIT
- Tracking: GOU-3471 (lot 1, card A)
- JSON shape: unchanged. No new field, no new identifier key.

## Brand → company links

| Brand | Before | After | Brand → company source |
| --- | --- | --- | --- |
| BOSCH | `bosch-ltd` (Bosch Limited, India) | `bsh-hausgerate-gmbh` | [BSH company portrait](https://www.bsh-group.com/about-bsh/company-portrait/): Bosch is a BSH brand; BSH is the trademark licensee of Robert Bosch GmbH |
| SIEMENS | `siemens-energy-ag` | `bsh-hausgerate-gmbh` | Same page: BSH is the trademark licensee of Siemens AG for the Siemens brand |
| NEFF | `robert-bosch-gmbh` | `bsh-hausgerate-gmbh` | Same page: Neff is a BSH regional brand |
| THOMSON | `thomson-reuters-corp` | `talisman-brands-inc` | [mythomson.com](https://www.mythomson.com/press-release): "Thomson is a trademark of Established" |
| SCHNEIDER | `schneider-electric-se` | `schneider-consumer-ip-sas` | [Licence page](https://www.schneiderconsumer.com/en/information-about-the-license/): "SCHNEIDER and the SCHNEIDER logo are trademarks of Schneider Consumer IP … used under license" |
| CONTINENTAL EDISON | `casino-guichard-perrachon-sa` | `cdiscount-sa` | [continentaledison.fr](https://www.continentaledison.fr/): "Continental Edison, marque Cdiscount"; [legal notice](https://www.continentaledison.fr/mentions-legales/) (RCS Bordeaux 424 059 822) |
| BRANDT | none | `cafom-sa` | [Autorité de la concurrence, décision 26-DCC-115](https://www.autoritedelaconcurrence.fr/sites/default/files/integral_texts/2026-05/26-039%20-%20Publique%20-%20D%C3%A9cision%20simplifi%C3%A9e%2026DCC115.pdf): Cafom SA takes sole control of the Brandt, Vedette, Sauter and De Dietrich brands |
| MIELE | none | `miele-cie-kg` | [Wikidata Q695230](https://www.wikidata.org/wiki/Q695230), [GLEIF](https://api.gleif.org/api/v1/lei-records/529900IZ8AYE18GURC54) |
| PROLINE | none | `fnac-darty-sa` | [EPREL, Proline DD209WH](https://eprel.ec.europa.eu/api/products/refrigeratingappliances2019/1743043): supplier Établissements Darty et Fils, a Fnac Darty subsidiary |
| FRIGELUX | none | `frio-entreprise-sas` | [Frigelux legal notice](https://www.frigelux-shop.com/fr-FR/content/2-mentions-legales): the site publisher is Frio Entreprise, Arnage |
| BLACKVIEW | none | `hong-kong-lelegao-technology-co-ltd` | [Blackview privacy policy](https://www.blackview.hk/privacy): "owned and operated by Hong Kong Lelegao Technology Co., Limited (trading as "Blackview")" |
| OUKITEL | none | `shenzhen-yunji-intelligent-technology-co-ltd` | [About OUKITEL](https://oukitel.com/pages/about-oukitel): "Established Shenzhen Yunji Intelligent Technology Co., Ltd. and registered the OUKITEL brand" |
| HOTPOINT ARISTON (+ synonym `HOTPOINT/ARISTON`) | none, and `HOTPOINT/ARISTON` was not resolved | `arcelik-as` | [Arçelik, 2 April 2024](https://www.newswire.ca/news-releases/arcelik-launches-beko-europe-a-leading-provider-of-sustainable-home-appliances-in-europe-808328487.html): Hotpoint and Indesit are owned brands of Beko Europe (75% Beko B.V., 25% Whirlpool); [Whirlpool 10-K FY2024](https://www.sec.gov/Archives/edgar/data/106640/000010664025000011/whr-20241231.htm): "Whirlpool prior ownership of the Hotpoint brand in the EMEA…" |
| INDESIT | `whirlpool-corp` | `arcelik-as` | Same two sources |
| FALCON (new entry) | absent | `aga-rangemaster-group-ltd` | [AGA Rangemaster](https://www.agarangemaster.co.uk/): "our brands which include AGA, Rangemaster, Mercury, Falcon" |

HOTPOINT and INDESIT now point to `arcelik-as`, like BEKO and HOTPOINT, which already did. The legal owner is Beko Europe B.V. (Breda, LEI 984500BA7EDAE5BC8B05), owned 75% by Beko B.V., an Arçelik subsidiary. No separate file was created for it.

## Companies added (identity only)

Each file has `hq.sources` with every source used for the name, HQ and identifiers. All were retrieved on 2026-12-03. `provenance.batch` = `002`.

| Id | Legal name | HQ | Parent | Wikidata | LEI |
| --- | --- | --- | --- | --- | --- |
| `bsh-hausgerate-gmbh` | BSH Hausgeräte GmbH | DE, Munich (Wikidata coordinates) | `robert-bosch-gmbh` (Wikidata P749; BSH: 100% Bosch since 2015) | Q614920 | 529900FOTM78R9Q9NY89 |
| `miele-cie-kg` | Miele & Cie. KG | DE, Gütersloh (Wikidata coordinates) | none | Q695230 | 529900IZ8AYE18GURC54 |
| `aga-rangemaster-group-ltd` | AGA Rangemaster Group Limited | GB, Nottingham (GLEIF) | not written, see doubts | Q4690950 | 2138003BICVEYCZB9B05 |
| `talisman-brands-inc` | Talisman Brands, Inc. (trading as Established) | US (Wikidata) | not written, see doubts | Q136531408 | none found |
| `schneider-consumer-ip-sas` | Schneider Consumer IP SAS | FR, Paris (legal notice, RCS Paris 811 076 454) | not written, see doubts | none found | none found |
| `cdiscount-sa` | Cdiscount SA | FR, Bordeaux (legal notice, RCS Bordeaux 424 059 822) | `casino-guichard-perrachon-sa` (Wikidata P749 and P127) | Q2943530 | none found |
| `fnac-darty-sa` | Fnac Darty SA | FR, Ivry-sur-Seine (Wikidata coordinates) | none | Q47088340 | 96950091FL62XSLPHO35 |
| `frio-entreprise-sas` | Frio Entreprise SASU | FR, Arnage (GLEIF, SIREN 524 177 508) | not written, see doubts | Q132092229 | 969500CKM7CZUNBFWW07 |
| `cafom-sa` | Cafom SA | FR, Paris (GLEIF, SIREN 422 323 303) | none | Q2930914 | 969500LEX1OL93DGRH34 |
| `hong-kong-lelegao-technology-co-ltd` | Hong Kong Lelegao Technology Co., Limited | HK (privacy policy) | unknown | none found | none found |
| `shenzhen-yunji-intelligent-technology-co-ltd` | Shenzhen Yunji Intelligent Technology Co., Ltd. | CN, Shenzhen (oukitel.com, IFA) | unknown | none (Q31086474 is the brand, not the company) | none found |

Also enriched: `robert-bosch-gmbh` (parent of BSH): Wikidata Q234021, LEI 529900F0LT5OP4SV6122, HQ Gerlingen with Wikidata coordinates.

SIREN numbers are written only in this report: the existing files only use the `wikidata` and `lei` identifier keys.

## Distributor brands

- **PROLINE**: Darty's own brand, linked to its group Fnac Darty SA. The trademark holder may be the subsidiary Établissements Darty et Fils (SIREN 542 086 616, the EPREL supplier). No trademark-register check was done.
- **CONTINENTAL EDISON**: Cdiscount's own brand (stated on the brand site). continentaledison.com also names "ALLEN – Continental Edison", Bettembourg (LU). It may be a licensee for other markets; not confirmed.

## Brands whose manufacturer depends on the category (for card F)

`company-id` keeps the brand owner. Card F will write the manufacturer by category in `manufacturers`.

- **PHILIPS** (`koninklijke-philips-nv`): TVs are made by TP Vision.
- **THOMSON** (`talisman-brands-inc`): brand licensed. StreamView GmbH, the EMEA TV licensee, went bankrupt in April 2026 ([AVCesar](https://www.avcesar.com/thomson-tv-streamview-en-faillite-established-relance-la-recherche-d-un-partenaire-europeen-47345)). TVue (Vienna) has been the EMEA TV licensee since August 2026 ([AVCesar](https://www.avcesar.com/tv-thomson-tvue-prend-la-releve-en-europe-avec-un-accord-de-15-ans-48217)). The appliance licensee in France is not confirmed. Nudger has 83 TVs and 149 appliances.
- **SCHNEIDER**: brand licensed (trademark holder Schneider Consumer IP). TVs and appliances; licensees not identified.
- **SIEMENS / BOSCH**: brands licensed to BSH. Every Nudger product is a home appliance, so BSH is both owner of record and manufacturer here.
- **SHARP** (`sharp-corp`) and **TOSHIBA** (`toshiba-tec-corp`), just after the top 30: TVs are sold under licence. `toshiba-tec-corp` (printers, point-of-sale) is probably not the right company for Toshiba TVs. Not changed: no source checked in this batch.

## Doubts (data not written)

- **BRANDT**: Brandt France was liquidated on 11 December 2025. The Nanterre court chose Cafom in March 2026, and the Autorité de la concurrence cleared the deal on 6 May 2026. The closing of the sale was not confirmed from a primary source.
- **THOMSON / Talisman Brands**: HQ city not written. Wikidata gives Wilmington and Paris; established.inc gives Houston. Wikidata lists Ares Management and Vantiva as parents; not confirmed, not written. The 2022 sale by Technicolor/Vantiva was seen only in a search snippet.
- **SCHNEIDER**: Established (Talisman Brands France) says it acquired a controlling majority of the Schneider brand on 1 October 2024 ([established.inc](https://established.inc/news-and-press-blog-established.inc-the-creative-licensing-company/established-acquires-schneider-and-radiola)). Schneider Consumer IP has the same address and president as Talisman Brands (France) SAS. This is an inference, so `parentCompanyId` stays empty.
- **FALCON / AGA Rangemaster**: Wikidata gives Middleby Corporation as parent since 2015, but middleby.com now shows a restructuring (Composition Brands, "formerly Middleby Residential"). The parent is not written. The HQ city differs between sources (GLEIF: Nottingham; Wikidata: Leamington Spa); GLEIF was kept. The Falcon brand site could not be reached.
- **FRIGELUX**: the brand site publisher is Frio Entreprise. No explicit trademark-owner statement was found. The registry gives Cellars & Co (SIREN 854 065 513, LEI 9695003UWLR2ASV2L790) as president; it is not written as parent.
- **BLACKVIEW**: the brand site names Hong Kong Lelegao Technology, not Shenzhen DOKE Electronic, which other sources cite. Parent unknown.
- **OUKITEL**: a "Yunji Group" parent appears only in a search snippet; not written.
- **BOSH** (typo entry, still `robert-bosch-gmbh`) and the existing `BOSH → BOSCH` suggestion: not changed, out of scope.

## Top 30 check

All 30 brands now resolve to a non-null `company-id`: SAMSUNG, LG, BOSCH, ELECTROLUX, HISENSE, BEKO, CANDY, WHIRLPOOL, SMEG, APPLE, TCL, HAIER, FALCON, BLACKVIEW, SIEMENS, PHILIPS, INDESIT, THOMSON, LIEBHERR, CONTINENTAL EDISON, BRANDT, Miele, HOTPOINT/ARISTON, SCHNEIDER, PANASONIC, Proline, Frigelux, GORENJE, SONY, OUKITEL. Links not changed in this batch were not re-sourced. Their doubts and category cases are listed above.

## Files kept but no longer referenced

`bosch-ltd`, `siemens-energy-ag`, `thomson-reuters-corp` and `schneider-electric-se` are no longer referenced by any brand. They were not deleted: deleting is a separate decision.

## Tooling fix

`scripts/validate.py` and `.github/workflows/jsonValidity.yml` still read `company/*.json` after the files moved to `brands/` (commit 0e70aac).
- The CI has been red on `main` since 2026-06-15.
- The validator checked 0 company files.

Both now read `brands/`. Before this batch: `OK: referential + 0 company files`. After: `OK: referential + 85 company files valid against v3 schema`.

## Sources ignored

- Wikipedia (Hotpoint Ariston history): background only, not cited as a source.
- Search-engine snippets (Technicolor 2022 sale, Cafom closing, Yunji Group): not opened, not used.
- Wikidata item Q60989782 (Blackview): its description ("owned by Gigaset") contradicts the brand's own site.
- Wikidata item Q132001284 (AGA Rangemaster Limited, country FR): probably a wrong match.
