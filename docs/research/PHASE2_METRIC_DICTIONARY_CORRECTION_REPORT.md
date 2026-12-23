# Phase 2.1 — Metric Dictionary Audit Correction Report

**Task:** documentation-only audit corrections to `docs/METRIC_DICTIONARY.md` (Phase 2 spec), per independent audit findings. **Date:** 2026-12-23.
**Scope honoured:** corrections to the dictionary + this report only. No code, importer, database/schema, migrations, calculation engine, UI, scoring, thresholds, or recommendations were created. No Phase 3 work. `docs/DECISION_LOG.md` was **not** modified. Nothing was committed or pushed.
**Specification version after correction:** `MD-VALUE v1.1` (was v1.0). The dictionary is **not approved or frozen**; it awaits independent re-audit and, for §6, explicit user approval of the proposed D-3 correction (§7 below).

---

## 1. Files inspected

| File | Role in this task |
|---|---|
| `docs/DECISION_LOG.md` | Authoritative D-1…D-8; source of the D-3 conflict. Read in full; **not modified**. |
| `docs/METRIC_DICTIONARY.md` | The file corrected (v1.0 → v1.1). |
| `docs/PHASE1_WORKBOOK_INSPECTION.md` | Verified mappings/formulas; Operating Profit derivation (§§10–11, 17–21); reconciliation results. |
| `docs/research/D1_STATEMENT_BASIS_INVESTIGATION.md` | Phase 1B basis evidence — established annual-only scope (§4 below). |
| `docs/research/PHASE1B1_INDEPENDENT_AUDIT.md` | Audit register/open items referenced (FY2022 quirks, restatement example, §13 items). |
| `docs/research/PHASE1B_INVESTIGATION_SUMMARY.md`, `PHASE1B1_PROPOSED_DECISION_UPDATES.md` | Phase 1B/1B.1 record (context; proposed-text doc is historical — D-1/D-6 already applied). |
| `docs/research/D6_SHARE_COUNT_INVESTIGATION.md` | D-6 evidence (context for §9/§11 rows). |
| `data/extracted/NATIONAL_ALUMINIUM_annual.csv`, `…_quarterly.csv` | Source values for every re-calculated example (read-only; hashes unchanged, §10). |
| `uploads/Natl. Aluminium.xlsx` | Original workbook — sheet XML read directly (`Profit & Loss` sheet1, `Quarters` sheet2, `Data Sheet` sheet6) to verify formulas; file itself untouched. |

Not inspected/modified: workbook presentation sheets beyond the three formula checks; README (hash-verified unchanged only).

## 2. Original audit findings addressed

1. **P0 — D-3 EBIT formula wrong:** `EBIT = Operating Profit − Depreciation − Interest` double-counts Interest (workbook Operating Profit is before Interest). All EBIT/ROCE examples derived from it were therefore wrong by exactly Interest.
2. **P1 — Quarterly basis:** annual `VERIFIED_STANDALONE` must not imply quarterly verification; separated basis/verification fields required.
3. **P1 — Reconciliation discretion:** "material failure"/"rounding-scale" outcomes left judgement calls; deterministic policy + `NOT_EVALUABLE` required.
4. **P1 — Warning triggers:** tiny-base/extreme-value automatic `VALID_WITH_WARNING` classifications rested on unapproved triggers; calculation must be independent of warning classification.
5. **P1 — CAGR path rules:** missing/non-consecutive/intervening-≤0/restated handling unspecified.
6. **P2 — TTM construction:** source rows, 4-consecutive-quarter rule, end-date labelling, comparison windows unspecified; risk of depending on presentation-sheet/cached values.
7. **P2 — ROCE naming:** one canonical name + mandatory disclosure required.
8. **P2 — `Change in Inventory` sign:** must be stated explicitly, verified against workbook formulas, not generalised.
9. **P2 — Restatement policy:** selection/preservation/provenance/reproducibility unspecified.
10. **P2 — Spec versioning:** stable ID/version recorded per result required.
11. **P2 — MVP vs defined vs blocked:** classes must be distinguished.

## 3. Corrections made (dictionary `MD-VALUE v1.1`)

