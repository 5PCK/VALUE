# Decision Log — VALUE (NSE Value Investing Analysis System)

**Source of decisions:** User approval of the Phase 1 verification pass (Workbook: `Natl. Aluminium.xlsx`, NATIONAL ALUMINIUM COMPANY LTD).
**Related documents:** [`PHASE1_WORKBOOK_INSPECTION.md`](PHASE1_WORKBOOK_INSPECTION.md) (§17–§21 contain the verified findings these decisions rest on).
**Gate rule (user instruction):** Phase 2 (metric dictionary) must not begin until **D-1 is resolved** *and* the user explicitly authorises it. **Updated 2026-12-23:** D-1 is now resolved for the National Aluminium workbook (subject to its documented limitations) and D-6 is resolved. **Updated 2026-12-24 (PDA-6):** Phase 2 **was** separately explicitly authorised and is **completed** (Metric Dictionary MD-VALUE v1.1, Phase 2.1 corrections, independent audit 2026-12-23); the corrected dictionary was then **approved and frozen as MD-VALUE v1.2** under PDA-1/PDA-2/PDA-4/PDA-5 (see freeze record below). **Phase 3 remains NOT AUTHORISED** — resolving D-1/D-6 or freezing the dictionary does not authorise Phase 3; Phase 3a requires a separate explicit user authorisation. No application code, no thresholds, original workbook untouched.

---

## D-1 — Statement basis of the National Aluminium workbook
- **Status:** ✅ **RESOLVED — `VERIFIED_STANDALONE`** (this workbook only; applied 2026-12-23 per user approval of the Phase 1B/1B.1 investigation — see `docs/research/PHASE1B1_INDEPENDENT_AUDIT.md` and `PHASE1B1_PROPOSED_DECISION_UPDATES.md`)
- **Scope (strict):** NATIONAL ALUMINIUM COMPANY LTD, workbook `uploads/Natl. Aluminium.xlsx`, annual periods FY2017–FY2026 only. This finding must **not** be generalised to other companies or future workbooks; every future dataset must record its own basis.
- **Evidence:** 140 item-years compared (workbook vs Screener standalone/consolidated vs audited annual-report standalone/consolidated). Of these, 47 observations discriminate between the bases: **47 matched standalone and 0 matched consolidated**; 93 observations were identical across the two bases. Workbook PBT/PAT exclude the consolidated-only joint-venture share line in all 10 years. This is **high-confidence standalone identification for this workbook**, not proof that every individual workbook cell has been independently verified against an annual report.
- **Evidence limitations (preserved, not blockers):**
  - Only **27 of the 47** discriminating observations had direct annual-report corroboration; the remaining **20 relied on Screener comparisons** and were not individually corroborated against annual-report figures.
  - **FY2022 Other Income remains unexplained** (Δ₹33.33cr to the annual-report face; *partially verified*).
  - **FY2022 Sales remains presentation-dependent.**
  - Verification was by documentary cross-check against audited annual reports (the §21 D-1 resolution path), not by any basis field in the workbook (none exists) or any recorded download-workflow selection (none recorded). Do **not** infer any future workbook's basis from Screener's general default behaviour.
- **Application policy (adopted, unchanged):** (1) consolidated is the preferred default; (2) standalone is permitted as an explicitly identified alternative; (3) never automatically fall back between the two bases; (4) never mix standalone and consolidated data (or bases across periods); (5) record the actual basis for every imported dataset; (6) a future dataset whose basis cannot be verified must remain explicitly marked `UNVERIFIED`, never assumed.
- **Design requirement — unknown basis must be explicit, not blocking (unchanged, applies to future datasets):**
  - An unknown statement basis must be represented **explicitly** in imported data and in every report/metric output derived from it (e.g. `BASIS: UNVERIFIED`), so a reader can never mistake the basis for a confirmed one.
  - An unknown basis must **not silently prevent** otherwise valid workbook import: a workbook whose basis is unverified is still imported, validated, and stored — with the unverified status attached.
  - An unknown basis must **not silently prevent** otherwise valid metric calculations: calculations may proceed on the imported figures, provided the unverified-basis status travels with the results and is visible wherever they are shown. What an unknown basis prohibits is *cross-basis mixing* and *basis-specific claims* (e.g. presenting a figure as consolidated), not calculation itself.
  - If a basis later becomes verified (by a defensible method, §21 D-1 resolution path), the recorded status is updated for that dataset — figures are not silently re-labelled.

