# Phase 1B.1 — Independent Evidence Audit

**Date:** 2026-12-23 · **Scope:** audit only. The Decision Log was not edited, nothing was staged/committed/pushed, and Phase 2 was not started. `AGENTS.md` / `PROJECT_LOG.md` do not exist in this workspace (checked — limitation noted); authority used: Decision Log, inspection report, workbook, CSVs.

## 1. Files inspected

Workbook (`uploads/Natl. Aluminium.xlsx`, Data Sheet read directly from XML), both extracted CSVs, `docs/PHASE1_WORKBOOK_INSPECTION.md`, `docs/DECISION_LOG.md`, all three Phase 1B docs, the full 140-row comparison CSV, and — for re-verification — NALCO annual-report PDFs (AR2016-17, AR2022-23 re-downloaded 2026-12-23) plus both extinguishment filings.

## 2. D-1 CSV integrity (recomputed from the file itself)

| Check | Result |
|---|---|
| Rows | **140** (+ header) ✓ as reported |
| Unique years / items | 10 (FY2017–FY2026) / 14 ✓ full 10×14 grid, no missing combos |
| Duplicate year-item pairs | **0** |
| Workbook/Screener values missing | 0 in all three columns |
| AR values missing | SA 83/140, CO 98/140 (by design — only selected items transcribed) |
| Stored verdicts | STANDALONE 47, IDENTICAL_BASES 93, CONSOLIDATED 0, NEITHER 0, UNAVAILABLE 0 |

**Diff-column defect (presentation only):** stored `workbook_cr` was written with `%g` (6 significant figures), so 48 stored diffs cannot be reproduced from the displayed values (max deviation ₹0.07cr; e.g. FY2019 Sales workbook stored 11499.3 vs actual 11499.32). Diffs were computed at full precision before display-rounding and are correct against the source CSV. **No verdict is affected** (independent reproduction below). Recommendation: regenerate with fixed 2dp formatting in any future rebuild — the comparison CSV itself was not altered by this audit.

## 3. Recalculated verdicts (independent reproduction)

Re-running the documented rules (match tolerance ₹0.60cr; discriminating = SA/CO pair differs >₹1.00cr in either Screener or AR pair) on the stored values reproduces **47 STANDALONE / 93 IDENTICAL_BASES / 0 CONSOLIDATED / 0 NEITHER** exactly, with zero flips. Counts by item for the 47: Total 9, Reserves 8, Investments 8, PBT 7, Net Profit 6, Financing CF 3, Operating CF 2, Sales/Other Income/Borrowings/Investing CF 1 each. By year: FY2017 3, FY2018 2, FY2019 2, FY2020–FY2021 5 each, FY2022 8, FY2023–FY2026 5–7 each.

**Discriminating-logic stress tests:**
- No Screener pair falls in the ambiguous zone (gap 1.0–1.2cr); the largest gap among IDENTICAL_BASES is exactly 1.00cr (FY2022 PBT, Screener-rounded) — the >1.0 rule is applied consistently and rounding cannot manufacture a false STANDALONE here: workbook values carry 2dp, and where the bases differ by >₹1cr the gap is almost always ≫₹1.2cr.
- Of the 47, **27 are discriminated by the audited AR pair itself**; **20 rest on Screener discrimination only** (AR pair not transcribed for that item-year). Those 20 are not AR-corroborated cell-by-cell — a stated limitation, mitigated by the 27 AR-direct cells and by Screener's SA values tying to AR standalone wherever both exist.
- FY2017's 3 STANDALONE cells rest partly on sub-₹1cr Screener rounding gaps (PBT SA 965 vs CO 964); the FY2017 AR check below strengthens them.

## 4. Annual-report verification & discrepancy register

