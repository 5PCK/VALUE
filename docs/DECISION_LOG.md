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
| PDA-9 | **APPROVED** | Metric status precedence ladder and input-provenance rules for Task 6 calculators (see PDA-9 below) |
| PDA-10 | **APPROVED** | Screener comparison ROCE recorded as a comparison-only trace sub-object within application ROCE; existence independent of numeric availability; deterministic missing-input precedence (see PDA-10 below) |
| PDA-11 | **APPROVED** | `VALID_WITH_WARNING` may carry an empty reasons tuple only when a warning label or disclosure explains the warning (see PDA-11 below) |
| PDA-12 | **APPROVED** | Production `MetricInputs` validates all V5 entries (exactly one annual V5 per extraction period); incomplete evidence handled only via pure `compute_v5_gate` (see PDA-12 below) |
| PDA-13 | **APPROVED WITH CONDITIONS** | Bound-snapshot provenance for the Task 6 builder; conditions in PDA-13 below are binding — policy approval only, reader modification requires separate explicit Gate D authorization |
| PDA-14 | **APPROVED** | Negative growth base ⇒ `NOT_MEANINGFUL` with absolute change and sign-flip label; PDA-5A label/disclosure only in that case (see PDA-14 below) |
| PDA-15 | **APPROVED** | CAGR intervening ≤0 year disclosed as path qualification; no status change, no automatic classification (see PDA-15 below) |
| PDA-16 | **APPROVED** | Operating-cash-flow display is a flow series; negative numeric OCF is valid displayed data, never floored/zero-filled (see PDA-16 below) |
| PDA-17 | **APPROVED** | Basis verification states VERIFIED/UNVERIFIED/DISPUTED; `BASIS_UNVERIFIED` co-attached for UNVERIFIED and DISPUTED as provenance only, never status-determining (see PDA-17 below) |
| PDA-18 | **APPROVED** | Exact Fraction-based non-CAGR division, precision-50 stored Decimal, negative-zero-safe tuple-constructed display, `places` contract per Task 1 (see PDA-18 below) |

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

---

### PDA-9 — Status precedence and input provenance

- **Status:** ✅ **APPROVED** (explicit user decision, 2026-12-24 — conversation-approved; this recording made under separate authorization). This entry records the approved policy. It amends neither the frozen Metric Dictionary (MD-VALUE v1.2) nor the Phase 3a Addendum, and it authorises no implementation by itself.
- **Approved wording:** *"Metric status determination order: (1) own-input insufficiency ⇒ INSUFFICIENT_DATA with primary reason MISSING_INPUT, or MISSING_OPENING_BALANCE where the missing point is an opening stock; the actual provenance (blank, formula-without-cached-value, type error, concept-not-found, ambiguous, duplicate, period-missing, cumulative-window gap) is preserved explicitly in InputTrace.presence and its observation/diagnostic references; a type error, ambiguous concept, or duplicate concept is never represented in trace as an ordinary blank. (2) Where relevant metric inputs are numeric, mathematical UNDEFINED/NOT_MEANINGFUL is retained over dependency MISMATCH/NOT_EVALUABLE. (3) Dependency MISMATCH ⇒ INSUFFICIENT_DATA + RECONCILIATION_MISMATCH; dependency NOT_EVALUABLE ⇒ INSUFFICIENT_DATA + RECONCILIATION_NOT_EVALUABLE only where metric inputs are numeric (otherwise rung 1 governs per Dictionary §10.4.6 parenthetical). (4) Dependency ROUNDING ⇒ calculable VALID_WITH_WARNING + RECONCILIATION_ROUNDING. (5) Metric warnings ⇒ VALID_WITH_WARNING. (6) PDA-8 V5 gate. (7) Otherwise VALID. Dependency outcomes subordinate to rungs 1–2 are trace-only. Rung-2 retention governs over a literal reading of Dictionary §10.4.5, because PDA-8 rule 4 (retention of INSUFFICIENT_DATA/UNDEFINED/NOT_MEANINGFUL) would otherwise be dead letter in the cases it names; §10.4.5 governs rung 3."*
- **Source anchors:** Dictionary §§3.8, 10.3, 10.4.5–7, 10.5, 14.3/14.4; PDA-8 (recorded above). Conflict C-1 (literal §10.4.5 vs PDA-8 retention) is resolved by the wording itself: retention governs at rung 2; frozen text unedited.

