#!/usr/bin/env python3
"""Coverage of the manufacturing sites displayed by brand × vertical.

A pair (brand, vertical) is covered when the brand page would show at least one
manufacturing site for that vertical. The resolution follows
`BrandService.displayedManufacturingSites` of open4goods `services/brand`:

1. the company is the `manufacturers` entry of the brand that lists the
   vertical, otherwise the brand `company-id`;
2. its sites applying to the vertical (`categories` lists it or is empty) are
   kept when their `confidence` is `group_factory` or `merchant_declared_country`
   (absent means `unknown`) and at least one source has an `url` and a `license`;
3. without such a site, the sites of its group (`parentCompanyId`) are used.

With `--max-rank N`, the pairs of the brands ranked after N count as not covered
in the headline figure (brands not yet curated), the displayed figure is given too.

The list of pairs is a dated snapshot of `GET /brands/{slug}` (verticals where
the brand has rated products), written by `--fetch`.

Usage:
  python3 scripts/manufacturing_coverage.py --pairs reports/data/<snapshot>.json [--max-rank 15] [--out <file>.md]
  python3 scripts/manufacturing_coverage.py --fetch https://beta.nudger.fr/api --brands SAMSUNG,LG,... \
      --out reports/data/<snapshot>.json
"""
import argparse
import datetime
import json
import pathlib
import re
import sys
import unicodedata
import urllib.parse
import urllib.request

REPO = pathlib.Path(__file__).resolve().parent.parent
DISPLAYED = ("group_factory", "merchant_declared_country")


def load(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8"))


def sanitize(name: str) -> str:
    """Same key as BrandService.sanitizeBrand: spaces normalized, upper case, accents stripped."""
    text = " ".join((name or "").split()).upper()
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn").strip()


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", sanitize(name).lower()).strip("-")


def brand_index(referential: dict) -> dict:
    index = {}
    for brand in referential.get("brands", []):
        for name in [brand.get("canonicalName")] + list(brand.get("synonyms", [])):
            if name:
                index.setdefault(sanitize(name), brand)
    return index


def displayable(company: dict, vertical: str) -> list:
    sites = []
    for site in company.get("manufacturing", []):
        categories = site.get("categories") or []
        if categories and vertical not in categories:
            continue
        if site.get("confidence") not in DISPLAYED:
            continue
        if any(src.get("url") and src.get("license") for src in site.get("sources", [])):
            sites.append(site)
    return sites


def resolve_sites(brand: dict, vertical: str, companies: dict):
    """Returns (company id used, displayed sites) for one brand × vertical."""
    company_id = brand.get("company-id")
    for entry in brand.get("manufacturers", []):
        if vertical in entry.get("categories", []):
            company_id = entry.get("company-id")
            break
    company = companies.get(company_id)
    if company is None:
        return company_id, []
    sites = displayable(company, vertical)
    group = companies.get(company.get("parentCompanyId"))
    if not sites and group is not None and displayable(group, vertical):
        return group["id"], displayable(group, vertical)
    return company_id, sites


def fetch(api: str, brands: list, out: pathlib.Path) -> int:
    today = datetime.date.today().isoformat()
    snapshot = {"source": f"{api.rstrip('/')}/brands/{{slug}}?domainLanguage=fr", "retrievedAt": today, "brands": []}
    for rank, name in enumerate(brands, start=1):
        url = f"{api.rstrip('/')}/brands/{urllib.parse.quote(slug(name))}?domainLanguage=fr"
        with urllib.request.urlopen(url, timeout=30) as response:
            body = json.load(response)
        verticals = [{"verticalId": v["verticalId"], "productCount": v.get("productCount")}
                     for v in body.get("verticals", [])]
        snapshot["brands"].append({"rank": rank, "brand": name, "slug": body.get("slug"), "verticals": verticals})
    out.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{sum(len(b['verticals']) for b in snapshot['brands'])} pairs written to {out}")
    return 0


def report(pairs_path: pathlib.Path, max_rank=None) -> str:
    snapshot = load(pairs_path)
    referential = load(REPO / "brands-company-mapping.json")
    companies = {p.stem: load(p) for p in sorted((REPO / "brands").glob("*.json"))}
    index = brand_index(referential)

    rows, total, covered, displayed = [], 0, 0, 0
    by_confidence = {c: 0 for c in DISPLAYED}
    for entry in snapshot["brands"]:
        brand = index.get(sanitize(entry["brand"]))
        for vertical in entry["verticals"]:
            total += 1
            vertical_id = vertical["verticalId"]
            company_id, sites = (None, []) if brand is None else resolve_sites(brand, vertical_id, companies)
            level = next((c for c in DISPLAYED if any(s.get("confidence") == c for s in sites)), None)
            if level:
                displayed += 1
            if level and (max_rank is None or entry["rank"] <= max_rank):
                covered += 1
                by_confidence[level] += 1
            countries = sorted({s["country"] for s in sites})
            rows.append((entry["rank"], entry["brand"], vertical_id, company_id or "—", len(sites),
                         level or "unknown", ", ".join(countries) or "—"))

    pct = 100.0 * covered / total if total else 0.0
    scope = "" if max_rank is None else f", brands ranked 1 to {max_rank} only"
    lines = [f"Brand × vertical pairs: **{covered} / {total} covered ({pct:.1f} %){scope}**.", ""]
    if max_rank is not None:
        lines += [f"All brands of the snapshot, as the brand page would display them: {displayed} / {total} "
                  f"({100.0 * displayed / total if total else 0.0:.1f} %).", ""]
    lines += [
        f"- Pairs: `{pairs_path.relative_to(REPO)}` ({snapshot['source']}, read {snapshot['retrievedAt']}).",
        "- A pair is covered when the brand page displays at least one site for it "
        "(`BrandService.displayedManufacturingSites`).",
        "",
        "| Confidence (strongest of the pair, covered pairs) | Pairs |",
        "|---|---|",
    ]
    lines += [f"| `{c}` | {by_confidence[c]} |" for c in DISPLAYED]
    lines += [f"| not covered | {total - covered} |", "",
              "| Rank | Brand | Vertical | Company read | Sites | Confidence | Countries |", "|---|---|---|---|---|---|---|"]
    lines += [f"| {r[0]} | {r[1]} | {r[2]} | `{r[3]}` | {r[4]} | {r[5]} | {r[6]} |" for r in rows]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pairs", type=pathlib.Path, help="snapshot of the brand × vertical pairs")
    parser.add_argument("--fetch", metavar="API", help="front-api base URL: write a new snapshot to --out")
    parser.add_argument("--brands", help="comma-separated brand names, in rank order (with --fetch)")
    parser.add_argument("--max-rank", type=int, help="count only the brands ranked 1 to N as covered")
    parser.add_argument("--out", type=pathlib.Path, help="output file (default: stdout)")
    args = parser.parse_args()
    if args.fetch:
        if not args.brands or not args.out:
            parser.error("--fetch needs --brands and --out")
        return fetch(args.fetch, [b.strip() for b in args.brands.split(",") if b.strip()], args.out)
    if not args.pairs:
        parser.error("--pairs or --fetch is required")
    text = report(args.pairs.resolve(), args.max_rank)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