## D-2 — Capital employed definition
- **Status:** ✅ **APPROVED WITH CONDITIONS**
- **Decision:** `Equity + Reserves + Borrowings` (Data Sheet rows 57+58+59) is allowed **only as a separately named alternative** capital-employed basis. It is **not** a substitute for the original application definition `Total Assets − Current Liabilities`.
- **Original definition:** remains **INSUFFICIENT DATA** for this workbook (no current-liabilities field exists; `Other Liabilities` r60 is an undifferentiated bucket and must not be relabelled as current liabilities).
- **Labelling condition:** any output using the alternative must name it as such (e.g. "Capital employed (Equity+Reserves+Borrowings basis)") and must be distinguishable from the original definition wherever displayed.

## D-3 — EBIT definition for application ROCE
- **Status:** ✅ **APPROVED — AS CORRECTED 2026-12-24 (PDA-1, explicit user approval)**
- **Decision (current):** Application EBIT **excludes** Other Income and is **before** Interest: `EBIT = Operating Profit − Depreciation` (= `PBT + Interest − Other Income`).
- **Why corrected:** workbook Operating Profit is derived before Depreciation, Interest and Other Income (`PBT = Operating Profit + Other Income − Depreciation − Interest`, exact 10/10 years), so the original formula subtracted Interest twice. The correction preserves D-3's exclude-Other-Income intent and removes the double-count. (Natl. Aluminium FY2022: EBIT ₹3,713.91 cr, ROCE 31.80%.)
- **Comparison condition (unchanged):** Screener's alternative (`Profit before tax + Interest`, which includes Other Income) is shown **separately for comparison only**. The application formula must never be silently changed to match Screener.
- **Superseded text (history only — do not implement):** the original D-3 read `Operating Profit (derived) − Depreciation − Interest`. Its verified consequence (NICL FY2020): application EBIT −46.34 vs Screener EBIT +231.98 (₹ crore) — the entire gap is Other Income (272.58) less Interest (5.74), which is precisely the double-counted Interest this correction removes.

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
- **Status:** ✅ **RESOLVED — both reductions `VERIFIED_BUYBACK`** (applied 2026-12-23 per user approval; evidence: `docs/research/D6_SHARE_COUNT_INVESTIGATION.md`, independently audited in `PHASE1B1_INDEPENDENT_AUDIT.md` §6–§7)
- **FY2019 reduction — `VERIFIED_BUYBACK`:** −67,311,386 shares. Reconciliation: **1,932,928,884 − 67,311,386 = 1,865,617,498**. Evidence: company extinguishment letter to BSE/NSE dated 10 Dec 2018 (SEBI Buy-Back Regulations 2018, Regulation 11), NSDL confirmation dated 07 Dec 2018, and audited FY2018–19 annual report (Note 17.1 reconciliation explicitly labelling "Buy-back of shares"). Post-buyback Equity Share Capital ₹932.81cr.
- **FY2021 reduction — `VERIFIED_BUYBACK`:** −28,985,711 shares. Reconciliation: **1,865,617,498 − 28,985,711 = 1,836,631,787**. Evidence: company extinguishment letter dated 18 Mar 2021 (Regulation 11) and NSDL Annexure-A. Corrected post-buyback share capital **₹9,183,158,935 = ₹918.32cr** (= 1,836,631,787 × ₹5; = ₹9,328,087,490 − ₹144,928,555; the filing prints the figure with nonstandard grouping — digits verified).
- Face value **₹5 constant throughout**; both reductions were buybacks on explicit documentary evidence (not extinguishment alone).
- **Workbook Data Sheet rows (audit-verified):** Equity Share Capital **row 57**; No. of Equity Shares **row 70**; New Bonus Shares **row 71** (empty throughout); Face Value **row 72**.

