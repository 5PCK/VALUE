# Proposed Decision Log Amendments — MD-VALUE v1.1 Audit

**Date:** 2026-12-23 · **Status of every item below: PROPOSED — NOT APPROVED.** `docs/DECISION_LOG.md` has not been edited. Each activates only on explicit user approval of that item.

---

## PDA-1 — D-3 EBIT formula correction — `PROPOSED — NOT APPROVED`

1. **Current authoritative decision:** D-3 APPROVED: application EBIT = `Operating Profit (derived) − Depreciation − Interest`, excluding Other Income; Screener `PBT + Interest` comparison-only.
2. **Proposed change:** replace with `EBIT = Operating Profit − Depreciation` (= `PBT + Interest − Other Income`), retaining the exclude-Other-Income intent and the Screener comparison-only condition.
3. **Evidence:** workbook XML (this audit): Operating Profit is computed before Depreciation/Interest/Other Income; PBT (stored r28) satisfies `PBT = OP + OI − Dep − Int` exactly 10/10 years (diff 0.00, cold-recalculated). Hence subtracting Interest from OP double-counts it; the proposed form is an algebraic identity, and Screener EBIT − proposed EBIT = Other Income exactly, 10/10 years.
4. **Risks/limitations:** none mathematical. Presentational: ROCE values rise slightly vs v1.0/D-3-as-written (e.g. FY2022 31.60%→31.80%; FY2026 35.38%→35.87%) — any Phase 1 demonstrations quoting the old figures must be footnoted as superseded. The word "EBIT" now matches its standard meaning (before interest, excl. non-operating OI as intended).
5. **Alternatives:** (a) keep D-3 as written and rename the result "operating profit after interest, excl. OI" (not EBIT) — rejected: perpetuates a mislabelled metric; (b) adopt Screener PBT+Interest as application EBIT — rejected: includes Other Income, contradicts D-3's stated intent.
6. **Calculation consequences:** FY17–26 EBIT/ROCE series in dictionary §14.3 become the approved series; quarterly/TTM EBIT analogously (r50−r45).
7. **Implementation consequences:** removes the U13 blocker; §6 disclosure simplifies (drop "pending approval" once approved — via a dictionary revision, not silently).
8. **Approval required:** explicit user approval. Verbatim-ready text is in the Phase 2.1 correction report §7.

## PDA-2 — Freeze MD-VALUE v1.1 as the Phase 3 input spec (with PDA-1) — `PROPOSED — NOT APPROVED`

1. **Current state:** v1.1 declares itself "not approved or frozen", pending this audit + D-3 approval.
2. **Proposed change:** on PDA-1 approval, record v1.1 (plus the minor fixes in PDA-4/5/6 and F-3/F-7 folded into a v1.2 errata or noted as implementation rulings) as the frozen calculation specification for Phase 3.
3. **Evidence:** this audit PASS WITH CONDITIONS (§§5–6 of INDEPENDENT_AUDIT_REPORT); all 34 example checks pass.
4. **Risks:** freezing before PDA-4 (V5 units) risks a false-MISMATCH bug — fold PDA-4 wording in first.
5. **Alternatives:** keep v1.1 "living" — rejected for implementation: tests need a fixed oracle.
6. **Consequences:** §14 examples become the acceptance-test oracle verbatim.
7. **Approval required:** explicit user approval (jointly with PDA-1 recommended).

## PDA-3 — Commission quarterly-basis investigation (U12) — `PROPOSED — NOT APPROVED`

1. **Current state:** quarterly block `UNKNOWN/UNVERIFIED` (dictionary §3.7); no evidence either way.
2. **Proposed change:** authorise a Phase 1B-style investigation (documentary, no code): discriminating SA-vs-CO comparison on quarterly fields vs Screener quarterly pages and/or SEBI-filed standalone/consolidated quarterly results, incl. JV-line check per quarter.
3. **Evidence needed / risks:** quarterly filings exist (LODR results); risk is only effort. Internal tie-outs already prove consistency, so the work is purely attributional.
4. **Alternatives:** (a) ship quarterly/TTM displays forever labelled UNVERIFIED — acceptable fallback, explicitly permitted by D-1 design requirement; (b) drop quarterly from scope — v1.1 already excludes it from MVP.
5. **Consequences:** if resolved STANDALONE, quarterly YoY/TTM flows can be presented with verified status; if not scoped, MVP unaffected.
6. **Approval required:** explicit user approval to commission (separate from Phase 3 authorisation).

## PDA-4 — Pin §10.4 tolerance units per reconciliation (esp. V5) — `PROPOSED — NOT APPROVED`

1. **Current state:** §10.4 defines bound `k×u/2` generically; V5 mixes units (shares×₹ vs ₹cr-stored capital), and this workbook's true V5 residues (₹12,510–₹44,420 = ₹0.0013–0.0044cr) arise from 2dp-₹cr storage of capital.
2. **Proposed change:** record per-check (k, u, unit): V1–V4/V6 in ₹cr at u=0.01cr; V5 evaluated in ₹ with u = ₹10⁷×0.01cr = ₹100,000 per unit-in-last-place of the stored capital field (bound for k=1: ₹50,000 ≥ observed ₹44,420 max → ROUNDING/PASS-side, correctly). Also pin: AvgCE/AvgEq exact vs 2dp-rounded averages (recommend exact, display-round only the final %).
3. **Evidence:** cold recalculation (MATHEMATICAL_VERIFICATION §8, §3 note).
4. **Risks if declined:** literal implementations false-flag V5 MISMATCH on the reference workbook, poisoning D-7 unit assurance.
5. **Approval required:** user approval of the technical wording (not a financial threshold; no quality judgement involved).

## PDA-5 — Pin ambiguous status rulings — `PROPOSED — NOT APPROVED`

1. **Current state:** (a) Borrowings<0 status undecided (§8.E "VALID_WITH_WARNING/INSUFFICIENT_DATA"); (b) metric-vs-dataset warning inheritance implicit; (c) duplicate-period importer rule implicit.
2. **Proposed rulings:** (a) negative stock (Borrowings/Sales) ⇒ `VALID_WITH_WARNING` + inputs shown (mirrors §4.F) unless the identity that depends on it MISMATCHes; (b) metric status reflects only its own inputs — dataset-level caveats (U10) travel as disclosures, not status downgrades; (c) duplicate (dataset, period, concept) at import ⇒ reject the dataset version, never merge.
3. **Evidence:** dictionary-internal inconsistency (F-5) — an implementer must not guess.
4. **Consequences:** three one-line test cases added to the Phase 3 oracle.
5. **Approval required:** explicit user approval.

## PDA-6 — Correct stale Decision Log gate wording — `PROPOSED — NOT APPROVED`

1. **Current state:** Decision Log header/footer still read "Phase 2 has NOT started / NOT AUTHORIZED" though Phase 2 was authorised, executed, audited-corrected (v1.1 @ `4f3656c`) — and this audit does not change that.
2. **Proposed change:** administrative correction recording: Phase 2 completed as MD-VALUE v1.1 (pending PDA-1/PDA-2 for approval/freeze); Phase 3 not authorised. No decision substance changes.
3. **Risks/alternatives:** leaving it invites provenance confusion (F-6); correcting it is non-substantive.
4. **Approval required:** user approval (bundle with PDA-1/2).

---

*No other Decision Log amendments are proposed. D-1 (annual), D-2, D-4, D-5, D-6, D-7, D-8 stand as approved; this audit found no evidence against any of them and proposes no change to their substance.*
