#!/usr/bin/env python3
"""Validate the brands-company-mapping referential and every company file
against the v3 JSON schemas, then check the cross-file rules a schema cannot
express: each `manufacturers[].company-id` exists in brands/, a vertical is
listed at most once per brand and a company lists each commitment type at most
once. Reports every violation, exits non-zero if any.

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
        company_ids.add(path.stem)
    companies = len(company_ids)
    total += check_manufacturers(load(REPO / "brands-company-mapping.json"), company_ids)

    if total:
        print(f"FAILED: {total} violation(s)", file=sys.stderr)
        return 1
    print(f"OK: referential + {companies} company files valid against v3 schema")
    return 0


if __name__ == "__main__":
    sys.exit(main())