---

### PDA-10 — Screener comparison ROCE trace value

- **Status:** ✅ **APPROVED** (explicit user decision, 2026-12-24 — conversation-approved; this recording made under separate authorization). This entry records the approved policy. It amends neither the frozen Metric Dictionary (MD-VALUE v1.2) nor the Phase 3a Addendum, and it authorises no implementation by itself.
- **Approved wording:** *"Screener comparison ROCE, (PBT + Interest) over the same exact average capital employed (Dictionary §6.B/C), is computed in Task 6 and recorded as a comparison-only trace sub-object within the application ROCE result: distinctly labelled 'Screener ROCE (comparison-only)', never the application result, never substituted for it, and never a seventh user-facing metric. Whenever an application ROCE result is produced (including an INSUFFICIENT_DATA result), the result retains the `screener_comparison` trace sub-object — sub-object existence does not depend on numeric availability. The sub-object distinguishes existence from numeric availability: (a) if all comparison inputs are available and the denominator is valid, the sub-object is populated with its numeric value and its own status; (b) if opening capital employed is missing, the sub-object is retained with status INSUFFICIENT_DATA, reason MISSING_OPENING_BALANCE, and no numeric value; (c) if PBT or Interest is unavailable, the sub-object is retained with no numeric value and precise missing-input provenance for the unavailable point(s) in its trace — the comparison sub-object has status INSUFFICIENT_DATA, primary reason MISSING_INPUT, no numeric value, and precise missing-input provenance for each unavailable point; if the missing point is opening capital employed, use MISSING_OPENING_BALANCE instead; (d) if average capital employed is zero, the sub-object carries its own UNDEFINED status (Dictionary §6.E) with no numeric value; if average capital employed is negative, the sub-object carries its own NOT_MEANINGFUL status with no numeric value. Primary-reason precedence for simultaneous missing comparison inputs: the comparison sub-object has one primary reason while retaining every missing point with its provenance; (i) if opening capital employed is missing, the primary reason is MISSING_OPENING_BALANCE, even if PBT or Interest is also missing; (ii) otherwise, if PBT and/or Interest is missing, the primary reason is MISSING_INPUT; (iii) every unavailable point is preserved separately in the comparison input trace, including its exact presence classification and observation/diagnostic references; (iv) comparison status remains INSUFFICIENT_DATA whenever one or more required comparison inputs are missing; (v) this precedence applies only to the comparison sub-object, and application ROCE status and reasons remain independently determined under PDA-8/PDA-9. No new reason code is invented. In every case comparison status/reasons/value are trace-only: they never overwrite or alter the application result's value, status, or reasons, including where the comparison sub-object is INSUFFICIENT_DATA while the application result is computable, and vice versa. Application dependency status (V1 current, V3a current and prior, per PDA-8) applies independently under PDA-9: e.g. missing PBT or Interest makes V1 NOT_EVALUABLE and yields application INSUFFICIENT_DATA at rung 3 even though application EBIT (Operating Profit − Depreciation, R-5) is mathematically computable; a V1 MISMATCH with all inputs numeric likewise yields application INSUFFICIENT_DATA while the comparison numeric value remains recorded trace-only."*
- **Source anchors:** Dictionary §§6.A–C, 6.E, 6.F, 11; Addendum §9 step 6; PDA-8 dependency table; PDA-9 (approved above); R-5 helper.

---

### PDA-11 — Warning-only `VALID_WITH_WARNING` validation