## D-7 — Units
- **Status:** ✅ **APPROVED WITH CONDITIONS**
- **Decision:** Use **₹ crore** as the working unit for this workbook, based on its internal consistency and the `shares × face value = equity share capital` check (verified exact, 10/10 years).
- **Conditions:** unit validation must be **retained at import** for every future workbook; do **not** assume all future company workbooks use the same unit.

## D-8 — Reporting-period concepts
- **Status:** ✅ **APPROVED**
- **Decision:** FY2026 annual (31 Mar 2026), September 2026 quarterly (30 Sep 2026), and Trailing TTM (P&L sheet column L = sum of Dec-2025…Sep-2026 quarters) are **three distinct reporting-period concepts**. Never mix them.

---

## Phase 1 final status: **ACCEPTED** (D-1 and D-6 resolved 2026-12-23 — see below)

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
| Supporting: Historical share count (r70) | Data **READY**; interpretation **RESOLVED** — both reductions `VERIFIED_BUYBACK` (D-6) |
| Statement basis (all metrics) | **`VERIFIED_STANDALONE`** for this workbook only (D-1, FY2017–FY2026 annual; limitations preserved in D-1) |

**Next gate:** (1) D-1 is now resolved for this specific workbook, subject to the documented limitations in D-1. (2) D-6 is resolved. (3) **Phase 2 was separately explicitly authorised and is completed** — Metric Dictionary MD-VALUE v1.1 (Phase 2, 2026-12-23), Phase 2.1 audit corrections, and the independent audit (2026-12-23, verdict PASS WITH CONDITIONS). (4) **The dictionary is APPROVED AND FROZEN as MD-VALUE v1.2** under the PDA decision resolution of 2026-12-24 (see freeze record below). (5) **Phase 3 remains NOT AUTHORIZED.** Freeze approval does **not** authorise Phase 3/3a; a separate explicit user authorization is still required before any implementation begins. D-6 verification does not bypass this gate. For any future dataset with an unverified basis, per the D-1 design requirement the unverified status is carried explicitly in imported data and reports and does not silently block valid imports or calculations. No code, thresholds, importer, schema or UI have been created. Original workbook unmodified.

---

## PDA decision resolution — 2026-12-24 (explicit user decisions)

Authority: user-approved decisions PDA-1…PDA-6 dated 2026-12-24 (documented in the decision-resolution brief). These are explicit user decisions, not agent recommendations. Scope: decision resolution and documentation only — **no Phase 3 implementation authorised**.

| PDA | Decision | Effect recorded here |
|---|---|---|
| PDA-1 | **APPROVED** | D-3 corrected to `EBIT = Operating Profit − Depreciation` (see D-3 above); dictionary §6/§14 aligned; Screener `PBT + Interest` remains comparison-only |
| PDA-2 | **APPROVED CONDITIONALLY** | Metric Dictionary frozen as **MD-VALUE v1.2** after PDA-1/PDA-4/PDA-5 + errata applied and verified — see freeze record below |
| PDA-3 | **DEFERRED** | Quarterly-basis investigation **not commissioned**. Quarterly basis remains `UNKNOWN/UNVERIFIED`; TTM inherits the uncertainty; no quarterly/TTM ratios in Phase 3a; no quarterly figure may be represented as basis-verified. Reconsider only when quarterly/TTM presentation is separately scoped and authorised |
| PDA-4 | **APPROVED** | Reconciliation tolerance units pinned in dictionary §10.4: V1–V4/V6 in ₹ crore (u = ₹0.01 crore); V5 converted to ₹ with u = ₹100,000 (k = 1 bound ₹50,000); AvgCE/AvgEq exact internally, round only the final display |
| PDA-5 | **APPROVED** | Three rulings pinned: (A) present-but-negative Sales/Borrowings ⇒ `VALID_WITH_WARNING` + input shown (reconciliation failure overrides); (B) metric status reflects its own inputs only — dataset caveats disclosed, not auto-downgrading; (C) duplicate `(dataset, period, concept)` ⇒ whole dataset version rejected, never merged. Acceptance tests: dictionary §15.3 |
| PDA-6 | **APPROVED** | Stale Phase-2 gate wording corrected (header and "Next gate" above); no unrelated historical decision altered |
| PDA-7 | **APPROVED** | Task 6 / Task 7 ownership boundary for metric status, PDA-5A and PDA-5B (see PDA-7 below) |
| PDA-8 | **APPROVED — explicit new policy decision (not frozen Dictionary text)** | V5 failure ⇒ dataset unit claim unverified; no metric presented as VALID (see PDA-8 below) |

