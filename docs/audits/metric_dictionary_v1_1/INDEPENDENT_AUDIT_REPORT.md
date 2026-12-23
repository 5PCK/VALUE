# Independent Audit Report — Metric Dictionary MD-VALUE v1.1

**Date:** 2026-12-23 · **Task type:** audit and decision preparation only (no implementation, no edits to existing files, no git staging/commit/push).
**Auditee:** `docs/METRIC_DICTIONARY.md` (MD-VALUE v1.1, sha256 `d3af48bb…5123ff2d`).
**Companion reports:** `MATHEMATICAL_VERIFICATION.md`, `QUARTERLY_TTM_BASIS_AUDIT.md`, `UNRESOLVED_ITEMS_REGISTER.md`, `PROPOSED_DECISION_LOG_AMENDMENTS.md`, `PHASE3_READINESS_ASSESSMENT.md`, `AUDIT_SUMMARY.md` (same directory).

## 1. Scope

Audit the complete MD-VALUE v1.1 independently — not limited to the Phase 2.1 correction list — for: mathematical correctness of every example; formula/accounting consistency of the six MVP metrics; source traceability; reproducibility; missing/unreliable-data handling; testability; freedom from invented financial thresholds. Special audits of D-3 (proposed EBIT correction), D-1 (basis model), D-6 (share counts). Quarterly/TTM evidence assessed separately. Phase 3 readiness assessed, not started.

**Out of scope:** implementing anything; approving definitions; modifying the Decision Log, dictionary, or any existing file; inventing thresholds; re-verifying NALCO figures against external annual reports (not re-downloaded in this audit — Phase 1B evidence relied on, with its stated limitations).

## 2. Files inspected (source inventory)

| Path | Version/date | Purpose | Authoritative? | Available | Inspected? |
|---|---|---|---|---|---|
| `README.md` | undated, 2 lines | Project placeholder | No | Yes | Yes |
| `docs/DECISION_LOG.md` | current @ `4f3656c` | D-1…D-8 decisions, gates | **Yes** | Yes | Yes (full) |
| `docs/METRIC_DICTIONARY.md` | MD-VALUE v1.1 (2026-12-23) | Design spec | No (pending approval) | Yes | Yes (full) |
| `docs/research/PHASE2_METRIC_DICTIONARY_CORRECTION_REPORT.md` | 2026-12-23 | v1.0→v1.1 correction record + proposed D-3 | No | Yes | Yes |
| `docs/PHASE1_WORKBOOK_INSPECTION.md` | Phase 1 + §17–§21 verification | Workbook mappings, reconciliations, readiness | Supporting (mappings) | Yes | Yes |
| `docs/research/D1_STATEMENT_BASIS_INVESTIGATION.md` | 2026-12-23 (+§7 addendum) | D-1 annual evidence | Supporting | Yes | Yes |
| `docs/research/PHASE1B1_INDEPENDENT_AUDIT.md` | 2026-12-23 | Phase 1B.1 audit (D-1/D-6) | Supporting | Yes | Yes |
| `docs/research/D6_SHARE_COUNT_INVESTIGATION.md` | 2026-12-23 (+§6 corrections) | D-6 buyback evidence | Supporting | Yes | Yes |
| `docs/research/PHASE1B_INVESTIGATION_SUMMARY.md` | 2026-12-23 | Phase 1B record | Supporting | Yes | Yes |
| `docs/research/PHASE1B1_PROPOSED_DECISION_UPDATES.md` | 2026-12-23 | Then-proposed D-1/D-6 text (now applied in Decision Log) | No (historical proposal) | Yes | Yes |
| `data/extracted/NATIONAL_ALUMINIUM_annual.csv` | extraction, FY2017–26 | Example source values | Supporting | Yes | Yes |
| `data/extracted/NATIONAL_ALUMINIUM_quarterly.csv` | extraction, Jun-24–Sep-26 | Quarterly example values | Supporting | Yes | Yes |
| `data/research/national_aluminium_basis_comparison.csv` | Phase 1B (140 rows) | D-1 comparison dataset | Supporting | Yes | Partially (header/structure; verdict counts taken from Phase 1B.1 recomputation, not re-run) |
| `uploads/Natl. Aluminium.xlsx` | Screener Data Sheet v2.1 | Original workbook | Source data | Yes | Yes (sheet XML: formulas + labels) |
| Master project specification | — | — | — | **Not present in this workspace** (no file found by name/search; referenced in inspection report as "master prompt" only) | N/A — reported missing, not reconstructed |
| Metric Dictionary v1.0 | superseded | — | No | **Not present as a standalone file** (only in git history @ `1924d8b` and as quoted values in the correction report) | Via correction report/git parent, not as a file |

## 3. Methodology

