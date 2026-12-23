# Phase 1B investigation summary

**Date:** 2026-12-23 · **Nature:** documentation/evidence only. No code, importer, calculations, thresholds, schemas, or config were created or changed. No existing source file, workbook, extracted CSV, or decision log was modified. Phase 1B files were committed locally at user instruction (`f40fdd5`); Phase 1B.1 audit corrections are uncommitted; nothing pushed by the agent.

## Deliverables created (new files only, under `docs/research/` and `data/research/`)

| File | Content |
|---|---|
| `docs/research/D1_STATEMENT_BASIS_INVESTIGATION.md` | D-1 evidence, method, year-by-year discriminating table, discrepancy explanations |
| `docs/research/D6_SHARE_COUNT_INVESTIGATION.md` | Both share-count reductions reconciled to official filings |
| `data/research/national_aluminium_basis_comparison.csv` | 140-row comparison: workbook vs Screener SA/CO vs audited AR SA/CO, with diffs, verdicts, AR page citations |
| `docs/research/PHASE1B_INVESTIGATION_SUMMARY.md` | This summary |

## Findings

**D-1 (statement basis): proposed `VERIFIED_STANDALONE` — confirmed by independent Phase 1B.1 audit.** Of 140 item-years compared, 47 discriminate between bases and **all 47 match standalone**; 0 match consolidated; 93 are identical on both bases (independent recomputation: zero flips). 27 of the 47 are discriminated by the audited annual-report pair itself; 20 rest on Screener discrimination only (disclosed limitation). FY2017 consolidated (JV −₹0.81cr; PBT 963.91 vs standalone/workbook 964.72) was extracted by the audit, closing the earlier gap. Workbook PBT/PAT never include the consolidated-only JV line. Discrepancies: exceptional folding, excise, and FY2022 restatement verified; FY2022 Other Income (Δ₹33.33cr untraced) and FY2022 Sales downgraded to *explained but partially verified* — see audit §4 register and D-1 doc §4/§7.

**D-6 (share-count reductions): both proposed `VERIFIED_BUYBACK`.**
- FY2019 −67,311,386: NALCO completion-of-extinguishment letter to BSE/NSE dated 10 Dec 2018 (Regulation 11) + NSDL confirmation + audited AR2018-19 Note 17.1 reconciliation. Exact.
- FY2021 −28,985,711: NALCO extinguishment letter 18 Mar 2021 (Reg. 11; tendering 25 Feb–10 Mar 2021; NSDL Annexure-A) with pre/post reconciliation (186,56,17,498 → 183,66,31,787). Exact. Corrected post-buyback capital: **₹9,183,158,935 (₹918.32cr)** — Phase 1B transcription `₹91,83,15,935` dropped a digit; filing itself uses nonstandard grouping `91,83,158,935` with correct digits.
No reduction was classified as a buyback without documentary evidence; none is applied to project data. Audit also corrected workbook rows: Equity Share Capital row **57** (not 64), face value row **72** (not 71); shares row 70 verified.

## Source register (accessed 2026-12-23)

- Workbook (unmodified): `uploads/Natl. Aluminium.xlsx`; values via `data/extracted/NATIONAL_ALUMINIUM_annual.csv`.
- Screener standalone: https://www.screener.in/company/NATIONALUM/ · consolidated: https://www.screener.in/company/NATIONALUM/consolidated/
- NALCO annual reports (official, nalcoindia.com/wp-content/uploads): 36th 2016-17, 38th 2018-19, 39th 2019-20, 40th 2020-21, 41st 2021-22, 42nd 2022-23, 43rd 2023-24, 44th 2024-25, 45th 2025-26 (`/2026/08/45th-Annual-Report-2025-26.pdf`).
- Extinguishment filings: `…/2018/12/LETTERDTD10122018.pdf` (FY2019), `…/2021/03/Extinguishment-of-Shares.pdf` (FY2021).

## Integrity verification

Pre-research SHA-256 vs post-research (must be identical):

| File | SHA-256 |
|---|---|
| `uploads/Natl. Aluminium.xlsx` | `2691ce5ccc4c7d0885a388c78c6d9e623dda8cf96760512933c7b748ea538922` |
| `data/extracted/NATIONAL_ALUMINIUM_annual.csv` | `58f30cac87b2f1ef1c497ecec6e07dae947efd80c702f09e9586cae3226f7b03` |
| `data/extracted/NATIONAL_ALUMINIUM_quarterly.csv` | `782b772ca4dda2714153a0fc38b82dd46f587c0bf3a090c4d4753392d9db8fe3` |
| `docs/DECISION_LOG.md` | `8c271375b82cd0d776d3c00fba58b1dc4fbce240cdbaa40f9cda42961a71d525` |
| `docs/PHASE1_WORKBOOK_INSPECTION.md` | `33282cd062d5911ba89c0d2884ad50be50841ec275bc4fdc2bca905ac22b177d` |
| `README.md` | `d2e1a1f5d6ddfef08b533e4cb9deae3dd19e739a5452035cd6243d7ce8c38478` |

(Values above are the recorded pre-research hashes; final re-verification is reported in the closing chat message. Temporary build scripts used during research were removed; PDFs were worked on in `/tmp`, outside the project.)

## Proposed (NOT applied) decision-log updates

- D-1: `UNVERIFIED` → `VERIFIED_STANDALONE`, citing this investigation; unknown-basis handling in the importer becomes a Phase-2 design point (this workbook is standalone; future downloads must still record basis explicitly where known).
- D-6: record both reductions as `VERIFIED_BUYBACK` with filing citations.
- Phase 2 gate: now depends solely on (a) user approval of the above and (b) explicit user authorisation of Phase 2.

## Gate statement

**Phase 2 has not begun and must not begin** until D-1 is formally resolved by user-approved decision-log update **and** the user explicitly authorises Phase 2. D-6 does not bypass this gate. Git state: Phase 1B committed locally at `f40fdd5` ("docs: Phase 1B D-1/D-6 evidence investigation for National Aluminium", parent `83026a6`, exactly 4 files); Phase 1B.1 audit files/corrections uncommitted, nothing staged or pushed by the audit. Exact proposed Decision Log text: `PHASE1B1_PROPOSED_DECISION_UPDATES.md` (not applied).
