# Metric Dictionary — VALUE (NSE Value Investing Analysis System)

**Phase:** 2 (design only) · **Date:** 2026-12-23
**Status:** Specification for a future calculation engine. This document defines *what* must be calculated and *how results must behave*. It contains **no application code, no importer, no database/schema, and no approved financial thresholds**.
**Workbook used for mappings/examples:** `uploads/Natl. Aluminium.xlsx` — NATIONAL ALUMINIUM COMPANY LTD (Screener export, Data Sheet version 2.1), annual FY2017–FY2026 + quarterly Jun-2024–Sep-2026. Extracted values: `data/extracted/NATIONAL_ALUMINIUM_annual.csv`, `…_quarterly.csv`.

> Reading guide: **Verified fact** = read from the workbook/inspection. **Approved decision** = Decision Log D-1…D-8. **Derived value** = computed by a stated formula from stored inputs. **Assumption** = none added silently; any open item is marked **UNRESOLVED**. A beginner can read §§1–3 and §14 for the essence; a developer needs §§4–13 for exact behaviour.

---

## 1. Purpose and scope

### 1.1 Purpose
To define, before any implementation, the six MVP metrics exactly enough that a future developer implements them **without guessing**: formula, inputs and their workbook sources, period rules, edge-case behaviour, validation, worked examples on real National Aluminium values, and limitations.

### 1.2 In scope — exactly six metrics
1. Revenue growth
2. Profit growth (total PAT growth — see §5)
3. Return on Capital Employed (ROCE)
4. Return on Equity (ROE)
5. Borrowings-to-equity (single-line)
6. Operating cash flow (OCF), including supporting cash-conversion calculations

Supporting input: **Depreciation** (§6.3). **Capital expenditure is unavailable** for this workbook (§9.4, §12) — no capex metric is defined and none may be fabricated from Net Block/CWIP movements or Investing cash flow.

### 1.3 Out of scope
Valuation, DCF, intrinsic value, margin of safety, moat/management scoring, investment recommendations, per-share metrics (EPS etc. — excluded this phase per §3/D-6), thresholds (§13), importer/database/UI (Phase 3+, not authorised by this document).

### 1.4 What this document is not
It does not modify any approved decision, restate the Decision Log in full, or approve any threshold. Where this dictionary and `docs/DECISION_LOG.md` appear to differ, the Decision Log prevails and the discrepancy must be reported, not resolved silently.

---
## 2. Authority and approved decisions

| Source | Role in this dictionary |
|---|---|
| `docs/DECISION_LOG.md` | **Authority for financial definitions** (D-1…D-8) |
| `docs/PHASE1_WORKBOOK_INSPECTION.md` (§§1–21) | **Authority for source mappings**, row references, reconciliations |
| `docs/research/*` (Phase 1B/1B.1/1B.2 record) | Evidence for D-1 basis and D-6 buyback classifications |
| Extracted CSVs | Values used in §14 examples (verified cell-for-cell against the Data Sheet) |

### 2.1 Decisions incorporated (in substance, not re-litigated)
- **D-1 — Basis:** National Aluminium workbook (FY2017–FY2026 annual) is **`VERIFIED_STANDALONE`**. Scoped to *this workbook only*; never generalised. General policy unchanged: consolidated preferred, standalone explicit alternative, never auto-fallback, never mix bases, record basis per dataset, unknown basis stays explicitly `UNVERIFIED`.
- **D-2 — Capital employed:** Original `Total Assets − Current Liabilities` = **INSUFFICIENT DATA** for this workbook (no current-liabilities field; `Other Liabilities` r60 must not be relabelled). Alternative `Equity + Reserves + Borrowings` allowed **only** under its exact separately-named label.
- **D-3 — EBIT:** Application EBIT **excludes** Other Income: `Derived Operating Profit − Depreciation − Interest`. Screener's `PBT + Interest` is comparison-only.
- **D-4 — Debt label:** Exactly **"Borrowings-to-equity (single-line)"**; `Borrowings` unverified as total interest-bearing debt; no ST/LT split.
- **D-5 — ROE:** `Total PAT ÷ Average total equity`, with non-equivalence-to-owner-attributable-ROE disclosure; FY2017 average ROE = **INSUFFICIENT DATA** (no closing-equity substitution).
- **D-6 — Share count:** FY2019 and FY2021 reductions are **`VERIFIED_BUYBACK`** (see §2.2). No per-share calculations in this phase.
- **D-7 — Units:** ₹ crore is this workbook's working unit (verified by `shares × face value = share capital`, 10/10 years); **unit validation at import for every future workbook**; never assume ₹ crore universally.
- **D-8 — Periods:** FY2026 annual, Sep-2026 quarterly, and Trailing TTM are **three distinct concepts**; never mix.

### 2.2 D-6 reconciliations (recorded for traceability; not used in any formula here)
- FY2019: 1,932,928,884 − 67,311,386 = 1,865,617,498 (letter 10 Dec 2018, Reg. 11; NSDL; AR2018-19 Note 17.1)
- FY2021: 1,865,617,498 − 28,985,711 = 1,836,631,787 (letter 18 Mar 2021, Reg. 11; NSDL Annexure-A; corrected capital ₹9,183,158,935)

---
## 3. Shared data and period conventions

### 3.1 Workbook structure (verified fact)
The only stored values are on the **Data Sheet**; the four presentation sheets (`Profit & Loss`, `Quarters`, `Balance Sheet`, `Cash Flow`) contain formulas only (cached values blank in this file). A future importer must read the Data Sheet by **heading blocks and field labels**, never by hard-coded row numbers alone (inspection §2). Column A = field label; each subsequent column = one period, oldest first.

### 3.2 Reporting periods — three distinct concepts (D-8)
| Concept | National Aluminium instance | Nature |
|---|---|---|
| **Annual** | FY2017…FY2026, year-ends 31 Mar (Data Sheet rows 15–31, 55–72, 80–93) | Full-year flows + year-end stocks |
| **Quarter** | 30 Jun 2024 … 30 Sep 2026, 10 quarters (rows 40–50) | Single-quarter flows; **no balance-sheet block** |
| **Trailing TTM** | P&L sheet column L = `SUM(Quarters!H:K)` = Dec-2025 + Mar-2026 + Jun-2026 + Sep-2026 quarters | Sum of 4 quarters ending 30 Sep 2026 |

Rules: (i) an annual flow must never be compared directly with a single quarter or a TTM flow; (ii) TTM growth/ratios are only defined against a **prior TTM** (the 4 quarters ending one year earlier) or another explicitly defined comparable-period calculation; (iii) balance-sheet-based metrics (ROCE-average, ROE-average, Borrowings-to-equity) are **annual only** for this workbook because no quarterly balance sheet exists; (iv) every result must carry its period concept (§11).