### PDA-2 freeze record

- **Specification:** `docs/METRIC_DICTIONARY.md`, **MD-VALUE v1.2**, frozen **2026-12-24**.
- **Status:** APPROVED AND FROZEN as the calculation specification for a future implementation phase.
- **SHA-256:** `90d791f57e7287665a1deded9ea7476cb011c34df85d5229ba6d810084b16aac` — over `docs/METRIC_DICTIONARY.md` as frozen (MD-VALUE v1.2, 2026-12-24). Any later hash mismatch means the text is no longer the frozen v1.2.
- **Conditions discharged:** PDA-1 (D-3 correction), PDA-4 (units/exact averages), PDA-5 (status/duplicate rulings + tests), errata F-3 (dangling §8 references → §13) and F-7 (§5.G tiny-base wording), plus the §14.3 FY2018 display-rounding erratum recorded therein — all applied and verified before freezing (34 examples recalculated; V5 dimensional conversion verified against the workbook).
- **Phase 3 remains NOT AUTHORISED.** A Phase 3a implementation (importer + annual kernel only) requires a separate explicit user authorisation.

---

### PDA-7 — Task 6 / Task 7 status-and-disclosure ownership boundary

- **Status:** ✅ **APPROVED** (2026-12-24, explicit user decision R-1). This entry records the approved ownership interpretation for the Task 6 / Task 7 split. It amends neither the frozen Metric Dictionary (MD-VALUE v1.2) nor the Phase 3a Addendum, and it authorises no implementation by itself.
- **Task 6 (`metrics/`, Addendum §9 step 6) owns:** the six annual metric calculators as pure functions (inputs → value, status, reasons, disclosures); metric-level status assignment; reason codes; mandatory per-metric disclosures (D-2 alternative-basis label, D-3 formula disclosure, D-4 single-line label + composition disclosure, D-5 non-equivalence disclosure, D-1 basis tag, D-7 unit tag); the §11 traceability payload each calculator produces; **PDA-5A** (present-but-negative Sales/Borrowings ⇒ `VALID_WITH_WARNING` with the input shown — Dictionary §§4.F, 8.E, as a metric-level status rule); and the **§10.4 reconciliation consequences** for dependent metrics (MISMATCH / NOT_EVALUABLE ⇒ `INSUFFICIENT_DATA` with `RECONCILIATION_MISMATCH` / `RECONCILIATION_NOT_EVALUABLE`; ROUNDING ⇒ calculable `VALID_WITH_WARNING` with `RECONCILIATION_ROUNDING`), per Dictionary §10.4.5–7 and the PDA-8 dependency table.
- **Task 7 (`core/status.py`, Addendum §9 step 7) owns exclusively:** PDA-5B dataset-caveat records and their attachment as disclosures to metric results (e.g. the Addendum §7 FY2022 U10 fixture: the metric keeps its own status with the caveat visibly attached — T-PDA5-B1/B2). Task 7 attachment **never changes metric status** (Dictionary §10.3, PDA-5B: dataset caveats "do not automatically downgrade a metric whose own inputs are unaffected").
- **Wording conflict disclosed (not silently resolved by editing the Addendum):** Addendum §9 step 7 describes Task 7 as "`core/status.py`: PDA-5A/B rules incl. §7 caveat attachment", grouping PDA-5A and PDA-5B together under Task 7. PDA-7 records the approved R-1 ownership interpretation — PDA-5A sits in Task 6 because Dictionary §§4.F/8.E specify it as a per-metric status rule, and only PDA-5B caveat attachment sits in Task 7 — **without silently rewriting the Addendum**. The Addendum text is left as-is; this Log entry is the record of which reading governs implementation. The frozen Dictionary's calculation and status rules are unaffected either way.
- **Excluded from both tasks:** automatic tiny-base/extreme-value classification. Triggers W1–W4 remain **UNRESOLVED** (Dictionary §§10.6, 13; U15); neither task may emit an automatic classification, and no metric status may depend on one. Manually documented example notes (e.g. FY2021 PAT) remain permitted only as labelled manual notes, never generalised into rules.
- **Source anchors:** Addendum §9 steps 6–7 (with the step-7 conflict noted above); Dictionary §§3.8, 4.F, 8.E, 10.2–10.6, 11, 15.3 (T-PDA5-A1/A2/A3 → Task 6; T-PDA5-B1/B2 → Task 7).

