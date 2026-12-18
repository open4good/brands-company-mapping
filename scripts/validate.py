#!/usr/bin/env python3
"""Validate the brands-company-mapping referential and every company file
against the v3 JSON schemas, then check the cross-file rules a schema cannot
express: each `manufacturers[].company-id` exists in brands/, a vertical is
listed at most once per brand, a company lists each commitment type at most
once, every manufacturing site country is an assigned ISO 3166-1 alpha-2 code,
and every Baromètre SAV note points to a declared edition and family.
Reports every violation, exits non-zero if any.

Usage: python3 scripts/validate.py
Requires: pip install jsonschema (>= 4.18)
"""
import json
import pathlib
import sys

try:
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource
except ImportError:
    print("Missing dependency: pip install jsonschema", file=sys.stderr)
    sys.exit(2)

REPO = pathlib.Path(__file__).resolve().parent.parent
SCHEMA_DIR = REPO / "schema"


def load(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(path: pathlib.Path, validator: "Draft202012Validator") -> int:
    errors = sorted(validator.iter_errors(load(path)), key=lambda e: e.path)
    for err in errors:
        location = "/".join(str(p) for p in err.path) or "<root>"
        print(f"  {path.relative_to(REPO)} :: {location}: {err.message}", file=sys.stderr)
    return len(errors)


def check_manufacturers(referential: dict, company_ids: set) -> int:
    """Cross-file rules on the optional `manufacturers` array of each brand."""
    errors = 0
    for brand in referential.get("brands", []):
        seen = set()
        for i, entry in enumerate(brand.get("manufacturers", [])):
            where = f"brands-company-mapping.json :: {brand.get('canonicalName')}/manufacturers/{i}"
            company_id = entry.get("company-id")
            if company_id not in company_ids:
                print(f"  {where}: company-id {company_id!r} has no brands/{company_id}.json", file=sys.stderr)
                errors += 1
            for vertical in entry.get("categories", []):
                if vertical in seen:
                    print(f"  {where}: vertical {vertical!r} already has a manufacturer", file=sys.stderr)
                    errors += 1
                seen.add(vertical)
    return errors


def check_service_barometer(referential: dict) -> int:
    """Cross-entry rules of the Baromètre SAV: unique edition and family ids,
    publisher brands present in the referential, one routing attribute per
    vertical with values given to one family only, and each brand note pointing
    to a declared edition and to a family of that edition, once per brand."""
    errors = 0
    families_by_edition = {}
    canonical_names = {brand.get("canonicalName") for brand in referential.get("brands", [])}
    for i, edition in enumerate(referential.get("serviceBarometerEditions", [])):
        where = f"brands-company-mapping.json :: serviceBarometerEditions/{i}"
        edition_id = edition.get("edition")
        if edition_id in families_by_edition:
            print(f"  {where}: edition {edition_id!r} already declared", file=sys.stderr)
            errors += 1
        families = set()
        routing_by_vertical = {}
        for family in edition.get("families", []):
            if family.get("family") in families:
                print(f"  {where}: family {family.get('family')!r} already declared", file=sys.stderr)
                errors += 1
            families.add(family.get("family"))
            routing = family.get("routing")
            if not routing:
                continue
            for vertical in family.get("verticalIds", []):
                attribute, values = routing_by_vertical.setdefault(vertical, (routing.get("attribute"), set()))
                if routing.get("attribute") != attribute:
                    print(f"  {where}: family {family.get('family')!r} routes {vertical!r} on "
                          f"{routing.get('attribute')!r}, another family on {attribute!r}", file=sys.stderr)
                    errors += 1
                    continue
                shared = values & set(routing.get("values", []))
                if shared:
                    print(f"  {where}: family {family.get('family')!r} routes {vertical!r} values "
                          f"{sorted(shared)} already given to another family", file=sys.stderr)
                    errors += 1
                values.update(routing.get("values", []))
        families_by_edition[edition_id] = families
        for publisher in edition.get("publisherBrands", []):
            if publisher not in canonical_names:
                print(f"  {where}: publisher brand {publisher!r} is not a canonicalName", file=sys.stderr)
                errors += 1
    for brand in referential.get("brands", []):
        seen = set()
        for i, rating in enumerate(brand.get("serviceBarometer", [])):
            where = f"brands-company-mapping.json :: {brand.get('canonicalName')}/serviceBarometer/{i}"
            edition_id, family = rating.get("edition"), rating.get("family")
            if edition_id not in families_by_edition:
                print(f"  {where}: edition {edition_id!r} is not declared", file=sys.stderr)
                errors += 1
            elif family not in families_by_edition[edition_id]:
                print(f"  {where}: family {family!r} is not in edition {edition_id!r}", file=sys.stderr)
                errors += 1
            if (edition_id, family) in seen:
                print(f"  {where}: edition {edition_id!r} family {family!r} already listed", file=sys.stderr)
                errors += 1
            seen.add((edition_id, family))
    return errors


# ISO 3166-1 alpha-2 officially assigned codes (ISO 3166 Maintenance Agency, 249 codes).
ISO_3166_ALPHA2 = frozenset("""
AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BV BW
BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI
FJ FK FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY HK HM HN HR HT HU ID IE IL IM IN
IO IQ IR IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME
MF MG MH MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF
PG PH PK PL PM PN PR PS PT PW PY QA RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV
SX SY SZ TC TD TF TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ VA VC VE VG VI VN VU WF WS YE
YT ZA ZM ZW
""".split())


def check_manufacturing(path: pathlib.Path) -> int:
    """Each manufacturing site country is an assigned ISO 3166-1 alpha-2 code
    (the schema only checks the two-capital-letter form)."""
    errors = 0
    for i, site in enumerate(load(path).get("manufacturing", [])):
        country = site.get("country")
        if isinstance(country, str) and country not in ISO_3166_ALPHA2:
            print(f"  {path.relative_to(REPO)} :: manufacturing/{i}/country: {country!r} is not an "
                  f"assigned ISO 3166-1 alpha-2 code", file=sys.stderr)
            errors += 1
    return errors


def check_commitments(path: pathlib.Path) -> int:
    """A company lists each commitment type at most once."""
    errors = 0
    seen = set()
    for i, commitment in enumerate(load(path).get("commitments", [])):
        kind = commitment.get("type")
        if kind in seen:
            print(f"  {path.relative_to(REPO)} :: commitments/{i}: type {kind!r} already listed", file=sys.stderr)
            errors += 1
        seen.add(kind)
    return errors


def main() -> int:
    company_schema = load(SCHEMA_DIR / "company.schema.json")
    root_schema = load(SCHEMA_DIR / "brands-company-mapping.schema.json")
    registry = Registry().with_resources(
        (schema["$id"], Resource.from_contents(schema)) for schema in (company_schema, root_schema)
    )
    root_validator = Draft202012Validator(root_schema, registry=registry)
    company_validator = Draft202012Validator(company_schema, registry=registry)

    total = validate(REPO / "brands-company-mapping.json", root_validator)
    company_ids = set()
    for path in sorted((REPO / "brands").glob("*.json")):
        total += validate(path, company_validator)
        total += check_commitments(path)
        total += check_manufacturing(path)
        company_ids.add(path.stem)
    companies = len(company_ids)
    referential = load(REPO / "brands-company-mapping.json")
    total += check_manufacturers(referential, company_ids)
    total += check_service_barometer(referential)

    if total:
        print(f"FAILED: {total} violation(s)", file=sys.stderr)
        return 1
    print(f"OK: referential + {companies} company files valid against v3 schema")
    return 0


if __name__ == "__main__":
    sys.exit(main())
