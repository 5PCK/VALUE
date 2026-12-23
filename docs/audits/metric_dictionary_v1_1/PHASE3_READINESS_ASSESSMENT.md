# Phase 3 Readiness Assessment — VALUE (MD-VALUE v1.1)

**Date:** 2026-12-23 · **This assessment does not start Phase 3.** Statuses use only: READY / READY WITH CONDITIONS / NOT READY / NOT ASSESSED.

## 1. Readiness table

| Area | Status | Blocking issue | Required action |
|---|---|---|---|
| Source workbook understanding | READY | None — structure, formulas, mappings XML-verified (Phase 1 + this audit) | None |
| Statement-basis handling | READY WITH CONDITIONS | Annual verified (D-1); quarterly UNVERIFIED (U12) | PDA-3 investigation if quarterly displays are ever scoped; MVP annual-only ships with §3.7 fields |
| Metric definitions (6) | READY WITH CONDITIONS | **D-3 conflict (U13)** — ROCE numerator has two candidate formulas | PDA-1 user decision, then PDA-2 freeze |
| Workbook mappings | READY | None for this format (label-based import specified §3.1) | Per-workbook re-verification rule (U4) implemented as an import gate |
| Missing-data behaviour | READY | None — INSUFFICIENT_DATA/NOT_EVALUABLE/never-zero fully specified | Acceptance tests from §14 + edge tables |
| Reconciliation rules | READY WITH CONDITIONS | V5 unit pinning (F-4); AvgCE exact-vs-rounded (§3 note) | PDA-4 wording before coding §10.4 |
| Period handling | READY | None — annual/quarterly/TTM concepts, adjacency, 4Q/8Q rules specified (§§3.2, 3.5a) | Duplicate-period rule (PDA-5c) |
| Validation rules / statuses | READY WITH CONDITIONS | Negative-stock status ambiguity (F-5); dataset-vs-metric inheritance implicit | PDA-5 rulings |
| Threshold governance | READY | None — no thresholds needed to compute; W/T families correctly gated (§10.6/§13) | Ship with triggers absent; never invent |
| Testability | READY | None — §14 gives 34 worked oracle values with unrounded+display forms; every edge case tabulated | Build the acceptance suite straight from §14 |
| Audit-trail requirements | READY | None — §11 field list is complete and implementable | Record `MD-VALUE v1.1` (+PDA-1 outcome) per result from day one |

## 2. Overall

**READY WITH CONDITIONS.** The single hard blocker is a *decision*, not engineering: PDA-1 (D-3). PDA-4/PDA-5 are one-paragraph specification pin-downs. PDA-3 (quarterly basis) gates only quarterly/TTM presentation, which is outside the annual MVP.

**Should Phase 3 proceed?** Not yet — and not on this audit's authority. Sequence: (1) user decides PDA-1 (and preferably PDA-2/4/5/6); (2) user separately, explicitly authorises Phase 3. A successful audit is not implementation authorisation.

## 3. Smallest safe next phase (recommendation, for user approval — not started)

**Phase 3a — importer + calculation kernel only, annual MVP, no UI, no quarterly:**
1. Screener Excel importer reading the Data Sheet by heading blocks/labels (never hard-coded rows alone, §3.1), storing source-precision values, dataset version, separated basis fields, unit validation incl. V5 (PDA-4 units), duplicate-period rejection (PDA-5c).
2. Reconciliations V1–V5 as import gates with §10.4 deterministic outcomes + reason codes.
3. The six annual metrics exactly as MD-VALUE v1.1 (+PDA-1 EBIT), with §3.8 statuses/§10.5 codes, mandatory labels/disclosures, exact-average denominators, unrounded+display recording, §11 traceability on every result.
4. Acceptance suite generated from dictionary §14 (all 34 values) — must reproduce cold before anything else proceeds.
5. Explicit non-goals carried over: no quarterly/TTM ratios (U1/U14), no warning triggers (W1–W4 absent), no thresholds/scores, no capex/FCF, no per-share metrics, UI deferred to a later authorised phase.

Quarterly displays become possible only after PDA-3 evidence exists; TTM ratios additionally need a future user decision on stock averaging (U14) — neither is smuggled into 3a.

## 4. What "ready" does not mean

READY WITH CONDITIONS ≠ approved. MD-VALUE v1.1 remains unapproved/unfrozen until PDA-1+PDA-2. Nothing in this assessment authorises code, schema, importer, or UI work.