| # | Location | Correction |
|---|---|---|
| C1 | Header | Document ID `MD-VALUE`, version `v1.1`, version rule (record exact version per result), correction-report pointer, "not approved or frozen" status. |
| C2 | §1.4–§1.5 | Live D-3 discrepancy disclosed; new MVP / defined-not-approved / blocked table. |
| C3 | §2.1 D-1, D-3 | D-1 re-scoped to annual with separated fields; quarterly UNKNOWN/UNVERIFIED. D-3 flagged **FORMAL REVIEW REQUIRED**; corrected formula recorded as proposal only. |
| C4 | §3.5, §3.5a | Restatement policy (selection/preservation/provenance/reproducibility). TTM construction rules (stored rows 41–50 only; 4 consecutive quarters; end-date label; comparison windows; no cached/presentation dependence). |
| C5 | §3.7 | Separated model: `statement_basis` / `basis_verification_status` / `evidence_scope` / `evidence_reference` with workbook application table; evidence needed for quarterly verification stated. |
| C6 | §3.8 | `NOT_EVALUABLE` added as distinct status; statuses + reason codes jointly determine display. |
| C7 | §4.B | CAGR path rules: endpoints > 0; missing/non-consecutive ⇒ no CAGR; intervening ≤ 0 ⇒ path qualification; restated values per dataset version. |
| C8 | §4.E, §5.E | Tiny-base rows rewritten: no automatic classification (W1 UNRESOLVED); FY2021 note labelled manual-only. |
| C9 | §6.A–§6.H | Canonical name `ROCE (alternative capital-employed basis)` + optional short label + mandatory disclosure incl. D-3-pending status. EBIT error derivation + FY2022 proof. Interest input row: not mandatory for proposed EBIT. `Change in Inventory` sign convention explicit (subtracted in Expenses ⇒ positive stored value reduces expenses; workbook-verified, not generalised). Quarterly/TTM EBIT consistency (§6.D). Corrected examples (§6.G, §14.3/§14.7). |
| C10 | §7.E, §7.G, §8.E, §8.G, §9.G | Extreme/tiny rows → UNRESOLVED-trigger wording (calculation independent); example values now carry unrounded + display forms. |
| C11 | §10.1–§10.6 | §10.4 deterministic policy: decimal arithmetic at source precision; mechanical ROUNDING bound `k×u/2` from source precision (technical tolerance, not a financial threshold); PASS/ROUNDING/MISMATCH/NOT_EVALUABLE consequences; missing input ⇒ `NOT_EVALUABLE`, never pass. §10.5 reason codes. §10.6 warning-trigger separation (no automatic classification until approved; manual notes permitted and labelled). |
| C12 | §11 | Traceability now requires: dataset version, separated basis fields, exact spec version `MD-VALUE v1.1`, unrounded + display values, reason codes, D-3-pending flag on ROCE, restatement provenance. |
| C13 | §12 | Added U12 (quarterly basis evidence task), U13 (D-3 approval pending), U14 (TTM ratio blockers), U15 (warning triggers unresolved). |
| C14 | §13 | Split into Family W (warning triggers W1–W4, UNRESOLVED) and Family T (financial quality thresholds T2–T6, UNAPPROVED). Former T1/T7 re-homed as W1/W-family items. §10.4 bound explicitly neither family. |
| C15 | §14 | Every example re-calculated cold and rewritten: periods, mappings, formula, inputs, unrounded + display-rounded result, status/reason codes, warnings, limitations. Full corrected EBIT/ROCE series with v1.0 before-values (§14.3); corrected quarterly/TTM EBIT (§14.7). |
| C16 | §15 | Checklist updated to v1.1 reality (D-3 pending, quarterly unverified, not frozen). |

## 4. Quarterly-basis investigation result