- **Status:** ✅ **APPROVED** (explicit user decision, 2026-12-24 — conversation-approved; this recording made under separate authorization). This entry records the approved policy. It amends neither the frozen Metric Dictionary (MD-VALUE v1.2) nor the Phase 3a Addendum, and it authorises no implementation by itself.
- **Approved wording:** *"A VALID_WITH_WARNING result may carry an empty §10.5 reasons tuple if a warning label or disclosure explains the warning. Applicable §10.5 reason codes remain permitted alongside labels/disclosures; reasons are never required to be empty merely because a label exists. Empty reasons with neither warning label nor disclosure is invalid and is rejected at MetricResult construction. No §10.5 codes are invented."*
- **Source anchors:** Dictionary §§3.8, 10.5; PDA-9 rung 5. Conflict C-2 (§3.8 "neither alone suffices") resolved as recorded in the approved wording: status determined by PDA-9 rungs; empty reasons only with explanatory label/disclosure; frozen text unedited.

---

### PDA-12 — V5 completeness and gate

- **Status:** ✅ **APPROVED** (explicit user decision, 2026-12-24 — conversation-approved; this recording made under separate authorization). This entry records the approved policy. It amends neither the frozen Metric Dictionary (MD-VALUE v1.2) nor the Phase 3a Addendum, and it authorises no implementation by itself.
- **Approved wording:** *"MetricInputs computes once, via the pure function compute_v5_gate over the snapshotted reconciliation index: v5_failure_evidence (ordered tuple of all V5 MISMATCH and NOT_EVALUABLE results), v5_gate_failed (non-empty failure tuple), v5_complete, missing_v5_periods, extra_v5_periods, dataset_asserted_unit (the Task 4 DatasetVersion assertion, verbatim and independent of the gate), and v5_rounding_evidence (trace-only). An empty failure tuple is never described as proof of unit verification. Production construction validates every reconciliation result with check_id == 'V5' — the invariant applies to all V5 entries, not only those relied on for the gate: each such result's period_concept must be exactly 'annual'; exactly one V5 result must exist for every period in extraction.periods; no V5 result may refer to a period outside extraction.periods; no duplicate V5 period is permitted, including duplicates whose period_concept differs. Any violation raises MetricInputError identifying the offending, missing, extra, or duplicate period and the invalid period concept where applicable. No production bypass parameter exists, and no invalid production instance is manufactured for tests; incomplete-evidence semantics are exercised only through the pure compute_v5_gate function, whose incomplete-evidence results never enter a production MetricInputs instance, never manufacture a production MetricInputs, and never reach any metric calculator. Absence of a V5 result is not a PDA-8 failure result. PDA-8's dataset-wide failure scope is unchanged."*
- **Source anchors:** Dictionary §§10.1, 10.4, 11; Addendum §3.7; PDA-8 (recorded above); PDA-9 rung 6; PDA-13 period source.

---

### PDA-13 — Bound-snapshot provenance, ambiguity, and disagreement

- **Status:** ✅ **APPROVED WITH CONDITIONS** (explicit user decision, 2026-12-24 — conversation-approved; this recording made under separate authorization). **Policy approved with conditions. Gate D reader modification is NOT authorized. Task 6 implementation is NOT authorized. Both require separate explicit authorization.** This entry records the approved policy only. It amends neither the frozen Metric Dictionary (MD-VALUE v1.2) nor the Phase 3a Addendum.
- **Binding conditions:**
  1. Gate D reader modification requires separate explicit authorization.
  2. `WorkbookExtraction` must be frozen, subject to compatibility verification.
  3. `ExtractionSnapshot` must be deeply immutable and bound to its extraction.
  4. Constructor/test-helper migration must be documented and tested.
  5. Full existing-suite and real-workbook regression are mandatory Gate D acceptance criteria.