### 3.3 Period flows vs point-in-time stocks
- **Period flows** (accrued over the period): Sales, Net profit, Depreciation, Interest, Other Income, Operating Profit (derived), Cash from Operating Activity.
- **Point-in-time stocks** (at period-end date): Equity Share Capital, Reserves, Borrowings, and every sum of them (Total Equity, Capital Employed).
- Growth/conversion formulas use flows; average-denominator formulas (§6, §7) use opening+closing stocks. A stock must never be divided into a flow of a *different* period concept without an approved definition.

### 3.4 Opening balances
Average-based metrics need the **prior year-end closing stock** as opening. FY2017 has no FY2016 closing in this file ⇒ FY2017 average-ROE and average-ROCE are **INSUFFICIENT DATA** (never substitute closing-only and label it "average"). The future engine must treat a missing opening balance as missing data, not zero.

### 3.5 Missing data, gaps, restatements
- Missing input ⇒ metric = **INSUFFICIENT DATA** for that period. Missing is **never** silently converted to 0, in inputs or in intermediate sums.
- A gap (non-adjacent prior period) breaks YoY growth for the year after the gap (no growth % across a gap; absolute change may still be shown only if explicitly labelled cross-gap — default: suppress).
- If a later workbook restates a prior year, calculations use the **latest restated values consistently within a dataset** and the restatement must be traceable (§11); bases/periods must never be mixed to "fill" a gap.

### 3.6 Units (D-7)
Working unit for this workbook: **₹ crore** for all monetary inputs/outputs; share counts absolute; ratios unitless; growth/return outputs in %. Percentage-point vs percent must be distinguished in display (not specified numerically here — Phase 3 display decision, recorded §12).

### 3.7 Statement basis (D-1)
Every dataset records its own `basis` ∈ {`STANDALONE`, `CONSOLIDATED`, `UNVERIFIED`}. This workbook: `VERIFIED_STANDALONE` (FY2017–FY2026 annual). Metrics computed on `UNVERIFIED` data may be calculated but must carry the unverified status visibly and must make no basis-specific claim (Decision Log D-1 design requirement).

### 3.8 Validation-status vocabulary (used throughout)
`VALID` · `VALID_WITH_WARNING` (usable, limitation shown) · `INSUFFICIENT_DATA` (input/opening missing) · `NOT_MEANINGFUL` (arithmetically computable, economically misleading — e.g. growth from a zero/negative base; underlying values still shown) · `UNDEFINED` (division by zero). The future engine must distinguish these; none may collapse into a numeric 0.

---
## 4. Revenue growth

### A. Definition and purpose
- **Exact name:** Revenue growth.
- **Measures:** year-on-year percentage change in annual Sales (revenue). Companion figures: absolute change (₹ crore) and multi-year CAGR under the endpoint rules below.
- **Why examined:** top-line trajectory/scale direction for a value-investing review.
- **Does not measure:** profitability, cash generation, volume vs price split, or organic vs acquired growth (none separable in this workbook).
- **Examine alongside:** profit growth (§5), ROCE (§6), OCF (§9). Never confuse Sales with Operating Profit or Other Income.

### B. Formula
- **Approved (annual YoY):** `Revenue Growth_t (%) = ((Sales_t − Sales_{t−1}) / Sales_{t−1}) × 100`, where both Sales are annual flows for **adjacent** financial years, same dataset/basis/unit.
- **CAGR (supporting, annual endpoints only):** `CAGR (%) = ((Sales_end / Sales_start)^(1/n) − 1) × 100`, where `n` = number of year intervals between the two year-ends (e.g. FY2017→FY2026 ⇒ n = 9). **Only when start > 0 and end > 0.** With a zero/negative endpoint the root/ratio is undefined or economically meaningless (negative base flips sign meaning; zero base divides by zero) ⇒ suppress CAGR, show absolute change + endpoint labels instead.
- Units: inputs ₹ crore; output %. Uses period flows; no opening stock required. Annual is the approved concept; quarterly YoY (same quarter prior year) and TTM-vs-prior-TTM are defined in §D but **not** part of the annual MVP display unless separately approved.

### C. Required raw inputs
| Conceptual name | Exact source label | Sheet / row | Unit | Stored/Derived | Mandatory | Available (NALCO)? | Limitations |
|---|---|---|---|---|---|---|---|
| Sales (annual) | `Sales` | Data Sheet r17 (annual P&L block) | ₹ cr | Stored | Yes (current + prior) | ✅ all 10 yrs | FY2022 presentation-dependent (D-1 caveat); pre-GST years net of excise in workbook/Screener presentation |
| Sales (quarterly) | `Sales` | Data Sheet r42 (quarterly block) | ₹ cr | Stored | Only for quarterly variant | ✅ Jun-24–Sep-26 | No annual comparability without summing 4 quarters |

### D. Period requirements
- **Annual:** adjacent March year-ends; minimum 2 years for one YoY value; CAGR needs ≥2 positive endpoints + stated n.
- **Quarterly (defined, optional):** same quarter one year earlier (4 quarters back); requires 5+ quarters for first value.
- **TTM:** TTM_t vs TTM_{t−12m}; requires 8 quarters of flow data. Never TTM vs single quarter, never TTM vs annual.
- Missing prior year / non-adjacent gap ⇒ that YoY = INSUFFICIENT_DATA (gap rule §3.5).

### E. Edge cases
| Case (prior → current) | Behaviour |
|---|---|
| Positive → positive | Ordinary %, VALID |
| Zero → positive | % UNDEFINED (÷0); show absolute change + label "turnaround from zero base" |
| Negative → positive | % NOT_MEANINGFUL (sign-flip base); show absolute change + "negative-to-positive turnaround" label |
| Positive → negative / zero | % computable if prior > 0 (e.g. −150% to negative) — show % **and** absolute change, label deterioration |
| Negative → negative | % NOT_MEANINGFUL (a "fall" in losses can print as positive %); show absolute change + loss-change label |
| Very small positive prior | % arithmetically valid but flagged `VALID_WITH_WARNING`; absolute change always alongside. **No numeric tiny-base threshold is set in Phase 2** (§13) |
| Missing prior | INSUFFICIENT_DATA |

### F. Validation requirements
Sources same dataset/basis/unit; periods adjacent & both annual (or both same-concept quarterly/TTM); Sales ≥ 0 expected — a negative Sales value ⇒ VALID_WITH_WARNING + data-quality flag (do not auto-correct); CAGR only pos→pos with n = actual year-interval count.

### G. Example calculation (actual values, §14.1)
FY2022: ((14,214.58 − 8,955.79)/8,955.79)×100 = **+58.72%**, absolute +₹5,258.79 cr. FY2020: −26.33% (real cyclical drop, not error). CAGR FY2017→FY2026 = **+10.04%/yr** over n = 9.