---

### PDA-8 — V5 failure: unverified-unit policy (new policy decision)

- **Status:** ✅ **APPROVED — explicitly adopted as a NEW policy decision, not as frozen Dictionary text** (2026-12-24, explicit user decision R-4). Frozen anchors: Dictionary §10.1 V5 row ("failure ⇒ unit claim unverified at dataset level"), §10.2 ("any failure ⇒ result not shown as VALID"; "same dataset/basis/unit for all inputs in one calculation"), and Addendum §3.7 ("V5 failure ⇒ unit claim unverified at dataset level (dictionary §10.1), never silent rescaling"). This entry pins the metric-level presentation consequence those texts leave implicit; it does not amend MD-VALUE v1.2 or the Addendum.
- **Rule:**
  1. V5 **MISMATCH** or **NOT_EVALUABLE** for a dataset version ⇒ that dataset version's **unit claim is unverified**. No silent rescaling of any input is permitted (Addendum §3.7).
  2. **No metric** computed from that dataset version may be presented as **VALID**.
  3. A metric that would otherwise be VALID becomes **`VALID_WITH_WARNING`**, carrying an explicit **unverified-unit disclosure** and the **V5 result (outcome, diff, bound) as trace evidence** (Dictionary §11: unit, validation status, and reason codes travel with every result).
  4. A metric already `INSUFFICIENT_DATA`, `UNDEFINED`, or `NOT_MEANINGFUL` on its own grounds **retains that status unchanged**.
  5. Reconciliation-failure reason codes (`RECONCILIATION_MISMATCH` / `RECONCILIATION_NOT_EVALUABLE`) apply to a metric **only where the approved dependency condition below is met** (Dictionary §10.4.5–6); V5 failure alone never attaches those codes to a metric.
  6. V5 **ROUNDING** (within the ₹50,000 bound, Dictionary §10.4.4; PDA-4) is **trace-only** for metrics and does not downgrade any metric status — V5 is a dataset-wide unit gate (below), not a metric dependency, so §10.4.7's ROUNDING consequence attaches to no metric via V5.
- **Approved dependency table (§10.4.5/6 consequences, per period unless stated):**

  | Metric result | Reconciliation dependencies |
  |---|---|
  | Revenue growth / CAGR | none — no reconciliation dependency |
  | Total PAT growth | V2 current year and prior year; all years in window for CAGR |
  | ROCE | V1 current year; V3a current year and prior year |
  | ROE | V2 current year; V3a current year and prior year |
  | Borrowings-to-equity (single-line) | V3a current year |
  | Operating cash flow (display) | V4 current year |
  | Annual cash conversion | V2 and V4, current year |
  | Cumulative cash conversion | V2 and V4 for every year in the window |
  | — | V3b / V3c: no metric dependency — **inference adopted under R-4** (not frozen text) |
  | — | V5: separate dataset-wide unit gate (rule above), not a metric reconciliation dependency |

- **Cumulative-window rule:** a missing calendar year inside a cumulative window ⇒ that window result `INSUFFICIENT_DATA` with its own missing-input reason; V2 or V4 MISMATCH / NOT_EVALUABLE in **any** window year ⇒ the §10.4.5/6 consequence for the window result; ROUNDING in any window year ⇒ calculable `VALID_WITH_WARNING` (conditions as approved under R-4).
- **What PDA-8 is not:** not a threshold, score, or quality rule (cf. Dictionary §13); not a licence to rescale units; not a change to V5's bound, k, u, or ₹ conversion (PDA-4, Dictionary §10.4.4 — unchanged).
