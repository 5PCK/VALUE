# Phase 1 — Workbook Inspection Report

**File inspected:** `Natl. Aluminium.xlsx` (Screener.in Excel export, preview version)
**Company (Data Sheet B1):** NATIONAL ALUMINIUM COMPANY LTD
**Screener data-sheet version:** 2.1 (B3 = B2, so the "new version available" warning in E1 does not fire)
**Read method:** values + formulas read directly from the `.xlsx` XML (no library was available in the sandbox; the original file was not modified).
**Status:** Inspection only. No metric calculations, thresholds, or UI in this phase.

---

## 1. Workbook sheet structure

| # | Sheet (exact name) | Role | How it is populated |
|---|---|---|---|
| 1 | `Profit & Loss` | Presentation / derived | **Formulas only** in B–L (and M–N scenarios). Every historical cell is `='Data Sheet'!…`; cached values are blank in this file. Columns L/M/N = *Trailing / Best Case / Worst Case* (forecast scenarios, incl. `SUM(Quarters!H:K)` trailing-twelve-months). |
| 2 | `Quarters` | Presentation / derived | **Formulas only**, pointing at Data Sheet rows 41–50. |
| 3 | `Balance Sheet` | Presentation / derived | **Formulas only**, pointing at Data Sheet rows 56–69. Also holds Screener's `Return on Equity` (row 23) and `Return on Capital Emp` (row 24) formulas. |
| 4 | `Cash Flow` | Presentation / derived | **Formulas only**, pointing at Data Sheet rows 80–85. |
| 5 | `Customization` | Instructions | Text only ("Please don't edit the Data Sheet"). No data. |
| 6 | `Data Sheet` | **Raw data — the only stored values** | Hard-coded numbers. Header row 1–9 (META), annual blocks rows 15–31, 55–72, 80–93, quarterly block rows 40–50. |

> **Key finding:** The four presentation sheets contain **no stored numbers** — only formulas into the Data Sheet. An importer must read the **Data Sheet**, and should also record the presentation-sheet formulas (they define what Screener means by Operating Profit, ROE, ROCE, etc.). If a future export is saved after Excel recalculation, cached values will appear; the importer must not depend on them.

## 2. Data Sheet structure (560 non-empty cells, 93 rows × 11 cols)

- Column A = field label, column B onward = one reporting period per column (this file: **B–K = 10 periods**, left = oldest).
- META block (rows 5–9): `Number of shares` (B6, actually a formula `=IF(B9>0,B9/B8,0)` — see §12), `Face Value` B7 = 5, `Current Price` B8 = 292.9, `Market Capitalization` B9 = 53,794.95.
- Blank spacer rows separate blocks (10–14, 32–39, 51–54, 73–79, 86–89) — the importer must locate blocks by their heading labels (`PROFIT & LOSS`, `Quarters`, `BALANCE SHEET`, `CASH FLOW:`), never by fixed row numbers.

### Annual fields (rows 15–31 P&L, 55–72 BS, 80–85 CF, 90–93 misc.)
P&L: Sales, Raw Material Cost, Change in Inventory, Power and Fuel, Other Mfr. Exp, Employee Cost, Selling and admin, Other Expenses, Other Income, Depreciation, Interest, Profit before tax, Tax, Net profit, Dividend Amount.
BS: Equity Share Capital, Reserves, Borrowings, Other Liabilities, Total (liabilities), Net Block, Capital Work in Progress, Investments, Other Assets, Total (assets), Receivables, Inventory, Cash & Bank, No. of Equity Shares, New Bonus Shares (empty), Face value.
CF: Cash from Operating / Investing / Financing Activity, Net Cash Flow.
Misc: `PRICE:` row 90 (one price per annual column), `DERIVED:` row 93 `Adjusted Equity Shares in Cr`.

### Quarterly fields (rows 40–50)
Report Date, Sales, Expenses (already aggregated), Other Income, Depreciation, Interest, Profit before tax, Tax, Net profit, Operating Profit (given directly, unlike annual where it must be derived).

## 3. Annual reporting periods

Report Date row 16 (and identically rows 56, 81) converted from Excel serials:

