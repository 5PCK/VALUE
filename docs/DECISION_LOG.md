# Decision Log — VALUE (NSE Value Investing Analysis System)

**Source of decisions:** User approval of the Phase 1 verification pass (Workbook: `Natl. Aluminium.xlsx`, NATIONAL ALUMINIUM COMPANY LTD).
**Related documents:** [`PHASE1_WORKBOOK_INSPECTION.md`](PHASE1_WORKBOOK_INSPECTION.md) (§17–§21 contain the verified findings these decisions rest on).
**Gate rule (user instruction):** Phase 2 (metric dictionary) must not begin until **D-1 is resolved** *and* the user explicitly authorises it. No application code, no thresholds, original workbook untouched.

---

## D-1 — Statement basis of the National Aluminium workbook
- **Status:** ⏳ **PENDING — `UNVERIFIED`, blocking for Phase 2**
- **Decision:** Keep the basis `UNVERIFIED` until a defensible verification method is established and applied. Do **not** infer consolidated from Screener's general default behaviour.
- **Why it cannot be confirmed from this workflow (user-confirmed, recorded in this update):**
  1. The Screener Excel workbook itself contains **no field identifying consolidated vs standalone** (verified in Phase 1: no basis label exists anywhere in the file — §5 of the inspection report).
  2. The user's download workflow **does not provide a confirmed basis selection** (no recorded toggle choice accompanies this file).
  3. Therefore no evidence available at import time can determine this workbook's basis. Screener's general preference for consolidated numbers is *not* evidence about this download and must not be used as a substitute.
- **Application policy (adopted):** (1) consolidated is the preferred default; (2) standalone is an explicit alternative; (3) never automatically fall back between the two; (4) never mix bases across periods; (5) record the actual basis for every imported dataset; (6) if a workbook's basis cannot be verified, flag it rather than assuming.
- **Design requirement — unknown basis must be explicit, not blocking:**
  - An unknown statement basis must be represented **explicitly** in imported data and in every report/metric output derived from it (e.g. `BASIS: UNVERIFIED`), so a reader can never mistake the basis for a confirmed one.
  - An unknown basis must **not silently prevent** otherwise valid workbook import: a workbook whose basis is unverified is still imported, validated, and stored — with the unverified status attached.
  - An unknown basis must **not silently prevent** otherwise valid metric calculations: calculations may proceed on the imported figures, provided the unverified-basis status travels with the results and is visible wherever they are shown. What an unknown basis prohibits is *cross-basis mixing* and *basis-specific claims* (e.g. presenting a figure as consolidated), not calculation itself.
  - If a basis later becomes verified (by a defensible method, §21 D-1 resolution path), the recorded status is updated for that dataset — figures are not silently re-labelled.
- **Resolution path (future, not yet authorised):** establish a defensible verification method (e.g. a recorded basis selection made at download time, or documentary cross-check against annual-report figures for the same periods) and apply it to this workbook. Until then D-1 remains pending and Phase 2 remains blocked.

## D-2 — Capital employed definition
- **Status:** ✅ **APPROVED WITH CONDITIONS**
- **Decision:** `Equity + Reserves + Borrowings` (Data Sheet rows 57+58+59) is allowed **only as a separately named alternative** capital-employed basis. It is **not** a substitute for the original application definition `Total Assets − Current Liabilities`.
- **Original definition:** remains **INSUFFICIENT DATA** for this workbook (no current-liabilities field exists; `Other Liabilities` r60 is an undifferentiated bucket and must not be relabelled as current liabilities).
- **Labelling condition:** any output using the alternative must name it as such (e.g. "Capital employed (Equity+Reserves+Borrowings basis)") and must be distinguishable from the original definition wherever displayed.

## D-3 — EBIT definition for application ROCE
- **Status:** ✅ **APPROVED**
- **Decision:** Application EBIT **excludes** non-operating Other Income: `Operating Profit (derived) − Depreciation − Interest`.
- **Comparison condition:** Screener's alternative (`Profit before tax + Interest`, which includes Other Income) is shown **separately for comparison only**. The application formula must never be silently changed to match Screener.
- **Verified consequence (NICL FY2020):** application EBIT −46.34 vs Screener EBIT +231.98 (₹ crore) — the entire gap is Other Income (272.58) less Interest (5.74).