- **Approved wording:** *"The reader produces an immutable ExtractionSnapshot as part of the same reader operation that produces WorkbookExtraction; the snapshot is retained as a field of WorkbookExtraction itself. The production builder consumes only that bound snapshot and must not accept an independently supplied snapshot as evidence. The snapshot retains: workbook SHA-256, sheet identity, periods, period-to-column mapping, block boundaries (canonical heading, heading row, row tuple), and every column-A label row with raw label and heading-styled flag. Production provenance validation checks dataset identity (dataset.workbook_sha256), workbook hash, sheet, periods, period columns, block boundaries, label rows (exact equality with the bound snapshot), and canonical concept registry equality between reader and Task 3. The builder recomputes Task 3 identification/resolution from the verified bound-snapshot entries and does not trust caller-supplied Task 3 identification/resolution objects. Any provenance mismatch ⇒ MetricInputError. Within a provenance-verified bundle: a usable Task 3 row disagreeing with the reader observation's source_row ⇒ MetricInputError; reader-absent with a usable Task 3 row present ⇒ MetricInputError, because contradictory reader/label evidence inside a bundle claiming common provenance is an inconsistent bundle, not ordinary concept absence; duplicate normalized labels, unusable (ambiguous) annual blocks, U-B-unresolved totals, and out-of-scope Face value classify the point AMBIGUOUS on positive annual evidence only (Quarters never counts; absence from a usable block is not ambiguous); a usable block with no Task 3 row and no ambiguity warning leaves the reader classification standing with diagnostic-only CROSS_CHECK_UNAVAILABLE, which changes no presence, value, or status. Legitimate ambiguity/duplicate evidence remains distinguishable from provenance failure: provenance-ok ambiguous bundles classify AMBIGUOUS without raising; only bundle-integrity failures raise. Reader metadata retention (the bound snapshot) is a separate implementation requirement and is not authorized merely by approving this design."*
- **Source anchors:** Dictionary §11; Addendum §§3.1–3.4; R-2 contract. Current reader discards boundaries/period-columns/label map (retention is new work under Gate D, not authorized by this entry).

---

### PDA-14 — Negative growth base

- **Status:** ✅ **APPROVED** (explicit user decision, 2026-12-24 — conversation-approved; this recording made under separate authorization). This entry records the approved policy. It amends neither the frozen Metric Dictionary (MD-VALUE v1.2) nor the Phase 3a Addendum, and it authorises no implementation by itself.
- **Approved wording:** *"For annual growth metrics, a negative base-period input yields NOT_MEANINGFUL with absolute change and sign-flip label (Dictionary §§4.E, 5.E), even where PDA-5A also applies; PDA-5A then contributes label/disclosure only. Where the base is positive and a later input is present-but-negative, the percentage is computable and PDA-5A VALID_WITH_WARNING applies with the input shown (T-PDA5-A2). Missing inputs remain INSUFFICIENT_DATA; zero base remains UNDEFINED."*
- **Source anchors:** Dictionary §§4.E, 4.F, 5.E; PDA-5A (recorded above); PDA-9 rungs 2 and 5.

---

### PDA-15 — CAGR path qualification

- **Status:** ✅ **APPROVED** (explicit user decision, 2026-12-24 — conversation-approved; this recording made under separate authorization). This entry records the approved policy. It amends neither the frozen Metric Dictionary (MD-VALUE v1.2) nor the Phase 3a Addendum, and it authorises no implementation by itself.
- **Approved wording:** *"CAGR eligibility is governed by endpoints and completeness (both endpoints > 0; any missing year inside the interval suppresses CAGR). An intervening year ≤ 0 does not block or downgrade the result: it requires explicit path-qualification disclosure listing the ≤0 periods and n, with no automatic warning classification and no status change (Dictionary §§4.B, 10.6). Endpoint arithmetic, path qualification, and interpretation are distinguished in trace."*
- **Source anchors:** Dictionary §§4.B, 5.B, 10.6, 14.1–14.2; R-3 (arithmetic unchanged by this entry).

---