1. Read every source above; captured pre-audit SHA-256 of all protected files.
2. Re-read the workbook's sheet XML directly: `Profit & Loss` formulas (Expenses/Operating Profit), `Balance Sheet` Screener ROE/ROCE formulas, `Quarters` sheet mappings, Data Sheet row labels 40–50/57–72, and a full-text search of all 93 shared strings for "standalone/consolidated".
3. Cold-recalculated **every** §14 example and **all** §10.1 reconciliations (V1–V6, annual + quarterly) from the extracted CSVs using decimal arithmetic (`Decimal`, prec=50). Temporary script deleted afterwards.
4. Checked cross-block consistency: sum of 4 quarters vs annual FY2025/FY2026 (Sales, PBT, PAT).
5. Audited each metric's formula, inputs, edge cases, statuses, and Decision Log conformance (D-2…D-8); classified every unresolved/threshold item.

## 4. Current state of approvals (from the actual Decision Log)

| Item | State in `docs/DECISION_LOG.md` | Note |
|---|---|---|
| D-1 annual NALCO standalone | **RESOLVED — `VERIFIED_STANDALONE`** (FY2017–FY2026 annual only, documented limitations) | Applied 2026-12-23 per user approval of Phase 1B/1B.1 |
| D-6 buybacks | **RESOLVED — both `VERIFIED_BUYBACK`** | Applied 2026-12-23 |
| D-3 EBIT formula | **APPROVED as written** (`Operating Profit − Depreciation − Interest`) | Dictionary §6 proposes a correction; **not approved** — see §6.1/PDA-1 |
| Phase 2 authorisation | Decision Log gate text still says "Phase 2 is NOT AUTHORIZED" (stale — Phase 2 was subsequently authorised and completed; v1.1 is its product) | Recorded as a documentation inconsistency (Finding F-6) |
| Phase 3 authorisation | **None anywhere** | No file authorises Phase 3 |

These are not interchangeable: resolving D-1/D-6 never authorised Phase 2 by itself; completing Phase 2 (even after this audit) does not authorise Phase 3.

## 5. Findings

### Overall verdict: **PASS WITH CONDITIONS** (MD-VALUE v1.1 as a specification)

All independently recalculated example values in v1.1 are correct (see `MATHEMATICAL_VERIFICATION.md`: 34/34 example checks PASS at stated rounding, all reconciliations exact except the explained V5 residue). The conditions are the critical findings below — none requires rewriting the mathematics, but F-1/F-2 block "approved/final" status.

| # | Severity | Finding |
|---|---|---|
| F-1 | **Critical — user decision** | **D-3 conflict is live.** Decision Log D-3 (approved) subtracts Interest from Operating Profit; dictionary §6 specifies the corrected `Operating Profit − Depreciation` as a *proposal*. The audit **confirms the proposal is mathematically required** (workbook XML: PBT is stored r28 = Operating Profit + Other Income − Depreciation − Interest, so Operating Profit is by construction before Interest). Until the user approves the amendment, an implementer cannot know which ROCE numerator is authoritative. → PDA-1. |
| F-2 | **Critical — evidence** | **Quarterly basis is unverified.** v1.1 correctly records quarterly `UNKNOWN/UNVERIFIED`, but that means every quarterly/TTM result inherits an unverified basis. Internal arithmetic is perfect (quarterly identities 10/10 exact; 4-quarter sums tie to FY25/FY26 annuals exactly), yet arithmetic consistency inside one workbook cannot establish *which statements* the quarters came from. → PDA-3 / U12 investigation required before any quarterly output is presented as basis-known. |
| F-3 | Significant | **Two dangling cross-references to "§8"** where a warning-trigger section is meant (§1.5 and §6.E "trigger UNRESOLVED (§8/§13 W2)"). §8 is Borrowings-to-equity; the cited material is §13/§10.6. Cosmetic for a human, a defect for a testability traceability check. Fix in a future dictionary revision (this audit may not edit it). |
| F-4 | Significant | **V5 tolerance gap.** §10.4's mechanical bound (`k×u/2`, u=₹0.01cr) works for V1–V4/V6 (all exactly 0.00 here), but V5 (shares×FV vs capital×10⁷) is computed in ₹, where share capital is only stored to 2dp ₹cr ⇒ residues up to ₹41,065 (₹0.0041cr) arise purely from source rounding and would exceed a naive ₹0.01cr-style bound if applied in the wrong unit. §10.4 must state V5's unit/conversion explicitly (bind u to the *stored* unit of the capital field, i.e. bound = ₹5×10⁶… precisely £0.005cr×10⁷=₹50,000 for k=1). As written, a literal implementation could false-flag MISMATCH on this very workbook. → PDA-4. |
| F-5 | Significant | **Status for negative Sales/Borrowings is ambiguous.** §10.3 lists them under VALID_WITH_WARNING, §4.F says negative Sales ⇒ VALID_WITH_WARNING, but §8.E says Borrowings<0 ⇒ "VALID_WITH_WARNING/INSUFFICIENT_DATA per §10" without saying which. An implementer must guess. Needs a one-line ruling (PDA-5). |
| F-6 | Minor | **Stale gate text in Decision Log.** The header still states Phase 2 "has NOT started and is NOT AUTHORIZED" although Phase 2 was authorised, executed, and corrected (v1.1 @ commit `4f3656c`). Harmless to calculations, confusing to provenance. → PDA-6. |
| F-7 | Minor | **§5.G still says "(tiny-base warning)"** for FY2021 while §5.E/§10.6/§14.2 correctly say manual note only, no automatic classification. Internal inconsistency of emphasis; value/status unaffected. Fix with any v1.2. |
| F-8 | Positive | **No invented thresholds found.** Every quality judgement (W1–W4, T2–T6) is explicitly UNRESOLVED/UNAPPROVED and calculation is independent of classification (§10.6). The §10.4 bound is precision-derived and correctly labelled technical. |
| F-9 | Positive | **D-6 audit clean.** Rows 57/70/71/72 verified in XML; both reconciliations exact (1,932,928,884−67,311,386=1,865,617,498; 1,865,617,498−28,985,711=1,836,631,787); face value ₹5 constant; no per-share metric anywhere in v1.1. |
| F-10 | Positive | **D-1 representation in v1.1 is the right design** (basis/verification/scope/reference as separate fields, §3.7) — better than the brief's suggested `STANDALONE/CONSOLIDATED/UNVERIFIED` basis vocabulary, which would re-conflate verification into basis. Annual application matches Phase 1B evidence scope exactly. |