## D-4 — Debt-to-equity labelling
- **Status:** ✅ **APPROVED WITH CONDITIONS**
- **Decision:** The only approved label is **"Borrowings-to-equity (single-line)"** using `Borrowings` (r59) ÷ (Equity Share Capital r57 + Reserves r58).
- **Disclosure condition:** every presentation must state that the underlying `Borrowings` field **has not been verified as total interest-bearing debt** (no composition, no ST/LT split in the workbook; Interest÷Borrowings ranged 3.6%–166.8%).
- **Prohibition:** do not represent this as a fully verified conventional debt-to-equity ratio.

## D-5 — ROE numerator/denominator and FY2017 handling
- **Status:** ✅ **APPROVED WITH CONDITIONS**
- **Decision:** `Total PAT (Net profit, r30) ÷ Average total equity (r57+r58)` is allowed, with clear disclosure that it is **not equivalent to owner-attributable ROE** (no attributable-PAT or NCI field exists in this workbook).
- **FY2017 condition:** average-equity ROE for FY2017 is **INSUFFICIENT DATA** because opening equity (31 Mar 2016) is unavailable. **Do not substitute closing equity** and present it as an average-based ROE. (Averages exist FY2018–FY2026 only.)

## D-6 — Share-count reductions FY2019 & FY2021
- **Status:** ✅ **APPROVED** (investigation authorised)
- **Decision:** External verification of both reductions is authorised using annual reports and corporate filings:
  - FY2018→FY2019: 1,932,928,884 → 1,865,617,498 shares (−67,311,386; −3.48%)
  - FY2020→FY2021: 1,865,617,498 → 1,836,631,787 shares (−28,985,711; −1.55%)
  Face value ₹5 constant throughout; `New Bonus Shares` (r71) empty throughout.
- **Prohibition:** classify **neither** event as a buyback (or any other specific corporate action) until documentary evidence supports that conclusion. Until verified: no per-share calculations (EPS etc.) from this series; step-downs recorded as unexplained.

## D-7 — Units
- **Status:** ✅ **APPROVED WITH CONDITIONS**
- **Decision:** Use **₹ crore** as the working unit for this workbook, based on its internal consistency and the `shares × face value = equity share capital` check (verified exact, 10/10 years).
- **Conditions:** unit validation must be **retained at import** for every future workbook; do **not** assume all future company workbooks use the same unit.

## D-8 — Reporting-period concepts
- **Status:** ✅ **APPROVED**
- **Decision:** FY2026 annual (31 Mar 2026), September 2026 quarterly (30 Sep 2026), and Trailing TTM (P&L sheet column L = sum of Dec-2025…Sep-2026 quarters) are **three distinct reporting-period concepts**. Never mix them.

---

## Phase 1 final status: **ACCEPTED, subject to D-1**

| Metric | Readiness after decisions |
|---|---|
| Revenue growth (`Sales` r17) | **READY** |
| Profit growth (`Net profit` r30) | **READY WITH LIMITATIONS** — total PAT basis disclosed; tiny-base flagging required (FY2021 +840.12%) |
| ROCE | Application EBIT approved (D-3). Capital employed: original Total Assets − CL definition **INSUFFICIENT DATA**; named alternative (Eq+Res+Borrowings) approved with conditions (D-2). Screener variant comparison-only |
| ROE | **READY WITH LIMITATIONS** — total-PAT/average-total-equity with non-equivalence disclosure; FY2017 = insufficient data (D-5) |
| Debt-to-equity | **READY WITH LIMITATIONS** — only as "Borrowings-to-equity (single-line)" with unverified-composition disclosure (D-4) |
| Operating cash flow + conversion | **READY** |
| Supporting: Depreciation (r26) | **READY** |
| Supporting: Capital expenditure | **INSUFFICIENT DATA** (no such field; investing CF must not be relabelled) |
| Supporting: Historical share count (r70) | Data **READY**; interpretation **UNRESOLVED** pending D-6 external verification |
| Statement basis (all metrics) | **UNVERIFIED — D-1 pending** |

**Next gate:** Phase 2 remains blocked until (a) a defensible verification method for D-1 is established and applied to this workbook (the workbook contains no basis field and the download workflow provides no confirmed selection — see D-1), **and** (b) the user explicitly authorises Phase 2 to begin. In the meantime, per the D-1 design requirement, an unverified basis is carried explicitly in imported data and reports and does not silently block valid imports or calculations. No code, thresholds, or metric dictionary have been created. Original workbook unmodified.
