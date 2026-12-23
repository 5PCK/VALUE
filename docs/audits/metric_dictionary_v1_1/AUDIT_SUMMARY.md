# Audit Summary — Metric Dictionary MD-VALUE v1.1 Independent Audit

**Date:** 2026-12-23 · **Deliverables:** this directory's 7 reports. **Constraints honoured:** audit-only; no existing file modified; no code/schema/importer/UI; no thresholds invented; nothing staged/committed/pushed; Phase 3 not started.

## A. Audit verdict

**PASS WITH CONDITIONS.** MD-VALUE v1.1 is mathematically correct and implementable as a specification. The conditions are decision/evidence gates (PDA-1…PDA-6), chiefly the live D-3 conflict — the dictionary's proposed EBIT correction is right, but only the user can make it authoritative.

## B. Critical findings (material to correctness/implementation)

1. **F-1 D-3 conflict (BLOCKER for ROCE):** approved D-3 double-subtracts Interest (workbook XML + 10/10 exact identities prove Operating Profit is pre-Interest). Proposed `EBIT = Operating Profit − Depreciation` verified; user approval required (PDA-1).
2. **F-2 Quarterly basis unverified (U12):** arithmetic perfect (V6 10/10; Σquarters = annual FY25/FY26 exactly), but no quarterly figure has ever been externally compared (Phase 1B was annual-only) ⇒ quarterly stays UNKNOWN/UNVERIFIED; TTM inherits. Investigation specified, not performed/fabricated (PDA-3).
3. **F-4 V5 tolerance unit gap:** §10.4 bound must be pinned per-check; V5 residues (≤₹44,420) are source-rounding, must not false-flag MISMATCH (PDA-4).
4. **F-5 Status ambiguities:** negative-Borrowings ruling, metric-vs-dataset inheritance, duplicate-period rule (PDA-5).
5. Minor: F-3 ("§8" dangling refs), F-6 (stale Decision Log gate text → PDA-6), F-7 (§5.G "tiny-base warning" wording), AvgCE half-paisa presentation (use exact averages).

No invented thresholds found anywhere (F-8); D-6 clean (F-9); D-1 separated-field model endorsed over a conflated single field (F-10).

## C. Mathematical verification

**34 example checks PASS, 0 FAIL, 0 maths-UNRESOLVED** (quarterly *basis* UNRESOLVED is an evidence verdict, §E). All §10.1 reconciliations exact: V1–V4 10/10 diff 0.00; V6 30/30 identities 0.00; V5 PASS-WITH-NOTE (rounding residue only). Full tables: `MATHEMATICAL_VERIFICATION.md`.

## D. Decision Log proposals (all PROPOSED — NOT APPROVED)

| ID | Proposal | Approval needed |
|---|---|---|
| PDA-1 | Amend D-3 to `EBIT = Operating Profit − Depreciation` | User decision (blocker for ROCE) |
| PDA-2 | Freeze MD-VALUE v1.1 (as corrected by PDA-4/5) as Phase 3 spec | User decision |
| PDA-3 | Commission quarterly-basis investigation (U12) | User decision to commission research |
| PDA-4 | Pin §10.4 per-check units (V5) + exact averages | User approval of technical wording |
| PDA-5 | Pin status rulings (negative stocks; inheritance; duplicates) | User approval |
| PDA-6 | Administrative correction of stale Phase-2 gate text | User approval |

## E. Quarterly/TTM conclusion

- **Verified facts:** 10 consecutive quarters stored (rows 41–50); V6 identities exact; Σquarters(FY25)=annual FY25 and Σquarters(FY26)=annual FY26 to 0.00 for Sales/PBT/PAT; TTM-Sep26 sums in §14.7 all correct; 8 quarters suffice for one TTM-vs-prior-TTM comparison; no quarterly BS/CF block exists.
- **Unresolved evidence:** statement basis of every quarterly figure (standalone vs consolidated) — zero external comparisons exist. Missing evidence itemised in QUARTERLY_TTM_BASIS_AUDIT §3.

## F. Phase 3 readiness

**READY WITH CONDITIONS — do not start yet.** One decision-blocker (PDA-1), two pin-downs (PDA-4/5), one evidence task gated to quarterly scope only (PDA-3). Smallest safe next phase (Phase 3a: importer + annual calculation kernel, §14 as acceptance oracle, no UI/quarterly/thresholds) is specified in PHASE3_READINESS_ASSESSMENT §3 — it begins only on explicit user authorisation after PDA-1.

## G. File integrity

- **Created (only):** the 7 reports in `docs/audits/metric_dictionary_v1_1/` (`INDEPENDENT_AUDIT_REPORT.md`, `MATHEMATICAL_VERIFICATION.md`, `QUARTERLY_TTM_BASIS_AUDIT.md`, `UNRESOLVED_ITEMS_REGISTER.md`, `PROPOSED_DECISION_LOG_AMENDMENTS.md`, `PHASE3_READINESS_ASSESSMENT.md`, `AUDIT_SUMMARY.md`).
- **Untouched:** every pre-existing file. Pre/post SHA-256 identical for: Decision Log `804d58e1…1d97c`, Metric Dictionary `d3af48bb…5123ff2d`, correction report `bc5e198c…53c0b5`, inspection report `33282cd0…a177d`, README `d2e1a1f5…8478`, workbook `2691ce5c…38922`, both CSVs, both `data/research`/`docs/research` sets (full pre-hash list captured before writing; post-verification recorded in the closing report).
- **Git:** nothing staged, committed, or pushed (HEAD remains `4f3656c`); working tree shows only the new audit directory as untracked (plus pre-existing untracked `.freecode-source-ready`, `uploads/`, `data/extracted/`).
- **Code/schema/importer/UI:** none created. Temporary recalculation script deleted.

## H. Recommended next action

**User to decide PDA-1 (D-3 correction).** On approval, bundle PDA-2/4/5/6, then separately authorise Phase 3a. Until then: stop — no authoritative decision has been modified and Phase 3 has not begun.
