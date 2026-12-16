#!/usr/bin/env python3
"""Write the notes of one Baromètre SAV edition into brands-company-mapping.json
from the CSV entered by hand (template of the GOU-3725 runbook):

    famille;marque;fiabilite_200;reparabilite_200;durabilite_200;url_page_famille;date_releve

The edition and its families must already be declared in
`serviceBarometerEditions`: a CSV `famille` is matched to the family whose
`label` is the same text. A CSV `marque` is matched to a brand by its sanitized
canonicalName, normalizedName or synonyms (same rule as nudger). A brand that
matches nothing is printed and left out: no brand entry is created here.

The notes of this edition are replaced on every matched brand; other editions
are kept. An empty note stays absent, never 0. Run validate.py afterwards.

Usage: python3 scripts/import_service_barometer.py <edition> <file.csv>
"""
import csv
import json
import pathlib
import sys
import unicodedata

REPO = pathlib.Path(__file__).resolve().parent.parent
REFERENTIAL = REPO / "brands-company-mapping.json"
NOTES = (("fiabilite_200", "reliability"), ("reparabilite_200", "repairability"), ("durabilite_200", "durability"))


def sanitize(name: str) -> str:
    """Upper-case, single spaces, no accents: BrandService.sanitizeBrand."""
    text = unicodedata.normalize("NFD", " ".join((name or "").upper().split()))
    return "".join(c for c in text if unicodedata.category(c) != "Mn").strip()


def note(value: str, where: str):
    value = (value or "").strip()
    if not value:
        return None
    if not value.isdigit() or int(value) > 200:
        sys.exit(f"{where}: note {value!r} is not an integer from 0 to 200")
    return int(value)


def main() -> int:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    edition_id, csv_path = sys.argv[1], pathlib.Path(sys.argv[2])
    referential = json.loads(REFERENTIAL.read_text(encoding="utf-8"))

    edition = next((e for e in referential.get("serviceBarometerEditions", []) if e["edition"] == edition_id), None)
    if edition is None:
        sys.exit(f"Edition {edition_id!r} is not declared in serviceBarometerEditions")
    family_by_label = {f["label"]: f["family"] for f in edition["families"]}

    brand_by_name = {}
    for brand in referential["brands"]:
        for name in [brand["canonicalName"], brand.get("normalizedName")] + brand.get("synonyms", []):
            if name:
                brand_by_name.setdefault(sanitize(name), brand)

    ratings, unmatched = {}, {}
    with csv_path.open(encoding="utf-8", newline="") as handle:
        for line, row in enumerate(csv.DictReader(handle, delimiter=";"), start=2):
            where = f"{csv_path.name}:{line}"
            if row["famille"] not in family_by_label:
                sys.exit(f"{where}: family label {row['famille']!r} is not declared in edition {edition_id}")
            rating = {"edition": edition_id, "family": family_by_label[row["famille"]]}
            for column, key in NOTES:
                value = note(row[column], where)
                if value is not None:
                    rating[key] = value
            rating["url"] = row["url_page_famille"].strip()
            rating["retrievedAt"] = row["date_releve"].strip()
            brand = brand_by_name.get(sanitize(row["marque"]))
            if brand is None:
                unmatched.setdefault(row["marque"], []).append(row["famille"])
                continue
            ratings.setdefault(brand["canonicalName"], []).append(rating)

    for brand in referential["brands"]:
        kept = [r for r in brand.get("serviceBarometer", []) if r.get("edition") != edition_id]
        kept += sorted(ratings.get(brand["canonicalName"], []), key=lambda r: r["family"])
        if kept:
            brand["serviceBarometer"] = kept
        else:
            brand.pop("serviceBarometer", None)

    REFERENTIAL.write_text(json.dumps(referential, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    written = sum(len(r) for r in ratings.values())
    print(f"Edition {edition_id}: {written} notes written on {len(ratings)} brands")
    for name, families in sorted(unmatched.items()):
        print(f"  not in the referential: {name} ({', '.join(families)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