### PDA-16 — OCF display semantics

- **Status:** ✅ **APPROVED** (explicit user decision, 2026-12-24 — conversation-approved; this recording made under separate authorization). This entry records the approved policy. It amends neither the frozen Metric Dictionary (MD-VALUE v1.2) nor the Phase 3a Addendum, and it authorises no implementation by itself.
- **Approved wording:** *"The operating-cash-flow display result is a flow series, not a ratio: numeric OCF of any sign (including negative) is valid displayed data, never floored or zero-filled. Its status depends only on input availability, the V4 dependency (PDA-8 table), and the PDA-8 V5 gate. The negative-OCF sign-context warning belongs to annual cash conversion (Dictionary §9.E, FY2020 pin), not to the display result."*
- **Source anchors:** Dictionary §9.B/E/F/G; PDA-8 (recorded above); PDA-9.

---

### PDA-17 — Unverified statement basis (exhaustive state mapping)

- **Status:** ✅ **APPROVED** (explicit user decision, 2026-12-24 — conversation-approved; this recording made under separate authorization). This entry records the approved policy. It amends neither the frozen Metric Dictionary (MD-VALUE v1.2) nor the Phase 3a Addendum, and it authorises no implementation by itself.
- **Approved wording:** *"Statement-basis fields (statement_basis, basis_verification_status, evidence_scope, evidence_reference) are copied verbatim from the dataset version to every metric result. Basis uncertainty alone never creates VALID_WITH_WARNING and never changes an existing metric status (Dictionary §§3.7–3.8, PDA-5B); no basis-specific claim is emitted for non-verified-basis data. BASIS_UNVERIFIED (Dictionary §10.5) is co-attached in reasons for both UNVERIFIED and DISPUTED, as provenance metadata only: it never determines, downgrades, or changes metric status and never independently creates VALID_WITH_WARNING; status is determined solely by PDA-9. 'No basis-specific claim is emitted for non-verified-basis data' means no claim that the basis has been verified; it does not suppress the required unverified/disputed disclosures, which are always retained. Basis and the PDA-8 V5 gate are orthogonal and attach independently. Permitted basis_verification_status values are exactly VERIFIED, UNVERIFIED, DISPUTED (Dictionary §3.7 table; Addendum §3.6; Task 4 BasisVerificationStatus enum, closed and type-checked in DatasetVersion). UNKNOWN is a statement_basis value, not a verification status; null/None is not a permitted verification status and cannot occur in a valid DatasetVersion (Task 4 V1 rejects non-enum values; VERIFIED with empty/whitespace evidence is stored downgraded as UNVERIFIED per Addendum §3.6)."*

  | Basis verification status | `BASIS_UNVERIFIED` in `reasons`? | Required disclosure | Effect on metric status |
  |---|---|---|---|
  | `VERIFIED` | No | Basis fields verbatim; no unverified notice; no verified-claim beyond scope fields | None |
  | `UNVERIFIED` | Yes — co-attached provenance reason, never status cause | Unverified-basis notice + separated fields verbatim; no basis-specific claim | None (never creates/changes status) |
  | `DISPUTED` | Yes — co-attached provenance reason, never status cause | Disputed-basis notice + separated fields verbatim; no basis-specific claim | None |

- **Source anchors:** Dictionary §§3.7, 3.8, 10.5, 14.7; Addendum §3.6; PDA-5B (recorded above); PDA-9; PDA-11.

---

### PDA-18 — Exact non-CAGR division, negative-zero-safe display, and `places` contract

