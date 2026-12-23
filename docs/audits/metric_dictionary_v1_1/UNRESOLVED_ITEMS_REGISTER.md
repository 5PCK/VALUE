# Unresolved Items Register — MD-VALUE v1.1 Audit

**Date:** 2026-12-23 · **Method:** every U-item (§12), W/T-item (§13), status (§3.8), validation rule (§10) and edge case (§§4–9.E) classified. Classes: **BLOCKER** (prevents reliable implementation) · **REQUIRED BEFORE RELEASE** (implementation may proceed; feature may not ship) · **NON-BLOCKING** (deferrable) · **USER DECISION** · **RESEARCH REQUIRED**. Items may carry two classes (e.g. USER DECISION + BLOCKER-for-ROCE).

## 1. Unresolved items (§12 U1–U15)

| # | Item | Classification | Rationale / required action |
|---|---|---|---|
| U13 | D-3 correction approval | **USER DECISION + BLOCKER (for ROCE numerator)** | Two authoritative-looking formulas now exist (Decision Log approved vs dictionary proposal). Implementation of ROCE cannot start reliably until the user picks. → PDA-1 |
| U12 | Quarterly statement basis unknown | **RESEARCH REQUIRED + REQUIRED BEFORE RELEASE (quarterly/TTM)** | Annual MVP can proceed; any quarterly/TTM display must wait for the discriminating quarterly comparison (QUARTERLY_TTM_BASIS_AUDIT §3). → PDA-3 |
| U1 | Quarterly ROCE/ROE/leverage undefined (no quarterly stocks) | **NON-BLOCKING** for annual MVP; BLOCKER only if quarterly ratios are ever scoped in | No quarterly balance sheet exists in this format; correctly excluded. |
| U2/U14 | TTM ratios not approved | **NON-BLOCKING** (annual MVP); USER DECISION if ever scoped | Needs TTM stocks/OCF that don't exist + averaging rule. TTM *flows* are defined already. |
| U3 | Quarterly conversion (no quarterly OCF) | **NON-BLOCKING** | Data absent in format; correctly excluded. |
| U4 | Operating Profit mapping per future workbook | **REQUIRED BEFORE RELEASE (any new workbook)** | Must re-verify components/sign per workbook at import (dictionary §6.C). For *this* workbook: resolved (XML-verified). Test: importer refuses ROCE when a component row is missing. |
| U5 | Capex/FCF unavailable | **NON-BLOCKING** | Correctly INSUFFICIENT DATA; needs a capex source + new decision if ever wanted. |
| U6 | CL / original CE insufficient | **NON-BLOCKING** (alternative basis approved D-2) | Permanent for this format unless a CL field appears. |
| U7 | Attributable PAT/equity unavailable | **NON-BLOCKING** with mandatory labelling (D-5) | Labelling is specified; no blocker. |
| U8 | Borrowings composition unverified | **NON-BLOCKING** with D-4 disclosure; **RESEARCH REQUIRED** only if W4/T4 ever pursued | Disclosure specified; metric proceeds as indicator. |
| U9 | Display conventions (rounding, % vs pp) | **REQUIRED BEFORE RELEASE (presentation only)** | Values/statuses unaffected (§10.4 separates display rounding). Decide before UI work; record AvgCE exact-vs-rounded choice here too. |
| U10 | FY2022 D-1 quirks (OI Δ33.33; Sales presentation) | **NON-BLOCKING** | Carried as dataset-level context; no metric adjustment approved — correct. |
| U11 | Price/share fields quarantined | **NON-BLOCKING** | Correct scope guard; V5 use only. |
| U15 / W1–W4 | Warning triggers unresolved | **USER DECISION (to approve any trigger) + REQUIRED BEFORE RELEASE of any automatic warning** | Engine must ship with triggers *absent* (§10.6) — that behaviour is fully specified and implementable now. Approving triggers needs research first. |

## 2. Thresholds & implied judgements (§13 + sweep)