| # | Item | Audit finding | Classification |
|---|---|---|---|
| 1 | FY2017 consolidated (previously not extracted) | Now extracted from AR2016-17: consolidated BS (PDF p162, printed p160) Total Assets 14,501.01, Other Equity 9,238.69; consolidated P&L (PDF p163, printed p161) JV share **−0.81**, PBT **963.91**, PAT **667.72** vs standalone 964.72/668.53. Workbook 964.72/668.53 = standalone. Investments CO = 38.91+1,221.13 = 1,260.04 vs workbook 1,260.68 (SA). **Gap closed; confirms standalone.** | Explained and verified (new evidence) |
| 2 | FY2022 Other Income (AR face 297.42 vs workbook/Screener-SA 264.09) | AR2021-22 face (both bases) 297.42; Screener CO 298 (≈AR); Screener SA/workbook 264.09. Δ33.33 has no AR-face explanation found. Workbook follows Screener standalone display. Discriminating cell, direction favours SA, but the AR itself does not explain the SA number. | **Explained but partially verified** (source of 264.09 untraced in AR) |
| 3 | FY2022 OCF / Total Assets restatement | AR2022-23 standalone CF comparative (PDF p135): OCF 4,049.61 = workbook exactly; originally printed AR2021-22 standalone CF showed 3,958.35 (identical to its consolidated page — apparent duplication). Workbook follows the **restated standalone comparative**. Total likewise 17,488.83 restated vs 17,277.79 as printed. | Explained and verified (comparative located) |
| 4 | FY2021 CO Borrowings (Screener 102 vs AR 46.11) | AR2020-21 consolidated BS borrowings line 46.11 = standalone = workbook. Screener CO 102 is a Screener-side aggregation/display anomaly (both ARs agree). Does not create a false discriminating cell beyond direction already favouring SA under both ARs (identical) — actually the cell is discriminating **only due to Screener**; on AR evidence it is IDENTICAL_BASES. | Explained and verified (AR); Screener anomaly noted |
| 5 | FY2023–FY2026 JV adjustments | Re-verified magnitudes: FY2023 −109.83, FY2024 −71.49, FY2025 −56.73, FY2026 −18.75 — workbook PBT/PAT equal standalone (pre-JV) every year. | Explained and verified |
| 6 | Exceptional items in Other Income | FY2017: 408.27−40.15=368.12 ✓; FY2018: 299.65+824.08=1,123.73 ✓; FY2024: 250.71+426.81=677.52 ✓ (all = workbook). | Explained and verified |
| 7 | Pre-GST excise (FY2017–18 Sales) | Gross AR 8,050.02/9,618.31 less excise = workbook 7,543.04/9,509.45 ✓. | Explained and verified |
| 8 | FY2022 Sales (workbook 14,214.58 vs AR face 14,180.81) | AR note total incl. scrap/incentives = 14,214.58 (AR2022-23 note); Screener CO uses face 14,181. Cell discriminates for SA via Screener presentation choice. | Explained but partially verified (presentation-dependent) |

**Incomplete years:** AR pair transcription is selective (not all 14 items × 10 years for both bases). FY2017 CO is now covered for the discriminating items (PBT/PAT/Total/Other Equity/Investments). Remaining non-discriminating items rely on Screener where ARs were not transcribed — disclosed, not hidden.

## 5. D-1 conclusion

**`VERIFIED_STANDALONE`** — confirmed independently. Basis: 47/47 discriminating cells (reproduced from the CSV), 27 of them discriminated directly by audited AR statements, FY2017 consolidated gap now closed by primary extraction, JV-share absence in workbook PBT/PAT in all 10 years, and every material discrepancy either verified or explicitly downgraded above (items 2 and 8 partially verified — neither can reverse the conclusion, since both still point at the standalone display). No cell in any year requires a consolidated explanation. Caveat retained: 20 discriminating cells rest on Screener discrimination without a transcribed AR pair.

## 6. D-6 audit

### 6.1 Workbook row references (read directly from Data Sheet XML)

| Item | Phase 1 report / Decision Log | D-6 report claimed | **Actual (verified)** |
|---|---|---|---|
| Equity Share Capital | row 57 | row 64 ❌ | **row 57** (row 64 = Investments) |
| Reserves | row 58 | — | row 58 ✓ |
| Borrowings | row 59 | — | row 59 ✓ |
| No. of Equity Shares | row 70 | row 70 ✓ | **row 70** ✓ |
| New Bonus Shares | row 71 | — | row 71 |
| Face value | row 72 | row 71 ❌ | **row 72** |

D-6 doc corrected accordingly (see §8). Values themselves were transcribed correctly; only row labels were wrong.

### 6.2 FY2019 — `VERIFIED_BUYBACK`

Primary documents re-checked: NALCO letter 10 Dec 2018 to BSE/NSE (Reg. 11; tendering 13–28 Nov 2018; Public Announcement 15 Oct 2018; Letter of Offer 6 Nov 2018) extinguishing 6,73,11,386 × ₹5 shares; enclosed NSDL confirmation (qty 67,311,386, 07/Dec/2018); audited AR2018-19 Note 17.1 reconciliation (1,93,29,28,884 → "Buy-back of shares (6,73,11,386)" → 1,86,56,17,498) explicitly calling it a buyback. Reconciliation: **1,932,928,884 − 67,311,386 = 1,865,617,498** ✓. Explicit buyback evidence, not merely extinguishment.

