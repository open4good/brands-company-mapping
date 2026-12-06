# Brands maintenance batch 004

- Date: 2026-12-06
- Mode: schema (lot 2, additive) and sourced commitments
- Scope: 5 companies behind the brands that cover most rated products on nudger (top 30 measured on 2026-12-03, batch 002)
- Tracking: GOU-3734 (brand lot 2, card E)
- `provenance`: `{ "maintainedBy": "maintenance-marques", "batch": "004", "updatedAt": "2026-12-06" }` on the 5 files below.
  The card asked for batch `002`, but batches 002 and 003 already exist in this repository (`brands-maintenance`):
  `004` keeps batch numbers unique and does not overwrite `reports/brands-maintenance-batch-002.md`.

## Schema (additive)

Every file on `main` stays valid without change (`OK: referential + 87 company files valid against v3 schema`,
before and after).

- `manufacturing[].confidence`: `group_factory`, `merchant_declared_country` or `unknown` (optional, `unknown` when absent).
- `manufacturing[].lat` / `lon`: optional (site known only at country level); when one is present, the other is required.
- `commitments[]`: `type` (`sbti_validated`, `cdp_score`, `csrd_report`, `bcorp`), `value` (boolean), `url`, `retrievedAt`
  (`YYYY-MM-DD`) required; `detail` and `validUntil` optional. `scripts/validate.py` also rejects a type listed twice.

The values are those read by the `services/brand` loader of open4goods (GOU-3729, commit 562c85c7).

## Companies treated

| Brands (top 30) | Company | Commitments written |
| --- | --- | --- |
| SAMSUNG | `samsung-electronics-co-ltd` | CDP B (2026) |
| LG | `lg-electronics-inc` | SBTi validated (1.5°C), CDP B (2026) |
| ELECTROLUX | `electrolux-ab` | SBTi validated (1.5°C, net zero), CDP A- (2026), ESRS sustainability statement 2025 |
| BEKO, INDESIT, HOTPOINT/ARISTON | `arcelik-as` | SBTi validated (1.5°C, net zero), CDP A (2026) |
| BOSCH, SIEMENS, NEFF (via `bsh-hausgerate-gmbh`) | `robert-bosch-gmbh` (group of BSH) | SBTi validated (1.5°C), CDP A (2026) |

HISENSE (5th brand) was not taken: Arçelik carries three brands of the top 30. The SBTi dashboard lists only Hisense
subsidiaries (Hisense Visual Technology and Hisense Commercial Cold Chain: "Commitment to Set Targets"; Qingdao Hisense
Hitachi: validated), not `hisense-home-appliances-group-co-ltd`.

All entries have `value: true`. No `value: false` was written: no consulted source states that a company does not hold
a commitment (absence from a list or a search is not written).

## Sources

All read on 2026-12-06.

- **SBTi**: [Target Dashboard](https://sciencebasedtargets.org/target-dashboard); the table is loaded by the page, the
  same data is in the [companies export](https://files.sciencebasedtargets.org/production/files/companies-excel.xlsx)
  (last modified 2026-12-03). Rows used:
  - Electrolux Group (SBTi 40004265): near-term and net-zero "Validated Targets", 1.5°C, 2030 / 2050.
  - LG Electronics Inc. (40008240): near-term "Validated Targets", 1.5°C, 2030; no net-zero target.
  - ARÇELİK A.Ş. (40003247): near-term and net-zero "Validated Targets", 1.5°C, 2030 / 2050.
  - Robert Bosch GmbH (40006636, LEI 529900F0LT5OP4SV6122, same as `robert-bosch-gmbh`): near-term "Validated Targets", 1.5°C, 2030.
- **CDP**: [public scores page](https://www.cdp.net/en/data/scores). Its tables are embedded Flourish visualisations:
  [2026 public scores](https://flo.uri.sh/visualisation/30934050/embed) and
  [2025 public scores](https://flo.uri.sh/visualisation/28119771/embed). Climate column, 2026 (2025):
  Samsung Electronics B (B), LG Electronics B (A-), Electrolux A- (A), ARÇELİK A.Ş. A (A), Robert Bosch GmbH A (A).
  The 2026 cycle is written in `detail`.
- **CSRD / ESRS**: [Electrolux Group Annual Report 2025](https://mb.cision.com/Main/1853/4309679/3941763.pdf)
  (regulatory filing on Cision), p. 77: "the Group reports its sustainability information in accordance with the
  requirements of the Swedish Annual Accounts Act, European Sustainability Reporting Standards ("ESRS"), and the EU Taxonomy."

## URL check

| Checked at (UTC) | HTTP | URL |
| --- | --- | --- |
| 2026-12-06T10:22:03Z | 200 application/pdf | https://mb.cision.com/Main/1853/4309679/3941763.pdf |
| 2026-12-06T10:22:06Z | 200 text/html | https://sciencebasedtargets.org/target-dashboard |
| 2026-12-06T10:22:08Z | 200 text/html | https://www.cdp.net/en/data/scores |

## Sources ignored

- **B Corp directory** (bcorporation.net): every page returns 403 (Cloudflare challenge) to scripted requests. Not
  bypassed. No `bcorp` entry was written; search engines show no B Corp profile for these five groups, which proves
  nothing.
- **electroluxgroup.com**: 403 to scripted requests, not bypassed. The same annual report was read on Cision.
  Electrolux's press release on the CDP A List was not used.
- **Arçelik awards page** ([bekocorporate.com](https://www.bekocorporate.com/en/sustainability/awards-achievements/)):
  only covers the CDP 2024 cycle; the CDP page gives 2025 and 2026.
- **LG CDP questionnaire** (LGE-CDP-CC-2025.pdf): a response, not a score.
- Rating agencies (MSCI, Sustainalytics, S&P, EcoVadis): not consulted, as decided on 2026-12-02.

## Doubts (data not written)

- **BSH Hausgeräte GmbH**: no SBTi, CDP or ESRS entry of its own. CDP lists the Turkish subsidiary BSH Ev Aletleri as
  "see disclosing organization"; BSH says it reports inside the Bosch Group sustainability report. The commitments are
  written on the group `robert-bosch-gmbh` only, never on `bsh-hausgerate-gmbh`.
- **Robert Bosch GmbH CSRD**: the Bosch Sustainability Report 2025 is "with reference to" GRI; the annual report was not
  checked for an ESRS statement. No `csrd_report` entry.
- **Arçelik CSRD**: the Integrated Report 2025 says it is prepared in accordance with, among others, the "EU Corporate
  Sustainability Reporting Directive (CSRD)" and has a CSRD index (annex 20). It is voluntary, with no ESRS statement of
  compliance (BP-1) and limited assurance on selected data only; the statutory report follows TSRS. Not written,
  to decide in the next batch.
- **Samsung Electronics, LG Electronics CSRD**: their 2025 reports are prepared under GRI; ESRS appears only in the
  materiality method. Neither says it is not prepared under ESRS, so no `value: false`.
- **Samsung Electronics SBTi**: no row in the dashboard. Absence is not written.
- `arcelik-as` keeps its older `scores.spglobal` and `xmetas` (batch 001): out of scope, not re-checked.