## 6. Special audits

### 6.1 D-3 (proposed EBIT correction)
Workbook XML evidence (this audit): `Profit & Loss` B5 `SUM('Data Sheet'!B18,B20:B24,−1×B19)`, B6 `B4−B5`, B10 `='Data Sheet'!B28`. Hence Operating Profit precedes Depreciation/Interest/Other Income, and cold recalculation gives `Operating Profit + OI − Dep − Int − PBT = 0.00` for 10/10 years. Therefore `EBIT(excl. OI) = PBT + Int − OI = Operating Profit − Depreciation` identically (verified: Screener EBIT − proposed EBIT = Other Income exactly, 10/10 years). **Recommendation: approve the amendment (PDA-1).** The audit does not approve it — that is the user's decision.

### 6.2 D-1 (basis representation)
v1.1 §3.7 separates `statement_basis` (`STANDALONE|CONSOLIDATED|UNKNOWN`), `basis_verification_status` (`VERIFIED|UNVERIFIED|DISPUTED`), `evidence_scope`, `evidence_reference`. This resolves the v1.0 conflation. Applying a single-field `…/UNVERIFIED` basis enum (as the brief hypothesises) would lose the distinction between "purports to be standalone, unverified" and "unknown purported basis" — v1.1's model is strictly clearer. Annual block: correctly `STANDALONE/VERIFIED/FY2017–FY2026 annual`. Quarterly: correctly `UNKNOWN/UNVERIFIED`. No workbook inherits NALCO's status in the spec.

### 6.3 D-6 (share counts)
Verified in XML (rows above) and arithmetic. Documentary evidence was audited in Phase 1B.1 §6; this audit re-verified row references and the two reconciliations only (primary filings not re-downloaded). No unsupported per-share metric in v1.1 (U11 correctly quarantines r70–r72/r90/r93 to V5/traceability).

## 7. Limitations of this audit

- External primary sources (Screener pages, NALCO annual reports, extinguishment filings) were **not re-downloaded**; Phase 1B/1B.1 conclusions are relied on with their documented caveats (20/47 Screener-only cells; FY2022 Other Income/Sales partial verification).
- The 140-row comparison CSV verdicts were not independently re-run (Phase 1B.1 recomputation relied on).
- Master project specification absent from workspace (§2) — any requirement only stated there could not be audited.
- Workbook values audited via extracted CSVs + XML formulas; CSV-to-workbook cell match was Phase 1-verified, not re-diffed cell-by-cell here (spot-verified via quarterly/annual tie-outs, all exact).

## 8. User approval required

PDA-1 (D-3 amendment) and PDA-2…PDA-6 in `PROPOSED_DECISION_LOG_AMENDMENTS.md`. **No approval is implied by this PASS WITH CONDITIONS verdict.**

## 9. Integrity

This audit created new files only under `docs/audits/metric_dictionary_v1_1/`. No existing file was modified; nothing staged/committed/pushed. Pre/post hashes in `AUDIT_SUMMARY.md` §5.