- **Status:** ✅ **APPROVED** (explicit user decision, 2026-12-24 — conversation-approved; this recording made under separate authorization). This entry records the approved policy. It amends neither the frozen Metric Dictionary (MD-VALUE v1.2) nor the Phase 3a Addendum, and it authorises no implementation by itself.
- **Approved wording:** *"Non-CAGR metric divisions are computed as exact Fractions from stored Decimals. The stored unrounded Decimal is a documented precision-50 approximation produced in a fresh pinned Decimal context (prec=50, ROUND_HALF_EVEN, Emin=-999999, Emax=999999, capitals=1, clamp=0; traps InvalidOperation/DivisionByZero/Overflow/FloatOperation=True, Underflow/Subnormal/Inexact/Rounded/Clamped=False; flags cleared; never derived from the ambient context). Inexact and Rounded flags are expected on repeating divisions, are permitted, are inspected inside the local context, and are discarded with it; Underflow, Subnormal, or Clamped flags, any trapped signal, or any non-finite result raises MetricComputationError. Display rounding is computed exactly from the preserved Fraction by integer-only magnitude arithmetic and Decimal tuple construction — no scaleb, multiplication, division, quantize, or other context-sensitive operation: compute the absolute scaled Fraction, apply integer divmod, apply half-away-from-zero rounding to the magnitude, set the tuple sign to 0 whenever the rounded integer magnitude q == 0 regardless of the Fraction's sign (otherwise apply the Fraction's sign), and construct Decimal((sign, digits_tuple, -places)); negative zero is therefore impossible (e.g. Fraction(-1,1000) at 2dp ⇒ Decimal('0.00')). Zero denominators are classified by callers as metric statuses and are never inputs to the division helper. Helper contract — _display_from_fraction(frac, places): places must be an integer ≥ 0; bool is rejected explicitly despite bool subclassing int; wrong-type places (bool, float, str, or any other non-int) raises TypeError and negative places raises ValueError, matching the existing Task 1 display_round convention (core/money.py: bool/non-int ⇒ TypeError, negative ⇒ ValueError); no coercion of floats, strings, or other numeric-looking values. core/money.py and the R-3 CAGR implementation are unchanged."*
- **Source anchors:** Dictionary §10.4 items 1–3; Task 1 (`core/money.py`, consumed unmodified); R-3 (unchanged).

---

### R-3 — CAGR arithmetic definition (clarified)

- **Status:** ✅ **APPROVED** (explicit user decision, 2026-12-24). This entry defines the previously referenced but unspecified R-3 arithmetic; it amends neither the frozen Metric Dictionary (MD-VALUE v1.2) nor the Phase 3a Addendum, and it authorises no implementation by itself. PDA-18 expressly approves exact-Fraction arithmetic for non-CAGR divisions only; this entry extends the PDA-18 pinned-context discipline to CAGR root computation and does not claim PDA-18 approved the root algorithm.
- **Approved wording:** *"CAGR = ((end/start)^(1/n) − 1) × 100 (Dictionary §§4.B, 5.B; eligibility and path-qualification per PDA-15). Ratio conversion, root calculation, subtraction, multiplication, and result validation each use a fresh pinned Decimal context (prec=50, ROUND_HALF_EVEN, Emin=-999999, Emax=999999, capitals=1, clamp=0; traps InvalidOperation/DivisionByZero/Overflow/FloatOperation=True, Underflow/Subnormal/Clamped=False; flags cleared on entry; never derived from the ambient context). Inexact and Rounded flags are inspected inside each context, are permitted, and are discarded with it. Underflow, Subnormal, or Clamped flags, any trapped signal, or any non-finite intermediate or result raises MetricComputationError. The stored unrounded CAGR is the documented precision-50 Decimal. Display rounding uses core.money.display_round at PERCENT_PLACES (Task 1, HALF_UP) with positive-zero normalization (display Decimal('0.00') is always positive-signed). Type contract follows Task 1: bool/float/str or non-Decimal inputs raise TypeError; non-finite inputs and n < 1 raise ValueError; zero or negative start/end bases are rejected by the helper (callers enforce PDA-15 eligibility before invocation)."*
- **Source anchors:** Dictionary §§4.B, 5.B, 14.1–14.2, 15.1 #3/#6; PDA-15; PDA-18; Task 1 (`core/money.py`, consumed unmodified).