### H. Known limitations
- *Workbook:* FY2022 Sales presentation-dependent (D-1); excise presentation pre-GST.
- *Formula:* % growth from small bases exaggerates; CAGR hides path volatility (FY2020 collapse inside the window).
- *Interpretation:* revenue ≠ profit/cash; price/volume and inorganic effects inseparable here.
- *Importer:* must preserve annual/quarterly/TTM distinction and adjacency (§§3.2, 3.5).

---

## 5. Profit growth

### A. Definition and purpose
- **Exact name:** Profit growth — **labelled "total PAT growth"** in every output (D-5 limitation applies to the numerator concept).
- **Measures:** YoY % change in total Net profit (PAT), plus absolute PAT change.
- **Why examined:** bottom-line trajectory of the whole enterprise.
- **Does not measure:** profit attributable to owners (no attributable-PAT/NCI split exists), margin quality, or cash conversion (see §9).
- **Examine alongside:** revenue growth (§4) for operating leverage, ROE (§7) for equity return, cash conversion (§9.3) for cash backing. **Never label this owner-attributable profit growth.**

### B. Formula
- **Approved:** `Total PAT Growth_t (%) = ((PAT_t − PAT_{t−1}) / PAT_{t−1}) × 100`; adjacent annual PAT flows, same basis/unit. Absolute change `PAT_t − PAT_{t−1}` (₹ cr) is a **mandatory companion display**, never optional.
- CAGR: same endpoint/non-negativity rules as §4.B applied to PAT.
- Annual flow; no opening stock. Quarterly/TTM variants defined as in §4.D (flow concepts only).

### C. Required raw inputs
| Conceptual name | Exact source label | Sheet / row | Unit | Stored/Derived | Mandatory | Available? | Limitations |
|---|---|---|---|---|---|---|---|
| Total PAT (annual) | `Net profit` | Data Sheet r30 | ₹ cr | Stored | Yes (current + prior) | ✅ all 10 yrs | **Total PAT only** — no owners/NCI split; label accordingly |
| Total PAT (quarterly) | `Net profit` | Data Sheet r49 | ₹ cr | Stored | Quarterly variant only | ✅ | Same total-PAT limitation |

### D. Period requirements
Identical structure to §4.D (adjacent years; quarterly = same quarter prior year; TTM vs prior TTM; gaps suppress %).

### E. Edge cases
| Case | Behaviour |
|---|---|
| Profit → profit | Ordinary %; if prior profit is **tiny**, % flagged VALID_WITH_WARNING, absolute change mandatory alongside |
| Loss → profit | % NOT_MEANINGFUL; label "turnaround (loss to profit)", show absolute change |
| Profit → loss | If prior > 0, % computable (≤ −100% possible when crossing zero); show % + absolute + "deterioration to loss" label |
| Loss → loss | % NOT_MEANINGFUL; show absolute change ("loss narrowed/widened by ₹… cr") |
| Zero prior | % UNDEFINED; absolute change + from-zero label |
| Negative current, positive prior (etc.) | As above — never report a bare % without the absolute change and sign-context label |

**FY2021 teaching case (mandatory warning pattern):** PAT ₹138.23 cr (FY2020) → ₹1,299.53 cr (FY2021) = **+840.12%**, absolute **+₹1,161.30 cr**. The % is arithmetically correct and economically distorted by the tiny FY2020 base. Display must emphasise the absolute change. **No numeric tiny-base threshold is defined in Phase 2** (§13) — the flag rule itself is a future approved rulebook item.

### F. Validation requirements
As §4.F, plus: label must read total-PAT growth; reconciliation `PBT − Tax = Net profit` is a source-data check (§10) — failure ⇒ VALID_WITH_WARNING/INSUFFICIENT_DATA per §10 rules, never silent repair.

### G. Example calculation (§14.2)
FY2021: +840.12% with +₹1,161.30 cr absolute (tiny-base warning). FY2020: −92.02% (−₹1,594.17 cr). PAT CAGR FY2017→FY2026 (both positive): +27.17%/yr, n = 9 — with path caveat (FY2020 near-zero inside window).

### H. Known limitations
- *Workbook:* total PAT only; no attributable split; exceptional items not broken out (single `Other Income` r25; `Other Expenses` r24 even negative in FY2021) — growth includes non-recurring effects inseparably.
- *Formula:* % explodes near zero base; sign-crossing % misleading.
- *Interpretation:* PAT growth ≠ owner earnings growth ≠ cash growth.
- *Importer:* must carry the total-PAT label into every derived output (ROE §7, conversion §9).

---
## 6. Return on Capital Employed (ROCE)

### A. Definition and purpose
- **Exact names (both must appear wherever shown):** application result labelled **"ROCE (Capital employed (Equity+Reserves+Borrowings basis), EBIT excl. Other Income)"** — shortened display label defined in §B; Screener variant labelled comparison-only.
- **Measures:** operating return (EBIT excluding non-operating Other Income) per rupee of average capital employed.
- **Why examined:** how productively the capital base generates operating profit, before financing/tax effects in the numerator.
- **Does not measure:** conventional ROCE on `Total Assets − Current Liabilities` (insufficient data here, D-2); return to shareholders (see ROE §7); cash return (see §9).
- **Examine alongside:** ROE (§7), Borrowings-to-equity (§8), OCF (§9). A gap between application ROCE and Screener ROCE is expected and explained by the EBIT treatment — never "fixed" to force agreement.

### B. Formula
- **Approved application EBIT (D-3):** `EBIT = Derived Operating Profit − Depreciation − Interest` (Other Income **excluded**).
- **Approved capital employed (alternative basis only, D-2):** `Capital Employed (Equity+Reserves+Borrowings basis) = Equity Share Capital + Reserves + Borrowings` (year-end stocks).
- **Average:** `Average Capital Employed = (Opening CE + Closing CE) / 2`.
- **Approved application ROCE:** `ROCE (%) = EBIT / Average Capital Employed × 100`.
  - *Display label (exact):* `ROCE (Equity+Reserves+Borrowings basis)` with the D-2/D-3 disclosures attached wherever displayed. It must be visually distinguishable from the original `Total Assets − Current Liabilities` definition.
- **Original definition:** `Capital Employed = Total Assets − Current Liabilities` ⇒ **INSUFFICIENT DATA** for this workbook (no CL field). Never substitute `Other Liabilities` (r60) for CL.
- **Comparison-only variant:** Screener EBIT `= PBT + Interest` (includes Other Income) over the same average CE ⇒ Screener-displayed ROCE. Record/display separately, labelled comparison-only (D-3). The application formula must never be changed to match Screener.
- Units: EBIT ₹ cr (flow); CE ₹ cr (stock); ROCE %. **Annual only** for this workbook (no quarterly balance sheet). Opening CE required ⇒ **FY2017 = INSUFFICIENT DATA**.