### 6.3 FY2021 — `VERIFIED_BUYBACK`, with transcription correction

Primary document re-read 2026-12-23 (NALCO letter dated **18 Mar 2021**, `…/2021/03/Extinguishment-of-Shares.pdf`, p1–p3): extinguishes 2,89,85,711 shares of ₹5 under Reg. 11 (Buyback Regulations); tendering 25 Feb–10 Mar 2021; NSDL Annexure-A (18 Mar 2021, qty 28,985,711). Reconciliation table as printed:

| | Shares | Share capital (₹) |
|---|---|---|
| Before | 186,56,17,498 | 932,80,87,490 |
| Extinguished | 2,89,85,711 | 14,49,28,555 |
| **Post (as printed in filing)** | 183,66,31,787 | 91,83,158,935 |

Digit check against the primary document: the filing's string `91,83,158,935` uses nonstandard comma grouping, but its digits are exactly 9,183,158,935 — which equals 1,836,631,787 × ₹5. The Phase 1B D-6 report transcribed it as `₹91,83,15,935` (918,315,935), dropping a digit (a factor-of-ten shortfall preserved only in the parenthetical). **Corrected figure: ₹9,183,158,935 = ₹918.32 crore** (properly grouped ₹9,18,31,58,935), consistent with workbook Equity Share Capital ₹918.32cr and with Before − Extinguished (9,328,087,490 − 144,928,555 = 9,183,158,935 ✓). Reconciliation: **1,865,617,498 − 28,985,711 = 1,836,631,787** ✓. Explicit buyback evidence (Reg. 11 letter, "Equity Shares bought back", NSDL Annexure-A), not merely extinguishment.

## 7. D-6 classifications

| Reduction | Classification | Reconciliation |
|---|---|---|
| FY2019 −67,311,386 | **`VERIFIED_BUYBACK`** | 1,932,928,884 − 67,311,386 = 1,865,617,498 |
| FY2021 −28,985,711 | **`VERIFIED_BUYBACK`** | 1,865,617,498 − 28,985,711 = 1,836,631,787 |

## 8. Corrections made to Phase 1B documents (this audit)

**D-6 doc:** (1) Equity Share Capital row 64 → **row 57**; face value row 71 → **row 72** (rows 70 shares, 71 New Bonus Shares verified). (2) FY2021 post-buyback capital `₹91,83,15,935` → **₹9,183,158,935 (₹918.32cr)**, with filing-grouping note. (3) Audit correction note appended. No valid finding rewritten.

**D-1 doc:** (1) FY2022 Other Income downgraded from "explained" to **partially verified** (§4.4 wording corrected — Δ33.33 untraced in AR face). (2) FY2017 caveat updated: consolidated AR now extracted (JV −0.81; PBT 963.91; PAT 667.72), confirming standalone. (3) FY2021 Borrowings cell recharacterised: discriminating only via Screener; ARs make it identical-basis. (4) CSV `%g` display-rounding limitation and 27/47 AR-direct vs 20 Screener-only split disclosed. Conclusion `VERIFIED_STANDALONE` retained on the recomputed evidence.

**Summary doc:** D-1/D-6 wording aligned to the above; git-state line corrected (Phase 1B files are now committed locally at `f40fdd5`; this audit is uncommitted).

## 9. Remaining limitations

- 20 of 47 discriminating cells rely on Screener discrimination without a transcribed AR pair (AR transcription was selective by design).
- FY2022 Other Income ₹264.09cr standalone figure has no located AR-face source (Δ33.33 to AR face 297.42 unexplained).
- FY2022 Sales discrimination depends on Screener's SA note-total presentation vs CO face presentation.
- Comparison CSV `workbook_cr` display rounding (`%g`) prevents exact diff reproduction from displayed values (max ₹0.07cr); verdicts unaffected.
- The FY2019 extinguishment letter's closing table was image-only; counts are triple-stated in letter body, NSDL annexure, and audited Note 17.1.

## 10. Phase 2 status

`PHASE 2 = NOT STARTED` · `PHASE 2 AUTHORIZATION = NOT GRANTED`. Formal D-1/D-6 resolution still requires user-approved Decision Log updates (exact proposed text: `PHASE1B1_PROPOSED_DECISION_UPDATES.md`) plus separate explicit Phase 2 authorisation. D-6 verification does not independently authorise Phase 2.