**Question:** is the quarterly block (Jun-2024–Sep-2026) basis-verified?
**Evidence found:** Phase 1B compared **annual** workbook values only — `D1_STATEMENT_BASIS_INVESTIGATION.md` names `NATIONAL_ALUMINIUM_annual.csv` as its source, and its 140 item-years / 47 discriminating items are all annual FY2017–FY2026. No quarterly field (Sales r42, PBT r47, Net profit r49, Operating Profit r50, …) was compared against Screener SA/CO quarterly pages or audited quarterly results; the JV-line absence check was applied to annual representations.
**Conclusion:** quarterly basis = **`statement_basis=UNKNOWN`, `basis_verification_status=UNVERIFIED`**. Annual verification does **not** extend to quarterly data. TTM values inherit the quarterly status. Recorded in dictionary §3.7 and §12-U12; quarterly/TTM examples carry reason `BASIS_UNVERIFIED`. Resolution path (separate Phase 1B-style discriminating comparison on quarterly fields) is specified in §3.7/U12 — not performed here (out of Phase 2.1 scope).

## 5. Formulas changed and justification

| Formula | v1.0 (wrong) | v1.1 PROPOSED (pending approval) | Justification |
|---|---|---|---|
| Application EBIT | `Operating Profit − Depreciation − Interest` | **`Operating Profit − Depreciation`** | Workbook reconciliation `PBT = Operating Profit + Other Income − Depreciation − Interest` (10/10 yrs, diff 0.00) shows Operating Profit is **before** Interest; subtracting Interest again double-counts it. Derivation: `EBIT = PBT + Interest − Other Income = Operating Profit − Depreciation`. ∎ Excluding Other Income (D-3's intent) is preserved. |
| Quarterly EBIT | `r50 − r45 − r46` | **`r50 − r45`** | Identical logic on quarterly stored rows. |
| TTM EBIT (flow) | Σ(r50 − r45 − r46) | **Σ(r50 − r45)** over 4 quarters | Identical logic; §3.5a sourcing. |

Verified from workbook sheet XML in Phase 2.1: `Profit & Loss` `Expenses = SUM('Data Sheet'!B18, 'Data Sheet'!B20:B24, −1×'Data Sheet'!B19)`; `Operating Profit = Sales − Expenses`; `Profit before tax` row = `'Data Sheet'!B28` (the stored PBT satisfying the identity). Data Sheet quarterly Operating Profit (r50) is stored, not derived.

All other formulas (growth, CAGR, ROE, Borrowings-to-equity, conversion, averaging, Screener variants) were **unchanged** — only their specifications were tightened (path rules, warning separation, recording).

## 6. Examples: before / after

Re-calculated independently from the extracted CSVs (decimal values; §10.4). Full tables: dictionary §14.

| Item | v1.0 (wrong where EBIT-based) | v1.1 corrected (unrounded ⇒ display) |
|---|---|---|
| FY2022 EBIT | ₹3,690.78 cr | **₹3,713.91 cr** (= 4,550.50 − 836.59) |
| FY2022 ROCE (alt CE) | 31.60% | 31.799148…% ⇒ **31.80%** |
| FY2020 EBIT / ROCE | −46.34 cr / −0.45% | **−40.60 cr / −0.40%** (−0.395102…%) |
| FY2026 ROCE | 35.38% | 35.872497…% ⇒ **35.87%** |
| FY2025 ROCE | 41.21% | 41.568310…% ⇒ **41.57%** |
| Quarterly EBIT Sep-2026 | ₹2,223.26 cr | **₹2,232.82 cr** |
| TTM EBIT ending Sep-2026 | (₹8,790.96 cr implied) | **₹8,893.47 cr** |
| Screener gap FY2022 | "₹287.22 cr" (conflated) | **₹264.09 cr = Other Income exactly** (2.26pp) |

Non-EBIT examples reproduced to previously printed rounding (now with unrounded values recorded): revenue FY2022 +58.719443…% ⇒ +58.72%; revenue FY2020 −26.327470…% ⇒ −26.33%; Sales CAGR 10.039084…% ⇒ +10.04%/yr; PAT FY2021 +840.121537…% ⇒ +840.12% (manual note only); PAT FY2020 −92.020896…% ⇒ −92.02%; PAT CAGR 27.170766…% ⇒ +27.17%/yr; ROE FY2022 25.409312…% ⇒ 25.41%, FY2026 29.145456…% ⇒ 29.15%; Borrowings-to-equity FY2026 0.002737…× ⇒ 0.0027×; conversion FY2026 1.106987…× ⇒ 1.107×; cumulative 1.126134…× ⇒ 1.126× and 1.189554…× ⇒ 1.190×; quarterly YoY Sales +26.258405…% ⇒ +26.26%. **No example was irreproducible** other than the EBIT-derived ones, whose discrepancy is fully explained by the Interest double-count (difference = Interest, every year).

## 7. Decision Log conflicts and proposed D-3 amendment (AWAITING APPROVAL)

**Conflict:** dictionary §6 (proposed `EBIT = Operating Profit − Depreciation`) vs Decision Log D-3 as approved (`Operating Profit − Depreciation − Interest`, excluding Other Income). Per instructions the Decision Log prevails until formally amended; the dictionary records the correction as a **proposal** and flags D-3 **FORMAL REVIEW REQUIRED** (§§1.4, 2.1, 6.B, 12-U13). No other Decision Log entries conflict with v1.1 (D-1 re-scoping is a notation/scope clarification consistent with its recorded evidence limits; D-2/D-4/D-5/D-7/D-8 unchanged in substance).

**Proposed D-3 replacement text (for explicit user approval — NOT applied):**

> **D-3 — EBIT:** Application EBIT **excludes** Other Income and is **before** Interest: `EBIT = Operating Profit − Depreciation` (= `PBT + Interest − Other Income`). Rationale: workbook Operating Profit is derived before Depreciation, Interest and Other Income (`PBT = Operating Profit + Other Income − Depreciation − Interest`), so subtracting Interest from Operating Profit would double-count financing cost. Screener's `PBT + Interest` remains comparison-only. *(Corrects the Phase 1 formula, which subtracted Interest twice; FY2022 EBIT ₹3,713.91 cr, ROCE 31.80%.)*

Until approval: ROCE outputs must carry the §6.A mandatory disclosure + D-3-pending flag; the dictionary must not be called frozen; Phase 3 must not implement ROCE on an assumed D-3.

## 8. Unresolved issues carried forward

- **D-3 approval** (U13) — user decision required; blocks "approved" status for §6 only.
- **Quarterly basis evidence** (U12) — separate investigation; blocks verified claims for quarterly/TTM metrics.
- **Warning triggers W1–W4** (U15) — need separate approval; meanwhile no automatic classification (§10.6).
- **TTM ratios** (U14) — blocked by missing quarterly stocks/CF (U1/U3) + U12 + no approved averaging rule.
- Pre-existing: U4 (per-workbook Operating Profit mapping), U5 (capex), U6 (CL/original CE), U7 (attributable PAT), U8 (Borrowings composition), U9 (display conventions), U10 (FY2022 quirks), U11 (per-share scope).

## 9. Unapproved thresholds

None approved, none invented. Financial quality bands remain UNAPPROVED (Family T2–T6, §13). Warning triggers W1–W4 are UNRESOLVED. The §10.4 reconciliation bound (`k×u/2` at source precision) is a **technical data-integrity tolerance derived mechanically from precision** — not a financial threshold and not subject to quality approval.

## 10. Files modified / created; verification

- **Modified:** `docs/METRIC_DICTIONARY.md` only.
- **Created:** this report, `docs/research/PHASE2_METRIC_DICTIONARY_CORRECTION_REPORT.md`.
- **Untouched (hash-verified):** `docs/DECISION_LOG.md`, `docs/PHASE1_WORKBOOK_INSPECTION.md`, Phase 1B/1B.1/1B.2 research docs, README, both CSVs, the workbook. §15/§11 of the task (verification table) is satisfied by §3/§6 above and the final checks recorded at delivery.
- Temporary verification scripts used during the audit were deleted; none remain in the workspace.

## 11. No-implementation confirmation

Phase 2.1 created **no** application code, importer, database/schema, migrations, calculation engine, UI, scoring, thresholds, or recommendations. No Phase 3 work was started. No git commit, push, or remote operation was performed in this task. `MD-VALUE v1.1` is a corrected **specification pending re-audit and D-3 approval** — it is not approved or frozen.