| ID | Rule | Type | Current proposal in v1.1 | Evidence today | Research needed | User approval? | Blocks implementation? |
|---|---|---|---|---|---|---|---|
| W1 | Tiny-base growth flag | Warning trigger (not financial quality) | None — manual FY2021 note only | One exemplar (FY2021 +840.12%) | Cross-company base-size distributions | Yes, to activate | **No** — ship without it |
| W2 | Extreme ROCE flag | Warning trigger | None | None (no tiny-AvgCE case in sample) | Tail behaviour across workbook universe | Yes | No |
| W3 | Tiny-denominator ROE/ROCE flag | Warning trigger | None | None | As W2 | Yes | No |
| W4 | Extreme leverage flag | Warning trigger | None | None; needs U8 first | As W2 + debt composition | Yes | No |
| T2 | ROCE quality bands | Financial threshold | None — explicitly unapproved | None | Sector return distributions; D-2 comparability | Yes | No (must never ship unapproved) |
| T3 | ROE quality bands | Financial threshold | None | None | Attributable-vs-total comparability (D-5) | Yes | No |
| T4 | Borrowings-to-equity bands | Financial threshold | None | None; needs U8 | Debt composition + capital-structure evidence | Yes | No |
| T5 | Growth quality bands | Financial threshold | None | None | Cycle/sector distributions; W1 dependency | Yes | No |
| T6 | Conversion acceptability band | Financial threshold | None | None | Multi-year conversion distributions | Yes | No |
| — | §10.4 reconciliation bound `k×u/2` | **Technical tolerance** (not financial) | Specified, precision-derived | V1–V4/V6 exact 0.00 here; V5 needs unit care (F-4) | None (mechanical) | Not a quality decision; PDA-4 to pin V5 units | No, once PDA-4 wording adopted |

**Sweep result:** no GOOD/BAD verdicts, scores, ratings, or company-quality claims anywhere in v1.1. Every "warning" emitted today is either (a) a sign-context label (negative EBIT/PAT/OCF — factual, §10.3), (b) a structural status (missing/zero/negative denominator), or (c) the manual FY2021 note. No replacement threshold is proposed by this audit.

## 3. Status vocabulary review (§3.8 + §10.3/§10.5)

Statuses: `VALID`, `VALID_WITH_WARNING`, `INSUFFICIENT_DATA`, `NOT_MEANINGFUL`, `UNDEFINED`, `NOT_EVALUABLE` (+ §10.5 reason codes). Audit verdict: **mutually understandable and consistent**, with two specification defects to pin down before implementation:

1. **Negative Sales/Borrowings status ambiguity (F-5):** §10.3 → VALID_WITH_WARNING; §8.E Borrowings<0 → "VALID_WITH_WARNING/INSUFFICIENT_DATA per §10" undecided. Needs one ruling (PDA-5: audit recommends VALID_WITH_WARNING + inputs shown, since the value is present but anomalous — mirroring negative-Sales treatment; user's call).
2. **Metric status vs dataset status:** FY2022 metrics are VALID while the *dataset* carries D-1 caveats (U10). §10.3 handles this at dataset level — workable, but implementers need the explicit rule "metric status never inherits dataset-level VALID_WITH_WARNING unless the metric's own inputs are affected" (currently implicit). Add to PDA-5 wording.

No status collisions found elsewhere: zero-denominator → UNDEFINED everywhere; PAT=0 conversion → UNDEFINED (not 0.000) §9.E; missing ⇒ INSUFFICIENT_DATA distinct from real zero (§8.E Borrowings=0) — consistent.

## 4. Validation-rule review (§10, §§3.5–3.7)

| Rule area | Verdict |
|---|---|
| Rounding tolerance (§10.4) | Sound design (decimal, precision-derived, display separated); **V5 unit defect** (F-4/PDA-4). `k` per identity must be tabulated at implementation (V1: k=5 stored values + derived OP components… — recommend the dictionary revision enumerate k,u per check). |
| Missing vs zero | Correct throughout; NOT_EVALUABLE distinct and never-pass. PASS |
| Restatements (§3.5) | Selection/preservation/provenance/reproducibility fully specified; FY2022 OCF exemplar correct. PASS (implementation must keep superseded records — testable). |
| Negative/zero denominators | Per-metric tables consistent (§§4–9.E). PASS except F-5. |
| Adjacent-year gaps | YoY breaks, CAGR uncertified-n suppression, cumulative-window contiguity — consistent. PASS |
| Reconciliation failures | Deterministic consequences (MISMATCH→INSUFFICIENT_DATA+code; ROUNDING→VALID_WITH_WARNING). PASS |
| Cross-basis contamination | §3.7 gates + §10.2; quarterly blocks cannot be mixed with annual verified block. PASS |
| Unit mismatches | D-7 import validation retained; V5 is the check (subject to F-4 fix). PASS-WITH-CONDITION |
| Duplicate periods | Implicitly handled by adjacency/concept keys; recommend one explicit importer rule "duplicate (period,concept,dataset) ⇒ reject" — minor addition, PDA-5. |
| Incomplete quarterly histories | §3.5a 4-consecutive rule + §4.D 8-quarter rule; partial sums forbidden. PASS |

## 5. Blockers summary

Only **one true implementation blocker** exists: **U13/D-3** (which EBIT?). Everything else is either correctly excluded from MVP scope, releasable-with-disclosure, or a pre-release presentation/evidence task. No financial threshold blocks anything, because none is needed to compute the six metrics.