### C. Required raw inputs
| Conceptual name | Exact source label | Sheet / row | Unit | Stored/Derived | Mandatory | Available? | Limitations |
|---|---|---|---|---|---|---|---|
| Derived Operating Profit | — (derived, see §6 derivation note) | P&L sheet formula; verified §10 | ₹ cr | **Derived** | Yes | ✅ derivable, 10/10 yrs | Not a Data Sheet row annually (quarterly r50 *is* stored — different concept, annual derivation applies) |
| Depreciation | `Depreciation` | Data Sheet r26 | ₹ cr | Stored | Yes | ✅ | Supporting input; P&L charge |
| Interest | `Interest` | Data Sheet r27 | ₹ cr | Stored | Yes | ✅ | Used in both EBIT variants |
| Other Income | `Other Income` | Data Sheet r25 | ₹ cr | Stored | Only for comparison variant + reconciliation | ✅ | Single line, no exceptional split; FY2022 unexplained Δ (D-1) |
| Profit before tax | `Profit before tax` | Data Sheet r28 | ₹ cr | Stored | Comparison variant + reconciliation | ✅ | — |
| Equity Share Capital | `Equity Share Capital` | Data Sheet r57 | ₹ cr | Stored (stock) | Yes (open + close) | ✅ | — |
| Reserves | `Reserves` | Data Sheet r58 | ₹ cr | Stored (stock) | Yes (open + close) | ✅ | — |
| Borrowings | `Borrowings` | Data Sheet r59 | ₹ cr | Stored (stock) | Yes (open + close) | ✅ | Single-line, composition unverified (D-4) — part of alternative CE by D-2 approval |

**Operating Profit derivation (verified fact, inspection §10–§11):**
`Operating Profit = Sales − (Raw Material Cost − Change in Inventory + Power and Fuel + Other Mfr. Exp + Employee Cost + Selling and admin + Other Expenses)`, using Data Sheet rows 17–24 (`Sales` r17, `Raw Material Cost` r18, `Change in Inventory` r19, `Power and Fuel` r20, `Other Mfr. Exp` r21, `Employee Cost` r22, `Selling and admin` r23, `Other Expenses` r24). Reconciliation `Operating Profit + Other Income − Depreciation − Interest = PBT` holds exactly (0.00 diff) for all 10 years (§10). No row has been invented; if a future workbook lacks any component row, Operating Profit — and therefore application EBIT/ROCE — is INSUFFICIENT DATA for that dataset (UNRESOLVED mapping per dataset, §12).

**Screener ROCE recorded separately:** Balance Sheet sheet r24 formula `(PBT + Interest) × 2 / (opening CE + closing CE)`, CE as above; FY2017 blank (no prior year). The engine records this variant distinctly; it is never the application result.

### D. Period requirements
Annual only. Minimum: current EBIT flow + opening & closing CE stocks (⇒ first computable year is FY2018 here). Quarterly ROCE is **not defined** for this workbook (no quarterly CE stocks; quarterly Operating Profit r50 exists but averaging quarterly EBIT against annual CE would mix concepts — prohibited). TTM ROCE would require TTM EBIT (sum of 4 quarterly OpProfit−Dep−Int) ÷ average of two TTM-end CE stocks — **UNRESOLVED/not approved** in Phase 2 (§12); do not implement inventively.
### E. Edge cases
| Case | Behaviour |
|---|---|
| EBIT > 0, AvgCE > 0 | VALID % |
| EBIT < 0 (e.g. FY2020 −46.34) | Negative % shown as-is (operating loss signal); VALID_WITH_WARNING noting Other Income excluded |
| AvgCE = 0 | UNDEFINED; show EBIT + CE inputs |
| AvgCE < 0 (negative capital employed) | NOT_MEANINGFUL — suppress % headline, show inputs; a "return" on negative capital has no economic reading |
| Missing opening CE (FY2017) | INSUFFICIENT_DATA (both variants) |
| Missing any component (any year) | INSUFFICIENT_DATA for that year; never zero-fill |
| Extreme % (tiny AvgCE) | VALID_WITH_WARNING + inputs shown; no threshold in Phase 2 (§13) |

### F. Validation requirements
Operating-Profit→PBT reconciliation (§10) must pass or ROCE = VALID_WITH_WARNING/INSUFFICIENT_DATA per §10; CE components same basis/unit/adjacent year-ends; alternative-basis label + D-2/D-3 disclosures mandatory; comparison variant stored separately with its own label.

### G. Example calculation (§14.3)
FY2022: EBIT ₹3,690.78 cr ÷ AvgCE ₹11,679.27 cr = **31.60%**; Screener variant ₹3,978.00 cr ⇒ 34.06% (difference = Other Income ₹264.09 cr + Interest treatment per D-3). FY2020: **−0.45%** (negative application EBIT). FY2017: INSUFFICIENT_DATA.

### H. Known limitations
- *Workbook:* original CE definition insufficient-data; `Other Liabilities` undifferentiated (alternative CE = Total Assets − Other Liabilities exactly, which ≠ Total Assets − CL unless Other Liabilities were all current — false in general, inspection §18.3a).
- *Formula:* alternative CE may differ materially from conventional ROCE denominators; EBIT excl. OI diverges most in weak years (FY2020 sign flip vs PBT-based variant).
- *Interpretation:* not equivalent to conventional ROCE; do not benchmark against published ROCE computed on CL-based CE without disclosure.
- *Importer:* Operating Profit derivation must be re-verified per workbook (§10); label/disclosure carriage is mandatory.

---

## 7. Return on Equity (ROE)

### A. Definition and purpose
- **Exact name:** ROE — displayed with mandatory qualifier **"(total PAT / average total equity)"**.
- **Measures:** total PAT earned per rupee of average total equity (share capital + reserves).
- **Why examined:** shareholder-capital productivity at whole-enterprise level.
- **Does not measure:** owner-attributable ROE (no attributable PAT/equity or NCI fields exist — D-5). 
- **Examine alongside:** ROCE (§6) (leverage gap between the two is informative), Borrowings-to-equity (§8), profit growth (§5).

