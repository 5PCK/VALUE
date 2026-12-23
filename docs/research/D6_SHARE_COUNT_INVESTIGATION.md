# D-6 — Share-count reductions investigation (Phase 1B)

**Date:** 2026-12-23 · **Status:** evidence only — no classification is applied to project data by this document alone; it proposes classifications for user decision.
**Workbook source:** `uploads/Natl. Aluminium.xlsx`, Data Sheet row 70 (No. of Equity Shares), face value ₹5 constant (row 72).

## 1. Observed reductions

| FY ending | Shares (workbook) | Change |
|---|---|---|
| 2017-03-31 | 1,932,928,884 | — |
| 2018-03-31 | 1,932,928,884 | 0 |
| 2019-03-31 | 1,865,617,498 | **−67,311,386** |
| 2020-03-31 | 1,865,617,498 | 0 |
| 2021-03-31 | 1,836,631,787 | **−28,985,711** |
| 2022–2026 | 1,836,631,787 | 0 |

Equity Share Capital (row 57) moves consistently: ₹966.46cr → ₹932.81cr (FY2019) → ₹918.32cr (FY2021); 67,311,386 × ₹5 = ₹33.66cr (≈33.65 shown, rounding), 28,985,711 × ₹5 = ₹14.49cr. No other movement.

## 2. Reduction 1 — FY2019: −67,311,386 shares

**Official evidence (all exact):**

1. **NALCO extinguishment letter to BSE/NSE, 10 Dec 2018** (`https://nalcoindia.com/wp-content/uploads/2018/12/LETTERDTD10122018.pdf`, listed on NALCO's official announcements page as "Completion of Extinguishment of Shares"): "the Company has extinguished **6,73,11,386** fully paid up Equity Shares of Rs.5/- each (in dematerialised form)" under Regulation 11, SEBI Buy-Back Regulations 2018; tendering period 13–28 Nov 2018; Public Announcement 15 Oct 2018, Letter of Offer 6 Nov 2018. NSDL confirmation enclosed (quantity 67,311,386, executed 07/Dec/2018).
2. **Audited annual report AR2018-19, Note 17.1 reconciliation** (PDF p172, printed p170): opening 1,93,29,28,884 → "Buy-back of shares **(6,73,11,386)**" → closing 1,86,56,17,498; note 17.1(ii) states the company "bought back 6,73,11,386 number equity shares of ₹5 each" in 2018-19.
3. Corroboration: SEBI post-buyback public announcement (Dec 2018) and the tender-offer book size 6,73,11,386 (₹75/share, 13–28 Nov 2018).

Exact reconciliation: 1,932,928,884 − 67,311,386 = 1,865,617,498 ✓ workbook FY2019 count.

## 3. Reduction 2 — FY2021: −28,985,711 shares

**Official evidence (all exact):**

1. **NALCO extinguishment letter to BSE/NSE, Mar 2021** (`https://nalcoindia.com/wp-content/uploads/2021/03/Extinguishment-of-Shares.pdf`, official announcements page "Extinguishment of Shares"): extinguished **2,89,85,711** fully paid-up equity shares of ₹5 under Regulation 11; NSDL letter 18 Mar 2021; reconciliation Before 186,56,17,498 (₹932,80,87,490) → Extinguished 2,89,85,711 (₹14,49,28,555) → Post 183,66,31,787 (₹9,183,158,935; filing prints this with nonstandard grouping as "91,83,158,935" — digits verified = 1,836,631,787 × ₹5 = ₹918.32cr).
2. SEBI/kyc documents for the 2021 tender-offer buyback (max shares 2,89,85,711; 6.98% of paid-up capital) corroborate size and mechanism.

Exact reconciliation: 1,865,617,498 − 28,985,711 = 1,836,631,787 ✓ workbook FY2021 count.

## 4. Proposed classification (for user decision — NOT applied)

| Reduction | Proposed status | Basis |
|---|---|---|
| FY2019 −67,311,386 | `VERIFIED_BUYBACK` | Official extinguishment filing + audited Note 17.1 reconciliation, exact share-for-share |
| FY2021 −28,985,711 | `VERIFIED_BUYBACK` | Official extinguishment filing with pre/post reconciliation, exact |

No evidence of split/bonus/consolidation/cancellation in either year; counts only ever decreased via these two buybacks in FY2017–FY2026 (the 2016-17 buyback of 64,43,09,628 shares predates the workbook window and explains the FY2016→FY2017 capital drop to ₹966.46cr, also documented in AR2018-19 Note 17.1(ii)).

## 5. Remaining uncertainty

- The FY2019 closing reconciliation table in the 10-12-2018 letter was image-only in extraction; the share count is nonetheless stated identically in the letter body, the enclosed NSDL confirmation, and audited Note 17.1.
- Offer price/acceptance-ratio detail is not needed for classification and was not relied on.
- Neither reduction has been written into project data/import logic (Phase 1B prohibition); classification becomes effective only via a future decision-log update the user approves.

## 6. Audit corrections (Phase 1B.1, 2026-12-23)

Verified against the workbook Data Sheet XML and the primary extinguishment filing: (1) Equity Share Capital row corrected 64 → **57** (row 64 is Investments); face value row corrected 71 → **72** (row 71 is New Bonus Shares). (2) FY2021 post-buyback share capital corrected from ₹91,83,15,935 (digit dropped) to **₹9,183,158,935 = ₹918.32 crore** (= 1,836,631,787 × ₹5; = 9,328,087,490 − 144,928,555). See `PHASE1B1_INDEPENDENT_AUDIT.md` §6. No findings were otherwise changed.
