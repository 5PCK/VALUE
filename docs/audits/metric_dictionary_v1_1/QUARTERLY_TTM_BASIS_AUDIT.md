# Quarterly & TTM Basis Audit — National Aluminium Workbook

**Date:** 2026-12-23 · **Scope:** evidence-only investigation of the quarterly block (Jun-2024–Sep-2026, 10 quarters) and TTM construction in MD-VALUE v1.1 §§3.5a/3.7/14.7. No quarterly basis verification is fabricated; insufficiencies are stated exactly.

## 1. Questions and short answers

| # | Question | Answer |
|---|---|---|
| 1 | Is quarterly standalone/consolidated basis independently established? | **No — UNRESOLVED.** No quarterly item has ever been compared to Screener-SA/CO quarterly representations or audited quarterly results. Phase 1B compared **annual** values only (its stated source is `NATIONAL_ALUMINIUM_annual.csv`, 140 annual item-years). |
| 2 | Do quarterly figures reconcile with annual statements where comparable? | **Yes, internally, exactly.** For FY2025 (quarters Jun-24…Mar-25) and FY2026 (Jun-25…Mar-26), Σquarters = annual for Sales, PBT and PAT to 0.00 (verified cold). This proves the quarterly and annual blocks are the *same dataset cut two ways* — it does **not** prove which statement basis either block represents. |
| 3 | Are the 10 quarters sufficient for each proposed calculation? | See §4 table. |
| 4 | Are TTM values built from the correct 4 consecutive quarters? | **Yes.** TTM ending Sep-26 = Dec-25+Mar-26+Jun-26+Sep-26 (stored rows 42–50); dictionary §3.5a forbids P&L col L / cached dependence. Workbook XML confirms P&L L = `SUM(Quarters!H:K)` and Quarters sheet = Data Sheet rows 41–50 — equivalent sums, correctly not relied on. |
| 5 | Do TTM comparisons need 8 quarters? | **Yes** (TTM_t vs TTM_{t−12m} = 8 distinct quarters). Available: 10 ⇒ exactly **one** such comparison exists (TTM ending Sep-26 vs TTM ending Sep-25, needing Dec-24…Sep-26). |
| 6 | Overlap/double-counting risk? | Present if mishandled: the 4 quarters of FY2026 are *inside* both annual FY2026 and TTM-ending-Mar-26/Sep-26 windows. v1.1 §3.2/§3.5a concept-purity rules correctly prohibit mixing; an importer must key results by (period, concept) — never sum annual+quarterly or average annual CE with quarterly flows. |
| 7 | Is quarterly cash-flow data available? | **No.** Quarterly block rows 40–50 are P&L-only (Report Date, Sales, Expenses, OI, Dep, Int, PBT, Tax, NP, OP — verified in XML). No quarterly OCF, balance sheet, or capex exists ⇒ quarterly conversion, quarterly/TTM ROCE/ROE/leverage are not computable from this file at any basis. |
| 8 | Computable but economically misleading metrics? | Quarterly EBIT (flow) is computable but must not be annualised/averaged without an approved rule; TTM-vs-prior-TTM PAT growth over a window containing the FY2025–26 surge is arithmetically fine but single-window (n=1 comparison) — present with window labels, per §3.5a. Quarterly YoY for single quarters is volatile by construction; v1.1 keeps it "defined, not approved for MVP" — endorsed. |

## 2. Evidence that exists

- **Internal identities:** V6 exact 10/10 quarters × 3 identities (Sales−Expenses=OP; OP+OI−Dep−Int=PBT; PBT−Tax=NP), diff 0.00.
- **Annual tie-out:** Σ4 quarters = annual FY25 & FY26 for Sales/PBT/PAT, diff 0.00 (cold-verified).
- **Workbook structure:** no basis string anywhere in the file (all 93 shared strings searched — zero hits for standalone/consolidated). Basis was never recorded at download.
- **Phase 1B scope proof:** D-1 investigation's dataset is the *annual* CSV; its 47 discriminating cells are annual item-years. Nothing quarterly was compared to anything external.

## 3. Evidence that is missing (exactly what U12 needs)

1. A discriminating comparison repeated on **quarterly** fields (Sales r42, PBT r47, Net profit r49, Operating Profit r50, Depreciation r45, Interest r46, Other Income r44) against (a) Screener SA vs CO **quarterly** representations and/or (b) NALCO's audited quarterly results published with stock exchanges (standalone and consolidated results are filed separately under SEBI LODR — the SA quarterly result would discriminate directly).
2. Per-quarter check of the consolidated-only JV-share line's absence/presence (the structural discriminator in the annual evidence).
3. Confirmation that quarterly columns were exported from the same Screener toggle/session as the annual block (currently unrecorded).

Until (1)–(2) exist, quarterly = `statement_basis=UNKNOWN`, `basis_verification_status=UNVERIFIED`, and TTM inherits it — exactly as v1.1 §3.7 records. **This audit does not upgrade it.**

## 4. Sufficiency of 10 quarters per proposed calculation

| Calculation (v1.1) | Quarters needed | Available | Verdict |
|---|---|---|---|
| Quarterly YoY growth (§4.D defined, not MVP) | 5 (first value Q5) | 10 ⇒ 6 values | Computable (basis UNVERIFIED) |
| TTM flow (any end date) | 4 consecutive | 10 ⇒ 7 TTMs (ending Mar-25…Sep-26) | Computable (basis UNVERIFIED) |
| TTM-vs-prior-TTM growth | 8 | 10 ⇒ 1 comparison (Sep-26 vs Sep-25) | Computable, single window |
| Quarterly/TTM EBIT (flow) | 1 / 4 | yes | Computable (basis UNVERIFIED) |
| Quarterly ROCE/ROE/leverage | quarterly stocks | **none exist** | Not computable (U1) |
| Quarterly/TTM conversion | quarterly OCF | **does not exist** | Not computable (U3/U14) |
| TTM ROCE/ROE | TTM EBIT + TTM-end stocks | stocks missing | Not computable (U14) |

## 5. Findings

- **Q-1 (evidence):** Quarterly basis conclusion in v1.1 is correct and honestly labelled. The annual→quarterly tie-outs prove internal consistency only; they must never be cited as basis evidence (a consolidated-consistent export would tie out identically).
- **Q-2 (specification):** §3.5a is implementable as written (exact rows, 4-consecutive rule, end-date labels, 8-quarter comparison windows, no cached/presentation dependence). One strengthening worth a future revision: state explicitly that overlapping TTM windows share quarters and must not be summed/averaged together.
- **Q-3 (risk):** The single available TTM-vs-prior-TTM comparison (Sep-26 vs Sep-25: Sales +13.51%, PAT +16.20% — cold-computed for reference, **not** printed in v1.1) rests on 8 quarters all UNVERIFIED-basis. Any Phase 3 display of quarterly/TTM growth must carry the §3.7 status fields and `BASIS_UNVERIFIED` reason (dictionary §11 already requires this).
- **Q-4 (no double-count in v1.1 itself):** all §14.7 examples keep concepts separate (single quarter ≠ TTM ≠ annual, shown with distinct values). PASS.

**User approval required:** PDA-3 (scope the U12 quarterly-basis investigation) before any quarterly/TTM output is treated as basis-known. The investigation itself is research, not implementation.
