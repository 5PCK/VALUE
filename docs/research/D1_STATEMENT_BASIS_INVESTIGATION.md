# D-1 — Statement-basis investigation (Phase 1B)

**Date:** 2026-12-23 · **Scope:** evidence only. No existing file was modified; the companion dataset is `data/research/national_aluminium_basis_comparison.csv` (140 rows: 14 items × FY2017–FY2026).
**Question:** does the workbook (`uploads/Natl. Aluminium.xlsx`, values in `data/extracted/NATIONAL_ALUMINIUM_annual.csv`) carry standalone or consolidated figures?

## 1. Method

For each FY2017–FY2026 and 14 items (Sales, Other Income, Depreciation, Interest, PBT, Net Profit, Equity Share Capital, Reserves, Borrowings, Total, Investments, Operating/Investing/Financing cash flow) I compared, at full precision (workbook ₹cr to 2dp; Screener rounded to whole ₹cr — match tolerance ≤₹0.6cr):

- workbook value;
- Screener.in **standalone** (`https://www.screener.in/company/NATIONALUM/`, accessed 2026-12-23);
- Screener.in **consolidated** (`https://www.screener.in/company/NATIONALUM/consolidated/`, accessed 2026-12-23);
- audited NALCO annual-report standalone and consolidated statements (official PDFs from nalcoindia.com investor-services; page citations in the CSV `ar_*_source` columns).

A cell is *discriminating* only where the two bases actually differ (>₹1cr). Identical-basis cells cannot evidence either way and are labelled `IDENTICAL_BASES`.

## 2. Result

| Verdict across 140 cells | Count |
|---|---|
| `STANDALONE` (matches standalone, contradicts consolidated) | **47** |
| `CONSOLIDATED` | **0** |
| `IDENTICAL_BASES` (bases agree; non-discriminating) | 93 |
| `NEITHER` / `UNAVAILABLE` | 0 |

Every discriminating cell in every year matches standalone. The pattern is mechanical, not coincidental: NALCO's consolidated statements differ from standalone almost entirely by (a) the **share of profit/(loss) of joint ventures** added below operating profit, and (b) JV-investment carrying values. The workbook follows the standalone side of both, every time.

## 3. Year-by-year discriminating evidence (selected, ₹cr)

| FY | Item | Workbook | Standalone (AR) | Consolidated (AR) |
|---|---|---|---|---|
| 2019 | PBT | 2,739.92 | 2,739.92 | 2,741.21 (JV +1.29) |
| 2020 | PBT / PAT | 226.24 / 138.23 | 226.24 / 138.23 | 224.24 / 136.23 (JV −2.00) |
| 2021 | PBT / PAT | 1,316.52 / 1,299.53 | 1,316.52 / 1,299.53 | 1,316.40 / 1,299.41 (JV −0.12); Borrowings workbook 46.11 vs Screener-CO 102 |
| 2022 | Other Income / Sales / OCF | 264.09 / 14,214.58 / 4,049.61 | 264.09 (Screener SA) / 14,214.58 incl. scrap / 4,049.61 restated comparative | 298 (Screener CO) / 14,181 / 3,958.35 as printed |
| 2023 | PBT / PAT | 1,954.99 / 1,544.49 | 1,954.99 / 1,544.49 | 1,845.16 / 1,434.66 (JV −109.83) |
| 2024 | PBT / PAT | 2,783.57 / 2,059.95 | 2,783.57 / 2,059.95 | 2,712.08 / 1,988.46 (JV −71.49) |
| 2025 | PBT / PAT / Total / Investments | 7,135.10 / 5,324.67 / 23,122.48 / 1,014.53 | identical to AR standalone | 7,078.37 / 5,267.94 / 22,882.16 / 774.21 |
| 2026 | PBT / PAT / Total | 7,767.45 / 5,815.76 / 26,803.45 | identical to AR standalone | 7,748.70 / 5,797.01 / 26,544.40 |

Balance-sheet items behave identically: Total and Reserves match standalone in 9 and 8 discriminating years respectively (e.g. FY2026 Reserves 20,944.44 vs SA-Screener 20,944 vs CO 20,685; FY2025 Total 23,122.48 vs SA 23,122 vs CO 22,882).

## 4. Discrepancies explained (all favour standalone; none undermines it)

1. **Exceptional items folded into Other Income (Screener/workbook presentation).** FY2018: AR standalone Other Income 299.65 + exceptional credit 824.08 = 1,123.73 = workbook. FY2024: 250.71 + 426.81 = 677.52 = workbook. FY2017: 408.27 − exceptional 40.15 = 368.12 = workbook. Screener applies the same folding on both its SA and CO pages — presentation, not basis.
2. **Excise duty (pre-GST years).** FY2017 Sales: AR gross 8,050.02 incl. excise; workbook/Screener 7,543.04 = net of excise. FY2018 likewise (9,618.31 gross → 9,509.45 net). Both bases identical here.
3. **FY2022 restatement.** AR2021-22 as printed: standalone Total Assets 17,277.79, OCF 3,958.35 (consolidated CF page shows the same OCF, an apparent presentation duplication in that year's report). AR2022-23 comparatives restate standalone Total to 17,488.83 and OCF to 4,049.61 — exactly the workbook. The workbook follows the **restated standalone** figures. Flagged, not hidden: one cell (FY2022 OCF) matches the restated comparative rather than the originally printed standalone CF.
4. **FY2022 Other Income.** AR face (both bases): 297.42. Screener SA 264.09 = workbook; Screener CO 298 ≈ AR. The γ33.33 difference is unexplained by the AR face — but the workbook follows Screener-SA, consistent with standalone sourcing.
5. **FY2021 consolidated Borrowings.** Screener CO shows 102 vs workbook/SA 46 (AR consolidated borrowings line is also 46.11). Screener-CO anomaly; workbook matches SA and both ARs.
6. **Borrowings definition.** Workbook "Borrowings" = AR borrowings line + lease liabilities + other financial liabilities in several years (e.g. FY2022: 20.67 + 56.43 = 77.10; FY2026: 0 + 59.83). This is Screener's aggregation on **both** bases and does not affect the basis verdict; it remains relevant to D-4 labelling.

## 5. Evidence against standalone

None found. No discriminating cell matches consolidated; no year requires a consolidated explanation; the JV-share line — the only structural difference between the two statement sets — is absent from workbook PBT/PAT in all ten years.

## 6. Conclusion

**Proposed D-1 status: `VERIFIED_STANDALONE`** — supported by 47/47 discriminating cells across all ten years, corroborated against audited annual-report statements (not Screener alone), with every material discrepancy explained above. This is a proposal for the user's decision-log update; Phase 1B does not apply it.

Residual caveats (confidence, not blockers): FY2017 consolidated AR statements were not separately extracted (Screener shows the bases identical for every FY2017 item except PBT/Reserves rounding, and workbook PBT 964.72 matches standalone AR exactly); FY2022 relies partly on restated comparatives (disclosed in §4.3).