**31 Mar 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026** — ten consecutive March year-ends, no gaps, no duplicates. FY2026 is included as a full column (the workbook was downloaded after that year-end, presumably from Screener's latest data).

📅 **Note on the last column:** FY2026 annual figures are present, and the quarterly block also runs to Sep 2026 (§4). Treat the presence of a complete FY2026 column as "data as exported" — the importer should flag the run-rate/trailing columns separately (see §14, ambiguity #3).

## 4. Quarterly reporting periods

Row 41: **30 Jun 2024, 30 Sep 2024, 31 Dec 2024, 31 Mar 2025, 30 Jun 2025, 30 Sep 2025, 31 Dec 2025, 31 Mar 2026, 30 Jun 2026, 30 Sep 2026** — ten consecutive quarters. The last four quarters (Dec 2025–Sep 2026 in cols H–K) are exactly what the P&L sheet's "Trailing" column L sums: `SUM(Quarters!H:K)`. Trailing ≠ the FY2026 annual column; the importer must not mix them.

## 5. Financial statement basis — ⚠️ NOT STATED IN THE FILE

No cell in the workbook says "standalone" or "consolidated" (searched all 93 shared strings). The basis is whatever toggle was selected on Screener at download time and is **not recorded in the export**.

**Consequence for the design (basis policy confirmed by the user, verification pass):** Screener generally prefers consolidated numbers but may fall back to standalone when historical coverage or recency makes it appropriate. Our application policy is: (1) consolidated is the preferred default, (2) standalone is supported as an explicit alternative, (3) never automatically fall back between the two, (4) never mix bases across periods, (5) record the actual basis for every imported dataset, (6) if a workbook's basis cannot be verified, flag it rather than assuming.

**This workbook's basis is therefore recorded as `BASIS: UNVERIFIED` — not "consolidated".** Screener's general preference is *not* evidence about this download. The user must confirm the basis of this specific file (e.g. from the Screener page/toggle used at download) before any dataset built from it is treated as either basis.

## 6. Units — ⚠️ NOT STATED IN THE FILE, but inferable with a cross-check

No unit label (₹ crore / ₹ lakh) appears in the file. Inference: Equity share capital (row 57) = **Shares (row 70) × Face value (row 72) ÷ 10⁷**, exactly, for all 10 years (e.g. FY2026: 1,836,631,787 × ₹5 = ₹918.32 crore). Market Capitalization B9 = 53,794.95 is consistent with crore at the Screener price snapshot. So monetary values are in **₹ crore** and share counts in absolute numbers — but the importer should *verify* this arithmetic at import time (shares × face value = share capital) rather than assume it, and flag a mismatch as a possible unit/split problem.

## 7–10. Inputs for the six MVP metrics (exact Data Sheet labels)

| Metric need | Exact label | Data Sheet row | Notes |
|---|---|---|---|
| Revenue | `Sales` | 17 | Annual. Quarterly row 42 exists but MVP Step 3 is annual. |
| PAT | `Net profit` | 30 | Single line; **no split into "attributable to owners" vs minority interest is present** (see §13). |
| EBIT components | derived: Operating Profit + Other Income − Depreciation − Interest = PBT | 28 (PBT), 25, 26, 27 | Operating Profit is **not** a Data Sheet row annually; it is derived on the P&L sheet (see below). |
| Capital employed components | `Equity Share Capital` + `Reserves` + `Borrowings` | 57, 58, 59 | Screener's ROCE denominator (its formula, §13). Alternative per master prompt §8.3: Total Assets − Current Liabilities — **current liabilities are not separately given** (`Other Liabilities` row 60 is a single bucket). |
| Equity | `Equity Share Capital` + `Reserves` | 57 + 58 | Row 61 `Total` is total liabilities-side, **not** equity. |
| Debt | `Borrowings` | 59 | Single line — **no short-term/long-term split** in this export. |
| Operating cash flow | `Cash from Operating Activity` | 82 | Not to be confused with Investing (83) / Financing (84). |
| Net profit (for cash conversion) | `Net profit` | 30 | Same period as OCF row 82. |

Derived fields that exist: `Operating Profit` is **derived, not stored** (annual): `Sales − (Raw Material Cost − Change in Inventory + Power and Fuel + Other Mfr. Exp + Employee Cost + Selling and admin + Other Expenses)`. Verified numerically for all 10 years (§11). `Adjusted Equity Shares in Cr` row 93 = row 70 ÷ 10⁷ exactly.

## 11. Reconciliation checks performed (all pass)

Using the extracted values (saved to `data/extracted/NATIONAL_ALUMINIUM_annual.csv`):

- Annual: Operating Profit + Other Income − Depreciation − Interest = Profit before tax — exact (0.00 diff, 10/10 years).
- PBT − Tax = Net profit — exact (10/10).
- Balance sheet: Equity + Reserves + Borrowings + Other Liabilities = Total **and** Net Block + CWIP + Investments + Other Assets = Total — exact (10/10).
- Cash flow: Operating + Investing + Financing = Net Cash Flow — exact (10/10).
- Quarterly: Sales − Expenses = Operating Profit; OP + OI − Dep − Int = PBT; PBT − Tax = Net profit — exact (10/10).
- Shares × Face Value = Equity Share Capital — exact (10/10).

## 12. Depreciation, capex, share count, prices

- **Depreciation:** row 26 (annual), row 45 (quarterly). Present for all periods. FY2020 shows a dip pattern to flag, not an error.
- **Capital expenditure:** **NOT PRESENT as a line item.** No capex row exists in any block. It cannot be derived reliably from Net Block + CWIP movements alone (disposals, revaluations, depreciation interplay). Per master prompt §9: do not invent it. MVP consequence: depreciation is retained; capex and capex/depreciation are **"insufficient data"** unless a future data source (annual report / cash-flow detail) supplies them. The Data Sheet's Investing cash flow (row 83) is a net figure and must not be relabelled as capex.
- **Share count — CORRECTED in verification pass (see §18.6):** row 70 `No. of Equity Shares` changes exactly twice: FY2018→FY2019 1,932,928,884 → 1,865,617,498 (−67,311,386; −3.48%) and FY2020→FY2021 1,865,617,498 → 1,836,631,787 (−28,985,711; −1.55%). The earlier draft's "consistent with buybacks" wording is **withdrawn as a classification**: the workbook contains no corporate-action log, so the cause (buyback / capital reduction / cancellation / other) is **UNRESOLVED** pending external evidence. Face value (row 72) is ₹5 in all 10 years — no split evidenced; `New Bonus Shares` (row 71) is empty in all years — no bonus evidenced. META B6 `Number of shares` is a *formula* `B9/B8` (market cap ÷ price = current shares) — a live snapshot, **not** history. Row 93 (`Adjusted Equity Shares in Cr`) is row 70 ÷ 10⁷ rounded to 2dp, inheriting the same unexplained step-downs. Per prompt §11: record this, do not introduce per-share calculations until verified. (Also note: META B9/B8 current price 292.9 differs from the annual PRICE row's latest 386.1 — different snapshot dates; flag, don't reconcile silently.)
- **Prices:** row 90 `PRICE:` gives one price per annual column (76.5 … 386.1). The file does not state whether these are year-end closes or averages, nor whether they are corporate-action adjusted. Record as-is with that caveat.

## 13. Screener's own ROE / ROCE definitions (from presentation-sheet formulas)

- **ROE** (Balance Sheet row 23): `Net profit / (Equity Share Capital + Reserves)` — **year-end equity, not average**, single year. Returns "" if equity ≤ 0.
- **ROCE** (Balance Sheet row 24, from column C onward): `(PBT + Interest) × 2 / (opening CE + closing CE)` where CE = Equity + Reserves + Borrowings — i.e. average capital employed with numerator PBT+Interest (≈ EBIT *including* other income), ×2/(open+close) = ÷ average. **First column (FY2017) has no ROCE** (needs a prior year). Returns "" if the two-year CE sum ≤ 0.
- **Our application formulas will differ** (master prompt §8.3/8.4: EBIT excluding other income; PAT attributable; average equity). Phase 2 must document both and show the difference — never force a match.

## 14. Proposed source mapping for the six metrics (Phase 2 input, not yet implemented)

| Metric | Inputs (Data Sheet labels) | Formula sketch | Mapping status |
|---|---|---|---|
| Revenue growth | `Sales` r17 | (Rev_t − Rev_{t−1})/Rev_{t−1} ×100; CAGR only pos→pos per §8.1 edge cases | ✅ Direct |
| Profit growth | `Net profit` r30 | Same structure; flag loss years, turnarounds, tiny base (configurable) | ✅ Direct, but **total PAT** — no owners/minority split exists; must be documented |
| ROCE | EBIT = OpProfit(derived) + Other Income − Depreciation − Interest **with other income excluded** → `OpProfit − Dep − Int`; CE = Equity+Reserves+Borrowings (r57+58+59), averaged | EBIT ÷ AvgCE ×100 | ⚠️ EBIT derivable (excl. OI per prompt); CE definition must be chosen in Phase 2 because Total Assets − Current Liabilities is **not computable** from this export (no CL line; `Other Liabilities` is undifferentiated) |
| ROE | `Net profit` r30 ÷ avg(Equity r57 + Reserves r58) | PAT ÷ AvgEquity ×100 | ⚠️ Uses total PAT + total equity (no attributable split available); flag per prompt §8.4 |
| Debt-to-equity | `Borrowings` r59 ÷ (r57+r58) | Borrowings ÷ Equity | ⚠️ Single `Borrowings` line, no ST/LT split; undefined if equity ≤ 0 |
| Operating cash flow + cash conversion | `Cash from Operating Activity` r82; conversion = r82 ÷ r30 (annual + cumulative) | OCF; OCF/PAT | ✅ Direct; ratio only when denominator meaningful per §8.6 |

## 15. Missing / ambiguous information (must be resolved or carried as limitations)

1. **Basis (standalone/consolidated) not in file** — user must confirm at import (§5).
2. **Units not labelled** — crore inferred + cross-checkable (§6); importer must verify, not assume.
3. **Latest columns vs "trailing":** FY2026 annual column and Sep-2026 quarter both present; P&L sheet's Trailing (L) is a *separate* TTM sum. Importer must keep annual, quarterly, and trailing distinct.
4. **No attributable PAT / minority interest** — consolidated ROE/ROCE per prompt §8.3–8.4 cannot be computed exactly from this export; documented alternative required.
5. **No current-liabilities line** — prompt's `Total Assets − Current Liabilities` capital-employed definition is not computable; balance-sheet buckets are Net Block/CWIP/Investments/Other Assets and Equity/Reserves/Borrowings/Other Liabilities.
6. **No capex line, no ST/LT borrowing split, no interest-coverage inputs beyond `Interest`.**
7. **Share-count history shows declines** (buyback-consistent) with no corporate-action log; `New Bonus Shares` row empty; META share count is a live formula.
8. **Price row semantics unstated** (year-end? average? adjusted?).
9. **Exceptional items not broken out** — `Other Expenses` (r24) even goes negative in FY2021 (−149.04), and FY2020 is a collapse year (Sales 8,471.84, PAT 138.23) followed by recovery — flag for inspection, do not treat as error.

## 16. Next step (superseded by §18 and the decision log — do not proceed on this basis alone)

Phase 2 (metric dictionary) can now be written against this verified mapping. Open decisions for you: (a) confirm the statement basis of this download, (b) accept the documented alternatives where exact inputs don't exist (items 4–5 above), or supply a standalone/consolidated variant. No thresholds will be chosen until the dictionary is agreed.

> **Verification addendum (post-acceptance):** Phase 1 was subsequently accepted by the user subject to decisions D-1…D-8. The full, authoritative record — including approval statuses and conditions — is in [`DECISION_LOG.md`](DECISION_LOG.md). Summary: D-2 approved with conditions (alternative capital-employed basis separately named; original Total Assets − Current Liabilities definition remains insufficient-data); D-3 approved (application EBIT excludes Other Income; Screener variant comparison-only); D-4 approved with conditions ("Borrowings-to-equity (single-line)" with unverified-composition disclosure); D-5 approved with conditions (total-PAT/average-total-equity with non-equivalence disclosure; FY2017 average ROE = insufficient data, closing equity must not be substituted); D-6 approved (external verification of FY2019/FY2021 share-count reductions authorised; no buyback classification without documentary evidence); D-7 approved with conditions (₹ crore working unit with import-time unit validation retained); D-8 approved (FY2026 annual / Sep-2026 quarterly / Trailing TTM kept distinct); **D-1 pending** (basis remains UNVERIFIED). **Phase 2 must not begin until D-1 is resolved and the user explicitly authorises it.**

---

## 17. Verification pass — deliverables re-checked against the source workbook

Re-performed after the user's request for a final Phase 1 verification. Source file: `uploads/Natl. Aluminium.xlsx`, 34,107 bytes, SHA-256 `2691ce5ccc4c7d0885a388c78c6d9e623dda8cf96760512933c7b748ea538922` (unchanged; original not modified).

- **`docs/PHASE1_WORKBOOK_INSPECTION.md`** — exists (this file, now extended with §17–§21). Content verified line-by-line against a fresh extraction; two corrections made (§5 basis policy, §12/§18.6 share-count classification) and one addition (CSV row-count note below). All other statements in §1–§15 re-confirmed.
- **`data/extracted/NATIONAL_ALUMINIUM_annual.csv`** — exists, 37 lines (header + 36 field rows) + trailing newline. Header: `Report Date,2017-03-31,…,2026-03-31`. Every value re-matched cell-for-cell against Data Sheet rows 17–31, 57–72, 82–85, 90, 93 — **exact match, no discrepancies**. Note: the CSV labels the two balance-sheet totals "Total (liabilities side)" / "Total (assets side)" (the workbook itself labels both simply `Total`, rows 61 and 66) — a display clarification only, values unaffected. CSV units: ₹ crore for all monetary rows; absolute share counts for `No. of Equity Shares`; ₹ per share for `Price`.
- **`data/extracted/NATIONAL_ALUMINIUM_quarterly.csv`** — exists, 11 lines (header + 10 field rows), Jun 2024–Sep 2026, re-matched to Data Sheet rows 42–50 — exact.

Common verified facts for all six metrics below: **periods = FY2017…FY2026 (31 Mar year-ends), monetary unit = ₹ crore (inferred + cross-checked, §6), basis = UNVERIFIED (§5)**. Demonstration arithmetic in §18 is a *verification computation* showing the inputs are present and behave as expected — it is **not** the Phase 2 metric dictionary and sets no thresholds.

## 18. The six metric mappings — demonstrated, with limitations

### 18.1 Revenue growth — READY
- **Exact label:** `Sales` (Data Sheet row 17, annual P&L block).
- **Source values (₹ crore):** 7,543.04; 9,509.45; 11,499.32; 8,471.84; 8,955.79; 14,214.58; 14,256.85; 13,149.15; 16,787.63; 17,843.05.
- **Inputs required:** current + prior-year Sales, same basis/unit, adjacent years. **Missing inputs:** none for YoY; CAGR needs positive endpoints (satisfied here, but the engine must still handle the §8.1 edge cases generally).
- **Proposed formula:** (Sales_t − Sales_{t−1}) / Sales_{t−1} × 100. Demonstration: FY2018 +26.07%, FY2019 +20.93%, FY2020 −26.33%, FY2021 +5.71%, FY2022 +58.72%, FY2023 +0.30%, FY2024 −7.77%, FY2025 +27.67%, FY2026 +6.29%.
- **Limitations:** none specific to this workbook beyond the global basis/units caveats; FY2020 collapse (−26.33%) is a real cyclical drop to flag, not a data error.

### 18.2 Profit growth — READY WITH LIMITATIONS
- **Exact label:** `Net profit` (row 30).
- **Source values (₹ crore):** 668.53; 1,342.41; 1,732.40; **138.23**; 1,299.53; 2,951.97; 1,544.49; 2,059.95; 5,324.67; 5,815.76. (No loss year in this window; FY2020 is near-zero.)
- **Inputs required:** current + prior-year Net profit. **Missing inputs:** owner-attributable PAT split (see §19) — the available figure is total PAT; no minority-interest line exists to adjust it.
- **Proposed formula:** (PAT_t − PAT_{t−1}) / PAT_{t−1} × 100, with absolute change shown alongside. Demonstration: FY2018 +100.80%, FY2019 +29.05%, FY2020 −92.02%, **FY2021 +840.12%** (138.23 → 1,299.53 — the textbook tiny-base case; the % must be flagged as potentially misleading and the ₹1,161.30 crore absolute change shown), FY2022 +127.16%, FY2023 −47.68%, FY2024 +33.37%, FY2025 +158.49%, FY2026 +9.22%.
- **Limitations:** uses total PAT (documented, §19); FY2021 % is arithmetically correct but economically misleading without the absolute change.

### 18.3 ROCE — READY WITH LIMITATIONS (application definition) / INSUFFICIENT DATA (prompt's Total Assets − Current Liabilities definition) — see §18.3a
- **Exact labels:** `Operating Profit` is **derived** (not a Data Sheet row): Sales − (Raw Material + (−Change in Inventory) + Power and Fuel + Other Mfr. Exp + Employee Cost + Selling and admin + Other Expenses) = 1,079.65; 1,397.45; 2,892.53; 489.23; 1,782.82; 4,550.50; 2,450.07; 2,872.91; 7,564.64; 7,946.78. Plus `Depreciation` (r26), `Interest` (r27), `Other Income` (r25), `Profit before tax` (r28).
- **EBIT (application, excl. other income):** OpProfit − Depreciation − Interest = 596.60; 915.10; 2,414.05; **−46.34**; 1,169.92; 3,690.78; 1,721.35; 2,106.05; 6,778.09; 7,101.62. (Verified: EBIT-incl-OI − EBIT-excl-OI = Interest + Other Income exactly, each year — the only difference between the two EBIT variants is Other Income.)
- **FY2020 EBIT-excl-OI is negative (−46.34)** while PBT is +226.24 because Other Income (272.58) exceeds the operating shortfall. This is precisely why the two EBIT definitions diverge most in weak years — a designed difference to document, not an error.

#### 18.3a. Capital employed — two definitions kept strictly separate
| Definition | Formula | Inputs needed | Available in this workbook? |
|---|---|---|---|
| **A. Prompt/application definition (§8.3)** | Total Assets − Current Liabilities | Total assets + a current-liabilities figure | ❌ **No.** Total assets exists (`Total` r61/r66 = 14,501.65 … 26,803.45), but **current liabilities do not appear as a field anywhere** — `Other Liabilities` (r60: 4,244.77 … 4,880.86) is one undifferentiated bucket mixing current and non-current items in unknown proportions. |
| **B. Screener definition** | Equity Share Capital + Reserves + Borrowings (r57+r58+r59) | Those three rows | ✅ Yes: 10,256.88; 10,549.80; 10,551.30; 10,000.38; 10,726.81; 12,631.74; 13,343.06; 14,668.04; 18,227.50; 21,922.59. |
| **C. Screener EBIT numerator** | PBT + Interest (r28+r27) — includes Other Income | r28, r27 | ✅ Yes: 967.41 … 7,867.25. |
| **D. Application EBIT numerator (prompt §8.3)** | Operating Profit − Depreciation − Interest (excl. Other Income) | Derived OpProfit, r26, r27 | ✅ Yes (values above). |

**Why A ≠ B cannot be bridged by assumption:** by the balance-sheet identity, Total Assets − Other Liabilities = Equity + Reserves + Borrowings *exactly* (verified, 0.00 diff, 10/10 years). So B equals A **only if** all of `Other Liabilities` were current liabilities — which is false in general (it typically contains deferred tax, provisions, long-term items, etc.) and unknowable from this file. Substituting B for A silently would therefore misstate capital employed by exactly the non-current portion buried in `Other Liabilities`. **Per the user's instruction, B is NOT adopted as a replacement for A without explicit approval (decision D-2, §21).**

**Demonstration (both variants, using B as denominator — for comparison only, not an approved formula):** application-ROCE FY2018 +8.80%, FY2019 +22.88%, FY2020 −0.45%, FY2021 +11.29%, FY2022 +31.60%, FY2023 +13.25%, FY2024 +15.04%, FY2025 +41.21%, FY2026 +35.38% vs Screener-ROCE +19.62%, +25.99%, +2.26%, +12.77%, +34.06%, +15.15%, +20.00%, +43.74%, +39.19%. The gap is entirely the Other-Income treatment (plus FY2017 has no average for either variant — no FY2016 closing balance exists).
- **Limitations:** application ROCE under definition A is **insufficient data** from this export alone (needs annual-report balance-sheet detail); under definition B it is computable but is a *different metric* that must be named and labelled as such (e.g. "ROCE (Screener capital-employed basis)") if the user approves it.

### 18.4 ROE — READY WITH LIMITATIONS
- **Exact labels:** `Net profit` (r30) ÷ average(`Equity Share Capital` r57 + `Reserves` r58).
- **Equity (closing):** 10,205.79; 10,504.81; 10,484.51; 9,988.07; 10,680.70; 12,554.64; 13,238.45; 14,571.66; 18,045.76; 21,862.76 (₹ crore).
- **Opening/closing availability:** closing equity is available for all 10 years; **opening equity for FY2017 (31 Mar 2016) is not in the file**, so a true average-equity ROE exists only for FY2018–FY2026 (9 values). FY2017 can only ever show a year-end-equity variant.
- **Proposed formula:** PAT ÷ [(Equity_{t−1}+Equity_t)/2] × 100. Demonstration (total PAT, average equity): FY2018 12.96%, FY2019 16.51%, FY2020 1.35%, FY2021 12.57%, FY2022 25.41%, FY2023 11.98%, FY2024 14.81%, FY2025 32.65%, FY2026 29.15%. (Screener's year-end variant for reference: 6.55% … 26.60%.)
- **Limitations (explicit):** the numerator is **total PAT**, not profit attributable to owners, and the denominator is **total equity** (share capital + reserves as exported), not equity attributable to owners. No minority-interest / non-controlling-interest field exists in this workbook to make either adjustment. The resulting ratio is therefore **not directly equivalent to owner-attributable ROE** and must be labelled accordingly (e.g. "ROE (total PAT / total equity)") wherever shown. Equity is comfortably positive throughout, so the negative/near-zero-equity warnings do not trigger for this company — but the engine must still implement them.

### 18.5 Debt-to-equity — READY WITH LIMITATIONS
- **Exact labels:** `Borrowings` (r59) ÷ (`Equity Share Capital` r57 + `Reserves` r58).
- **Source values:** Borrowings 51.09; 44.99; 66.79; 12.31; 46.11; 77.10; 104.61; 96.38; 181.74; 59.83 (₹ crore) — i.e. **0.08–0.79% of the balance-sheet total**. Equity as in §18.4. Demonstration ratios: 0.0050; 0.0043; 0.0064; 0.0012; 0.0043; 0.0061; 0.0079; 0.0066; 0.0101; 0.0027.
- **What `Borrowings` represents — investigated, and the honest answer is "a single undifferentiated line":** it is Screener's one-line borrowings figure as presented on its Balance Sheet tab. The workbook gives **no composition**: no short-term/long-term split, no secured/unsecured split, no bank-debt vs debenture split, no lease-liability note, and no statement that it includes/excludes any particular instrument. Two observations argue against blindly equating it with "all interest-bearing debt": (i) `Interest` (r27) is far too large relative to year-end `Borrowings` in several years to be explained by that line alone (interest ÷ borrowings ranges 3.6% in FY2019 to **166.8% in FY2026**; FY2020 46.6%, FY2025 32.5%) — consistent with intra-year borrowings higher than year-end snapshots, other interest-bearing items sitting in `Other Liabilities`, or both; (ii) `Other Liabilities` (18–31% of the balance sheet) is a large undifferentiated bucket that could contain additional debt-like items. Neither observation proves what is inside — both prove the question is **unresolvable from this file alone**.
- **Proposed formula (pending D-4):** Borrowings ÷ Equity, labelled "Borrowings-to-equity (single-line Borrowings)" — *not* presented as total-debt-to-equity. Undefined (insufficient data, never zero) if equity ≤ 0.
- **Limitations:** composition unknown; possible debt-like items inside `Other Liabilities` excluded by construction; year-end snapshot only (misses intra-year peaks — relevant given (i) above).

### 18.6 Operating cash flow (+ cash conversion) — READY
- **Exact labels:** `Cash from Operating Activity` (r82); `Net profit` (r30) for conversion.
- **Source values — OCF (₹ crore):** 1,435.94; 1,590.33; 2,408.85; **−348.56**; 2,198.98; 4,049.61; 908.24; 2,727.08; 5,806.11; 6,437.97. (FY2020 negative — display as negative, never zeroed.)
- **Proposed calculations:** annual conversion = OCF_t ÷ PAT_t (only when PAT_t > 0 and comparable); cumulative = ΣOCF ÷ ΣPAT over the same stated window. Demonstration: annual 2.148; 1.185; 1.390; n/a (FY2020 PAT positive but OCF negative → −2.522, correctly shown as a negative-conversion warning, not hidden); 1.692; 1.372; 0.588; 1.324; 1.090; 1.107. FY2017–FY2026 cumulative: ΣOCF 27,214.55 ÷ ΣPAT 22,877.94 = **1.19×** (window and both sums must always be displayed with the ratio).
- **Limitations:** OCF line identity confirmed by the CF reconciliation (§11); no further breakdown (taxes paid, working-capital moves) exists in this export — conversion is a supporting interpretation, not a seventh metric.

## 19. Missing-field audit (unavailable vs available under a different label)

| Field | Status | Evidence |
|---|---|---|
| Current liabilities (as a separate line) | ❌ **Unavailable.** No such label anywhere in the workbook (searched all 93 strings). | `Other Liabilities` (r60) is the nearest label but is **not** current liabilities — it is an undifferentiated bucket. Do not relabel it. |
| Short-term borrowings | ❌ Unavailable as a separate line. | Only the single `Borrowings` line (r59) exists; no maturity split. |
| Long-term borrowings | ❌ Unavailable as a separate line. | Same as above. |
| Owner-attributable PAT | ❌ Unavailable. | Single `Net profit` (r30); no minority-interest / NCI line exists. Using r30 = total PAT (limitation, §18.2/18.4). |
| Owner-attributable equity | ❌ Unavailable. | `Equity Share Capital` + `Reserves` (r57+r58) is the only equity aggregate; no NCI split exists. |
| Capital expenditure | ❌ Unavailable. | No capex row in any block. Investing cash flow (r83) is net and **must not** be relabelled as capex. Net Block + CWIP movements cannot yield a reliable capex figure (disposals/revaluations/depreciation unknown). |
| Depreciation | ✅ **Available** under its exact label. | `Depreciation` r26 annual (480.36 … 745.36) and r45 quarterly. Present all 10 years. (Note: it is a P&L charge here, used in the EBIT derivation — no separate depreciation schedule exists.) |
| Historical share count | ✅ **Available** under its exact label, with unexplained step-changes. | `No. of Equity Shares` r70 (values in §18.6 of the earlier draft / §20 below). `New Bonus Shares` r71 empty throughout; META `Number of shares` (B6) is a live formula, not history — do not use it as the series. |
| *(extra)* Total assets | ✅ Available (both sides). | `Total` r61 = r66 every year. |
| *(extra)* Other Income split (recurring vs exceptional) | ❌ Unavailable. | Single `Other Income` line (r25); no exceptional-item breakout. Relevant to §8.3 EBIT and future normalised earnings. |
| *(extra)* Statement basis share of `Other Liabilities` | ❌ Unavailable. | See §18.3a/18.5. |

## 20. Share-count changes — exact identification, cause unresolved

Row 70 `No. of Equity Shares`, face value ₹5 (row 72) constant in all 10 years:

| Year-end | Shares | Change vs prior year | Equity Share Capital (r57) |
|---|---|---|---|
| 31 Mar 2017 | 1,932,928,884 | — (first column; FY2016 not in file) | 966.46 |
| 31 Mar 2018 | 1,932,928,884 | 0 | 966.46 |
| 31 Mar 2019 | 1,865,617,498 | **−67,311,386 (−3.48%)** | 932.81 (−33.65) |
| 31 Mar 2020 | 1,865,617,498 | 0 | 932.81 |
| 31 Mar 2021 | 1,836,631,787 | **−28,985,711 (−1.55%)** | 918.32 (−14.49) |
| 31 Mar 2022–2026 | 1,836,631,787 | 0, 0, 0, 0, 0 | 918.32 (constant) |

Capital falls in exact proportion to count at constant ₹5 face value (1,932,928,884×5÷10⁷=966.46; 1,865,617,498×5÷10⁷=932.81; 1,836,631,787×5÷10⁷=918.32 — all exact).

**Hypothesis-by-hypothesis check against workbook evidence only:**
- **Stock split:** would *increase* share count (and typically reduce face value). Count fell, face value unchanged → **not consistent** with a split.
- **Bonus issue:** would *increase* count; `New Bonus Shares` (r71) is empty in all years → **no evidence**.
- **Rights issue / fresh issuance:** would *increase* count and capital → **not consistent** with the direction observed.
- **Face-value change (consolidation / reverse split):** face value is ₹5 in every year → **no evidence**.
- **Buyback:** directionally consistent (count and capital fall together at constant face value) — but a buyback is only one of several mechanisms that produce this signature (capital reduction / cancellation of shares, forfeiture, and similar corporate actions do too). **The workbook contains no corporate-action record, so the cause is classified UNRESOLVED. The earlier draft's "consistent with buybacks" phrasing is withdrawn as a classification; it remains only as one unconfirmed hypothesis.**
- **Effect on comparability:** `Adjusted Equity Shares in Cr` (r93) is r70÷10⁷ rounded — it repeats the same two step-downs and is **not** evidence of split/bonus adjustment. Historical per-share figures (EPS row on the P&L sheet, PRICE row 90) therefore mix pre- and post-change share counts in an undocumented way. **No per-share calculations until this is resolved with external evidence (decision D-6).**
- Related flag: META `Number of shares` (B6) is the formula `B9/B8` (53,794.95 ÷ 292.9 ≈ 183.66 crore shares — matches the current count, confirming it is a live snapshot, not history); META price 292.9 also differs from PRICE row's latest 386.1 (different snapshot dates).

## 21. Readiness summary and decisions requiring approval

### Six-metric readiness (Phase 1 verification)
| # | Metric | Readiness | Basis |
|---|---|---|---|
| 1 | Revenue growth | **READY** | `Sales` r17, all 10 years, adjacent-year formula demonstrated |
| 2 | Profit growth | **READY WITH LIMITATIONS** | `Net profit` r30 = total PAT (no attributable split); tiny-base flag needed (FY2021 +840%) |
| 3 | ROCE | **READY WITH LIMITATIONS** under Screener capital-employed definition B (Eq+Res+Borrowings) with application EBIT D; **INSUFFICIENT DATA** under prompt definition A (Total Assets − Current Liabilities — no CL field exists) | Two definitions documented separately in §18.3a; approval required before either is adopted |
| 4 | ROE | **READY WITH LIMITATIONS** | Average of closing total equity available FY2018–26 (FY2017 opening absent); total PAT/total equity ≠ owner-attributable ROE — must be labelled as such |
| 5 | Debt-to-equity | **READY WITH LIMITATIONS** | Single-line `Borrowings` composition unknown; Interest-vs-Borrowings mismatch shows it cannot be assumed to be all interest-bearing debt; label must say "Borrowings-to-equity" |
| 6 | Operating cash flow (+ conversion) | **READY** | `Cash from Operating Activity` r82 reconciles exactly; conversion demonstrated incl. cumulative 1.19× (FY17–26) |

Plus supporting readiness: Depreciation **READY** (r26); Capital expenditure **INSUFFICIENT DATA** (no such field); Historical share count **READY as data, interpretation UNRESOLVED** (two step-downs, cause unknown).

### Decisions D-1…D-8 — user rulings recorded (see DECISION_LOG.md for the authoritative text)
- **D-1 — Statement basis: ⏳ PENDING — `UNVERIFIED`, blocking for Phase 2.** The workbook contains no basis field and the user's download workflow provides no confirmed basis selection, so no import-time evidence can determine it; consolidated must not be inferred from Screener's general default. Unknown basis must be represented explicitly in imported data and reports and must not silently block otherwise valid imports or calculations (full design requirement in DECISION_LOG.md).
- **D-2 — ✅ APPROVED WITH CONDITIONS:** Equity+Reserves+Borrowings allowed only as a separately named alternative; original Total Assets − Current Liabilities definition remains insufficient-data for this workbook.
- **D-3 — ✅ APPROVED:** application EBIT excludes Other Income; Screener's PBT+Interest shown separately for comparison only.
- **D-4 — ✅ APPROVED WITH CONDITIONS:** label "Borrowings-to-equity (single-line)" only, with explicit statement that Borrowings is unverified as total interest-bearing debt.
- **D-5 — ✅ APPROVED WITH CONDITIONS:** total-PAT/average-total-equity allowed with non-equivalence disclosure; FY2017 average ROE = insufficient data (no closing-equity substitution).
- **D-6 — ✅ APPROVED:** external verification of FY2019/FY2021 reductions authorised; no buyback classification without documentary evidence.
- **D-7 — ✅ APPROVED WITH CONDITIONS:** ₹ crore working unit; import-time unit validation retained; no assumption other workbooks share the unit.
- **D-8 — ✅ APPROVED:** FY2026 annual, Sep-2026 quarterly, and Trailing TTM kept as three distinct concepts; never mixed.