### B. Formula
- **Approved:** `Total Equity (year-end) = Equity Share Capital + Reserves`; `Average Total Equity = (Opening + Closing)/2`; `ROE (%) = Total PAT / Average Total Equity × 100`.
- Units: PAT ₹ cr (flow); equity ₹ cr (stock); %. **Annual only.** FY2017 = **INSUFFICIENT DATA** (no FY2016 opening). **Never substitute closing equity** and present it as average ROE (D-5). (Screener's year-end-equity variant, Balance Sheet r23, is a different formula — comparison only if recorded, never the application result.)
- Mandatory disclosures on every display: total-PAT/total-equity basis; not equivalent to owner-attributable ROE; missing attributable/NCI inputs.
### C. Required raw inputs
| Conceptual name | Exact source label | Sheet / row | Unit | Stored/Derived | Mandatory | Available? | Limitations |
|---|---|---|---|---|---|---|---|
| Total PAT | `Net profit` | Data Sheet r30 | ₹ cr | Stored (flow) | Yes | ✅ | Total, not attributable (D-5) |
| Equity Share Capital | `Equity Share Capital` | Data Sheet r57 | ₹ cr | Stored (stock) | Yes, open+close | ✅ | — |
| Reserves | `Reserves` | Data Sheet r58 | ₹ cr | Stored (stock) | Yes, open+close | ✅ | — |
| Total Equity | derived sum r57+r58 | — | ₹ cr | Derived | Yes | ✅ FY17–26 closing; FY16 opening ❌ | No NCI split available |

### D. Period requirements
Annual adjacent year-ends; minimum 2 year-ends ⇒ first value FY2018 here. No quarterly/TTM ROE defined (no quarterly equity stocks).

### E. Edge cases
| Case | Behaviour |
|---|---|
| PAT > 0, AvgEq > 0 | VALID % |
| PAT < 0 | Negative % shown (loss-making return); VALID_WITH_WARNING |
| PAT = 0 | 0.00% arithmetically — display inputs; do not confuse with missing (missing ⇒ INSUFFICIENT_DATA, distinct) |
| AvgEq = 0 | UNDEFINED |
| AvgEq < 0 | NOT_MEANINGFUL headline; show PAT + opening/closing equity |
| Tiny positive AvgEq | VALID_WITH_WARNING + inputs; no threshold (§13) |
| Missing opening (FY2017) | INSUFFICIENT_DATA |

### F. Validation requirements
Equity = r57+r58 both year-ends; adjacency; total-PAT/total-equity + non-equivalence disclosures mandatory; PBT−Tax reconciliation (§10) as source check.

### G. Example calculation (§14.4)
FY2022: ₹2,951.97 cr ÷ ₹11,617.67 cr = **25.41%**. FY2026: **29.15%**. FY2017: INSUFFICIENT_DATA.

### H. Known limitations
- *Workbook:* no attributable PAT/equity, no NCI — ratio is whole-enterprise, not owner return.
- *Formula:* average-stock denominator sensitive to year-end anomalies (single snapshot pair); buyback-era equity (D-6) is already reflected in r57 — no adjustment in this metric.
- *Interpretation:* not comparable to published owner-attributable ROE without disclosure.
- *Importer:* must never backfill FY2016 opening from another source/label silently.

---
## 8. Borrowings-to-equity (single-line)

### A. Definition and purpose
- **Exact approved label (only permitted label):** `Borrowings-to-equity (single-line)`.
- **Measures:** year-end single-line `Borrowings` relative to year-end total equity. A leverage *indicator* on this workbook's own definitions.
- **Why examined:** balance-sheet leverage snapshot alongside profitability.
- **Does not measure:** total interest-bearing debt-to-equity (composition unverified, D-4); net debt (no netting of `Cash & Bank` r69 is approved in this metric); maturity risk (no split exists).
- **Examine alongside:** ROCE/ROE (§§6–7), OCF (§9). **Never present as a fully verified conventional debt-to-equity ratio.**

### B. Formula
- **Approved:** `Borrowings-to-equity (single-line) = Borrowings / (Equity Share Capital + Reserves)` — both year-end stocks, same date/basis/unit.
- Units: ratio (×), unitless. **Point-in-time** (no averaging). Annual only here (no quarterly stocks).
- Mandatory disclosure on every display: *"The workbook's Borrowings field has not been verified as total interest-bearing debt; no short-term/long-term split is available."*
- Alternative formulas (total-liabilities/equity, net-debt/equity): **not approved** in Phase 2; do not silently include all liabilities as debt.

### C. Required raw inputs
| Conceptual name | Exact source label | Sheet / row | Unit | Stored/Derived | Mandatory | Available? | Limitations |
|---|---|---|---|---|---|---|---|
| Borrowings | `Borrowings` | Data Sheet r59 | ₹ cr | Stored (stock) | Yes | ✅ | Single line; composition unknown; ST/LT split ❌; may exclude debt-like items inside `Other Liabilities` r60 |
| Equity Share Capital | `Equity Share Capital` | Data Sheet r57 | ₹ cr | Stored (stock) | Yes | ✅ | — |
| Reserves | `Reserves` | Data Sheet r58 | ₹ cr | Stored (stock) | Yes | ✅ | — |
| Total Equity | derived r57+r58 | — | ₹ cr | Derived (stock) | Yes | ✅ | `Total` r61 is liabilities-side total, **not** equity — never use as denominator |

### D. Period requirements
Same year-end for numerator and denominator; annual. No opening balance needed. Missing year ⇒ INSUFFICIENT_DATA for that year.

### E. Edge cases
| Case | Behaviour |
|---|---|
| Equity > 0, Borrowings ≥ 0 | VALID ratio (NALCO: 0.0012–0.0101 — near-zero leverage on this line) |
| Equity = 0 | UNDEFINED |
| Equity < 0 | NOT_MEANINGFUL headline (sign-inverted); show both inputs + negative-equity warning |
| Borrowings < 0 | Data anomaly (negative debt stock impossible) ⇒ VALID_WITH_WARNING/INSUFFICIENT_DATA per §10; never ABS() it silently |
| Borrowings = 0, Equity > 0 | Ratio 0.0000 is a **real** zero (distinct from missing) — display inputs |
| Missing any input | INSUFFICIENT_DATA |
| Extreme ratio | Show inputs (tiny-equity effect); **no debt threshold approved** (§13) |

### F. Validation requirements
Balance-sheet identity `Equity+Reserves+Borrowings+Other Liabilities = Total (liabilities)` (§10) as source check; exact label + D-4 disclosure mandatory; cross-company comparability warning (reporting structures differ — §H).

### G. Example calculation (§14.5)
FY2026: ₹59.83 cr ÷ ₹21,862.76 cr = **0.0027×**. FY2025: **0.0101×** (peak of this window). FY2020: **0.0012×**.
### H. Known limitations
- *Workbook:* Borrowings composition unverified (Interest÷Borrowings ranged 3.6%–166.8% — inspection §18.5 — inconsistent with this line being all interest-bearing debt); year-end snapshot misses intra-year peaks; possible debt-like items inside `Other Liabilities` excluded by construction.
- *Formula:* single-line numerator structurally understates leverage vs total-debt definitions where they differ.
- *Interpretation:* **not comparable across companies** with different reporting structures/classifications without disclosure; near-zero here must not be read as "no obligations" (Other Liabilities is 18–31% of the balance sheet).
- *Importer:* must carry D-4 disclosure into every output; must not relabel `Other Liabilities` as debt.

---

## 9. Operating cash flow and cash conversion

### A. Definition and purpose
- **Exact names:** Operating cash flow (OCF) — a displayed flow series, not a ratio; supporting calculations: **annual cash conversion** and **multi-year cumulative cash conversion**.
- **Measures:** cash generated from operations in the period (OCF level/trend), and how closely accrual PAT is backed by operating cash (conversion).
- **Why examined:** earnings cash-backing and liquidity generation.
- **Does not measure:** free cash flow (requires capex — unavailable, §9.4); investing or financing flows (distinct lines, §B).
- **Examine alongside:** PAT growth (§5), ROCE (§6). Conversion is **supporting interpretation within this metric**, not a seventh MVP metric.

### B. Formula and line distinctions
- **OCF (approved source line):** `Cash from Operating Activity`, Data Sheet **r82** (annual CF block). Display annual values + trend. Negative OCF displays negative — never zeroed/floored.
- **Distinct lines (verified, must not be conflated):** `Cash from Investing Activity` r83; `Cash from Financing Activity` r84; `Net Cash Flow` r85 (= r82+r83+r84 exactly, §10).
- **Annual cash conversion:** `Cash Conversion = OCF / Net Profit (PAT)` — **only** when PAT > 0 **and** numerator/denominator are comparable (same basis/unit/period concept, annual-vs-annual). Output × (ratio).
- **Cumulative cash conversion:** `ΣOCF(selected years) / ΣPAT(same years)`. Always display: exact year list, year count, ΣOCF, ΣPAT, ratio, and whether ΣPAT > 0. If ΣPAT ≤ 0 ⇒ **no meaningful ratio displayed** — show the sums + limitation explanation only.
- **Free cash flow:** `OCF − Capex` is **NOT defined** here because capex is unavailable (§9.4). Do not substitute Investing cash flow (a net figure mixing capex, investments, interest/dividends etc.) for capex.
- Annual flow (OCF/PAT); quarterly OCF line **does not exist** in this workbook's quarterly block (rows 40–50 are P&L only) ⇒ quarterly conversion UNRESOLVED/not approved (§12); TTM conversion likewise not approved (needs TTM OCF source — §12).

### C. Required raw inputs
| Conceptual name | Exact source label | Sheet / row | Unit | Stored/Derived | Mandatory | Available? | Limitations |
|---|---|---|---|---|---|---|---|
| Operating cash flow | `Cash from Operating Activity` | Data Sheet r82 | ₹ cr | Stored (flow) | Yes | ✅ 10/10 yrs | No breakdown (tax paid, WC moves) in this export |
| Net profit (PAT) | `Net profit` | Data Sheet r30 | ₹ cr | Stored (flow) | Conversion only | ✅ | Total PAT (D-5 context) |
| Investing CF (context only) | `Cash from Investing Activity` | Data Sheet r83 | ₹ cr | Stored | No (display context) | ✅ | **Must not be relabelled capex** |
| Financing CF (context only) | `Cash from Financing Activity` | Data Sheet r84 | ₹ cr | Stored | No | ✅ | — |
| Capex | — none — | — | — | — | FCF only | ❌ **Unavailable** | No row exists; Net Block+CWIP movements unreliable (disposals/revaluations/depreciation) |
### D. Period requirements
Annual; conversion requires OCF and PAT of the **same** annual periods. Cumulative window must be contiguous stated years (gaps ⇒ window invalid unless explicitly redefined and labelled — default: contiguous only). Minimum 1 year for annual conversion display; cumulative needs the full stated window present.

### E. Edge cases
| Case | Behaviour |
|---|---|
| PAT > 0, OCF any sign | Ratio shown (negative OCF ⇒ negative ratio, e.g. FY2020 −2.522 — a warning signal, displayed not hidden) |
| PAT = 0 | Annual conversion UNDEFINED; show OCF + PAT |
| PAT < 0 | Annual conversion NOT_MEANINGFUL (negative denominator inverts meaning); show OCF, PAT, absolute gap — no headline ratio |
| ΣPAT > 0 (cumulative) | Ratio + both sums + window |
| ΣPAT = 0 or < 0 | **Sums only**, explicit "cumulative PAT denominator not positive — no meaningful conversion ratio" |
| Missing OCF or PAT year in window | Cumulative = INSUFFICIENT_DATA (never sum over missing-as-zero) |
| OCF = 0, PAT > 0 | Ratio 0.000 is real; display inputs |

### F. Validation requirements
CF identity `r82+r83+r84 = Net Cash Flow` (§10); comparability (same basis/unit/annual concept) gate before any division; window/sums display mandatory for cumulative.

### G. Example calculations (§14.6)
FY2026 annual conversion: 6,437.97 ÷ 5,815.76 = **1.107×**. FY2023: **0.588×**. FY2020: **−2.522×** (negative OCF, positive PAT — shown as warning). Cumulative FY2022–FY2026: ΣOCF ₹19,929.01 cr ÷ ΣPAT ₹17,696.84 cr = **1.126×** (both sums positive ⇒ meaningful). Cumulative FY2017–FY2026: **1.190×** (₹27,214.55 ÷ ₹22,877.94 cr).

### H. Known limitations
- *Workbook:* capex unavailable ⇒ no FCF; no OCF breakdown; no quarterly CF block.
- *Formula:* single-year conversion is volatile (working-capital timing); cumulative mitigates but hides path.
- *Interpretation:* conversion near/below 1× in a single year is not per se a quality verdict (no threshold, §13); PAT is total PAT.
- *Importer:* must refuse cross-concept division (e.g. annual OCF ÷ quarterly PAT).

---

## 10. Cross-metric validation requirements

### 10.1 Reconciliation checks (verified exact on this workbook, 10/10 years — inspection §11)
| # | Identity | Inputs | Failure consequence |
|---|---|---|---|
| V1 | Operating Profit + Other Income − Depreciation − Interest = PBT | Derived OpProfit (§6.C), r25, r26, r27, r28 | ROCE/EBIT year ⇒ VALID_WITH_WARNING if diff is display-rounding-scale; else INSUFFICIENT_DATA (derivation unreliable) — never silently adjust |
| V2 | PBT − Tax = Net profit | r28, r29, r30 | PAT-sourced metrics flagged VALID_WITH_WARNING; repeated/material failure ⇒ INSUFFICIENT_DATA |
| V3 | Equity + Reserves + Borrowings + Other Liabilities = Total (liabilities) **and** Net Block + CWIP + Investments + Other Assets = Total (assets); both Totals equal | r57–r61, r62–r66 | ROCE-CE / ROE / B-E years flagged; material failure ⇒ INSUFFICIENT_DATA |
| V4 | OCF + Investing CF + Financing CF = Net Cash Flow | r82–r85 | OCF year flagged VALID_WITH_WARNING; material failure ⇒ INSUFFICIENT_DATA |
| V5 | Shares (r70) × Face value (r72) = Equity Share Capital (r57) × 10⁷ (₹ cr) | r57, r70, r72 | Unit/basis integrity failure (D-7) ⇒ dataset-level VALID_WITH_WARNING; persistent failure blocks "verified unit" claim |
| V6 | Quarterly: Sales − Expenses = Operating Profit; OP + OI − Dep − Int = PBT; PBT − Tax = Net profit | r42–r50 | Quarterly variant flagged per same rules |

### 10.2 Consistency gates (any failure ⇒ result not shown as VALID)
Period adjacency & concept purity (§3.2); same dataset/basis/unit for all inputs in one calculation; opening-stock presence for averages (§3.4); denominator sign/zero rules per metric (§§4–9.E); mandatory labels/disclosures present (D-2 alternative-CE label, D-3 comparison-only marking, D-4 label+disclosure, D-5 total-PAT/non-equivalence disclosure, D-1 basis tag, D-7 unit tag).
### 10.3 Invalid vs usable-with-warning
- **Invalid (INSUFFICIENT_DATA / UNDEFINED / NOT_MEANINGFUL):** missing input or opening stock; division by zero; negative-denominator headline ratios; cross-concept mixing; failed material reconciliation (V1–V4 material); basis mixing.
- **Usable with warning (VALID_WITH_WARNING):** tiny-base % (§§4–5), negative EBIT/PAT/OCF signals, Screener-only D-1 cells inside source data (carried at dataset level, not per-metric), rounding-scale reconciliation diffs, negative Sales/Borrowings anomalies.
Warnings must travel with the result into every display (§11).

---

## 11. Source traceability requirements

Every future metric result must be traceable to **all** of the following (information requirement only — no database design in Phase 2):
workbook identity (company, file name) + workbook version/file hash where available · worksheet (`Data Sheet`) · source label(s) · source row/field · reporting period + period concept (annual/quarter/TTM) · statement basis (per-dataset, D-1) · unit (D-7) · raw input values as imported · transformation/derivation applied (e.g. Operating Profit derivation, averaging, summing) · **formula version** (this dictionary + Decision Log IDs D-2…D-5 as version anchors) · calculated value · validation status (§3.8) · warnings & limitations attached.

Rules: a result lacking any element is incomplete and must not present as VALID; derived Operating Profit must retain its component inputs in the trace; comparison-only Screener variants (§6) must be traceable **separately** from application results; restated inputs must trace to the restated source (§3.5).

---

## 12. Unresolved issues and limitations

| # | Item | Status / evidence required |
|---|---|---|
| U1 | Quarterly ROCE / ROE / Borrowings-to-equity | **Not defined** — no quarterly balance sheet in this workbook. Requires quarterly stock source + approved averaging rule. |
| U2 | TTM ROCE/ROE/conversion | **Not approved** — would need TTM EBIT/OCF definitions + TTM-end stock averaging approval. TTM *flow* growth (§4.D) is defined; ratio-on-TTM is not. |
| U3 | Quarterly cash conversion | **Not defined** — no quarterly OCF line exists (r82 annual only). |
| U4 | Operating Profit derivation on future workbooks | Verified here (§6.C); each future workbook's component rows must be re-established from its inspection — missing component ⇒ that dataset's ROCE INSUFFICIENT_DATA. Mapping per dataset: **UNRESOLVED until inspected**. |
| U5 | Capex / free cash flow | **Unavailable** (no row; Net Block+CWIP derivation rejected, inspection §12/§19). Requires a capex source (e.g. CF-detail/annual-report) + new approval. Investing CF must never proxy it. |
| U6 | Current Liabilities / original CE (D-2-A) | **INSUFFICIENT_DATA** permanently for this file format unless a CL field appears; `Other Liabilities` never relabelled. |
| U7 | Owner-attributable PAT/equity (D-5) | **Unavailable** — needs attributable split + NCI fields; until then total-PAT labelling is mandatory. |
| U8 | Borrowings composition (D-4) | **Unverified** — needs ST/LT/composition source; Interest÷Borrowings anomaly (3.6%–166.8%) unresolved from this file alone. |
| U9 | Display conventions (rounding, % vs pp, tiny-base flag presentation) | **Unresolved** — Phase 3 presentation decision; must not alter values/statuses defined here. |
| U10 | FY2022 D-1 source quirks (Other Income Δ33.33; Sales presentation) | Carried as dataset-level VALID_WITH_WARNING context (Decision Log D-1); no metric-level adjustment approved. |
| U11 | Price/share-count fields (r70–r72, r90, r93) | Recorded for traceability/unit check (V5) only; **no per-share metric** in Phase 2 (D-6 scope). |

**Global limitations:** single-company, single-workbook evidence base; Screener-export semantics (labels/aggregations) taken as inspected — a different source format reopens mapping verification (U4).

---
## 13. Thresholds deliberately left unapproved

**No financial threshold is invented, selected, recommended, or approved in Phase 2.** The following future rulebook items are recorded **only** as needing separate research + explicit approval. Each remains **UNAPPROVED**:

| # | Future rule needing a threshold | Why it may be useful | Evidence needed before approval |
|---|---|---|---|
| T1 | Tiny-base warning trigger for growth % (§§4–5) | Suppress/flag misleading % (cf. FY2021 +840.12%) | Distribution research across companies/sectors; decision on absolute-change-based vs base-size rule |
| T2 | ROCE quality bands | Interpretation aids | Sector-wise return distributions; CE-definition comparability research (D-2 caveat) |
| T3 | ROE quality bands | Interpretation aids | Owner-attributable vs total-PAT comparability research (D-5) |
| T4 | Borrowings-to-equity leverage bands | Leverage judgement | Debt-composition verification (U8) + sector capital-structure evidence |
| T5 | Revenue/PAT growth quality bands | Trend judgement | Cycle/sector growth distributions; base-effect handling (T1) |
| T6 | Cash-conversion acceptability band | Earnings-quality judgement | Multi-year conversion distributions; working-capital cycle evidence |
| T7 | Extreme-value/outlier flag cut-offs (§§4–9.E) | Data-quality & interpretation flags | Empirical tail behaviour across the future universe of workbooks |

Until approved through a separate task, the engine displays values, absolute companions, sign-context labels and validation statuses — **never GOOD/BAD verdicts**.

---

## 14. Example calculation appendix (actual National Aluminium values)

All examples computed from `data/extracted/NATIONAL_ALUMINIUM_annual.csv` (₹ crore) and independently re-checked for this dictionary (temporary calculation, no project files modified). Operating Profit derived per §6.C; reconciliation V1 = 0.00 for all 10 years.

### 14.1 Revenue growth (§4)
- FY2022: Sales FY2021 8,955.79 → FY2022 14,214.58. ((14,214.58−8,955.79)/8,955.79)×100 = **+58.72%**; absolute **+₹5,258.79 cr**. Status: VALID (FY2022-Sales presentation caveat at dataset level, U10).
- FY2020: 11,499.32 → 8,471.84 ⇒ **−26.33%**; absolute −₹3,027.48 cr. Status: VALID (real decline).
- CAGR FY2017→FY2026: ((17,843.05/7,543.04)^(1/9)−1)×100 = **+10.04%/yr** (n = 9 intervals; both endpoints > 0). Status: VALID_WITH_WARNING (path includes FY2020 collapse).

### 14.2 Profit growth — total PAT (§5)
- FY2021: PAT FY2020 138.23 → FY2021 1,299.53 ⇒ **+840.12%**; absolute **+₹1,161.30 cr**. Status: **VALID_WITH_WARNING — tiny base** (no threshold; §13-T1). Label: total PAT growth.
- FY2020: 1,732.40 → 138.23 ⇒ **−92.02%**; absolute −₹1,594.17 cr.
- PAT CAGR FY2017→FY2026: ((5,815.76/668.53)^(1/9)−1)×100 = **+27.17%/yr**. VALID_WITH_WARNING (near-zero FY2020 inside window).

### 14.3 ROCE (§6) — application (alternative CE basis) + Screener comparison
Derived Operating Profit & EBIT (₹ cr): FY2022 OpProfit 4,550.50, EBIT 3,690.78 (= 4,550.50 − 836.59 − 23.13); FY2020 OpProfit 489.23, EBIT **−46.34**; FY2026 OpProfit 7,946.78, EBIT 7,101.62.
CE (Eq+Res+Borr, year-end ₹ cr): FY2021 10,726.81; FY2022 12,631.74 ⇒ AvgCE FY2022 = 11,679.27.
- FY2022 application ROCE: 3,690.78 / 11,679.27 ×100 = **31.60%**. Screener variant EBIT (PBT 3,954.87 + Interest 23.13 = 3,978.00) ⇒ **34.06%** (comparison only; gap = Other Income effect).
- FY2020: AvgCE (10,551.30+10,000.38)/2 = 10,275.84; −46.34/10,275.84 = **−0.45%** (Screener variant +2.26% — sign divergence explained by D-3).
- FY2026: AvgCE (18,227.50+21,922.59)/2 = 20,075.04; 7,101.62/20,075.04 = **35.38%** (Screener 39.19%).
- FY2017: **INSUFFICIENT_DATA** (no opening CE). Original `Total Assets − CL` ROCE: **INSUFFICIENT_DATA** all years (D-2).

### 14.4 ROE — total PAT / average total equity (§7)
Total Equity year-end (₹ cr): FY2021 10,680.70; FY2022 12,554.64 ⇒ AvgEq FY2022 = 11,617.67.
- FY2022: 2,951.97 / 11,617.67 ×100 = **25.41%**. FY2026: 5,815.76 / 19,954.26 = **29.15%**. FY2020: 138.23 / 10,236.29 = **1.35%**.
- FY2017: **INSUFFICIENT_DATA** (D-5). Disclosures (total basis, non-equivalence) apply to every value above.
### 14.5 Borrowings-to-equity (single-line) (§8)
- FY2026: 59.83 / 21,862.76 = **0.0027×**. FY2025: 181.74 / 18,045.76 = **0.0101×**. FY2020: 12.31 / 9,988.07 = **0.0012×**.
- Status: VALID arithmetically (equity > 0) with mandatory D-4 composition disclosure. Label exactly `Borrowings-to-equity (single-line)`.

### 14.6 Operating cash flow & cash conversion (§9)
OCF (₹ cr): FY2020 −348.56; FY2022 4,049.61; FY2023 908.24; FY2026 6,437.97.
- Annual: FY2026 6,437.97/5,815.76 = **1.107×**; FY2023 908.24/1,544.49 = **0.588×**; FY2020 −348.56/138.23 = **−2.522×** (PAT > 0 ⇒ ratio shown as negative warning).
- Cumulative FY2022–FY2026 (5 yrs): ΣOCF 19,929.01 ÷ ΣPAT 17,696.84 = **1.126×** (ΣPAT > 0 ⇒ meaningful; window+sums displayed).
- Cumulative FY2017–FY2026 (10 yrs): 27,214.55 ÷ 22,877.94 = **1.190×**.

### 14.7 Period-concept illustration (no mixing)
TTM (Dec-2025…Sep-2026 quarters, P&L col L definition): Sales ₹20,465.59 cr; PAT ₹7,156.20 cr — computed from `…_quarterly.csv` (r1: 4,730.95+5,012.82+5,302.38+5,419.44). Sep-2026 single-quarter Sales ₹5,419.44 cr ≠ TTM ≠ FY2026 annual ₹17,843.05 cr. Quarterly YoY illustration: Sep-2026 Sales vs Sep-2025 (4,292.34) = **+26.26%** (same-quarter concept only). Quarterly EBIT Sep-2026 (stored OpProfit r50): 2,410.56 − 177.74 − 9.56 = ₹2,223.26 cr (flow only — no stock to average against; cf. U1).

---

## 15. Phase 2 completion checklist

- [x] All six metrics present (§§4–9), each with A–H structure (§5 of Phase 2 brief)
- [x] Every raw input mapped to exact label/sheet/row or marked unavailable/UNRESOLVED (§12) — **no row invented** (Operating Profit derivation is inspection-verified formulas, §6.C)
- [x] D-1…D-8 respected in substance (§2.1)
- [x] Standalone basis scoped to this workbook only; annual/quarterly/TTM distinct (§§3.2, 3.7)
- [x] Missing ≠ zero; zero/negative-denominator behaviour specified per metric
- [x] FY2017 ROE **and** ROCE average limitations explicit (§§6.B, 7.B)
- [x] Alternative CE basis labelled; total-PAT limitations explicit; Borrowings label exact (D-4)
- [x] OCF ≠ Investing CF ≠ capex; conversion = supporting analysis (§9)
- [x] Examples use actual extracted values and were independently re-checked (§14; V1–V6 verified §10.1)
- [x] **No thresholds invented or approved** (§13)
- [x] **No code, importer, schema, tests, or UI created**; only this file created
- [x] No existing file modified; nothing staged/committed/pushed by this task

**Phase 2 design only. Phase 3 is not authorized by this task.**
