# Metric Dictionary — VALUE (NSE Value Investing Analysis System)

**Document ID:** `MD-VALUE` · **Specification version:** `MD-VALUE v1.2` (decision-resolution freeze, 2026-12-24; supersedes v1.1 of 2026-12-23, which superseded v1.0) · **Phase:** 2 (design only)
**Status:** **APPROVED AND FROZEN** as the calculation specification for a future implementation phase (Phase 3a requires separate explicit user authorisation — not granted by approval of this document). It contains **no application code, no importer, no database/schema, and no approved financial thresholds**.
**Version rule:** every future calculation result must record the exact `MD-VALUE` version used (e.g. `MD-VALUE v1.2`) alongside the Decision Log IDs it implements (§11). A date alone is not a version identifier.
**Workbook used for mappings/examples:** `uploads/Natl. Aluminium.xlsx` — NATIONAL ALUMINIUM COMPANY LTD (Screener export, Data Sheet version 2.1), annual FY2017–FY2026 + quarterly Jun-2024–Sep-2026. Extracted values: `data/extracted/NATIONAL_ALUMINIUM_annual.csv`, `…_quarterly.csv`.
**Correction records:** `docs/research/PHASE2_METRIC_DICTIONARY_CORRECTION_REPORT.md` (Phase 2.1, v1.0→v1.1, incl. the proposed D-3 correction); independent audit `docs/audits/metric_dictionary_v1_1/` (2026-12-23, verdict PASS WITH CONDITIONS); PDA decision resolution (2026-12-24, recorded in `docs/DECISION_LOG.md`) — v1.1→v1.2 changes: PDA-1 D-3 correction made authoritative, PDA-4 reconciliation units + exact averages, PDA-5 status/duplicate rulings, F-3 dangling-reference and F-7 tiny-base-wording errata, and one display-rounding correction in §14.3 (FY2018 ROCE). Historical reports are preserved unmodified; superseded values are marked where they appear in this document.

> Reading guide: **Verified fact** = read from the workbook/inspection. **Approved decision** = Decision Log D-1…D-8. **Derived value** = computed by a stated formula from stored inputs. **Assumption** = none added silently; any open item is marked **UNRESOLVED**. A beginner can read §§1–3 and §14 for the essence; a developer needs §§4–13 for exact behaviour.
>
> **Frozen hash:** SHA-256 of this file as frozen is recorded in `docs/DECISION_LOG.md` (PDA-2 record). If a future reader's hash differs, they are not reading the frozen v1.2 text.

---

## 1. Purpose and scope

### 1.1 Purpose
To define, before any implementation, the six MVP metrics exactly enough that a future developer implements them **without guessing**: formula, inputs and their workbook sources, period rules, edge-case behaviour, validation, worked examples on real National Aluminium values, and limitations.

### 1.2 In scope — exactly six metrics
1. Revenue growth
2. Profit growth (total PAT growth — see §5)
3. Return on Capital Employed (ROCE)
4. Return on Equity (ROE)
5. Borrowings-to-equity (single-line)
6. Operating cash flow (OCF), including supporting cash-conversion calculations

Supporting input: **Depreciation** (§6.3). **Capital expenditure is unavailable** for this workbook (§9.4, §12) — no capex metric is defined and none may be fabricated from Net Block/CWIP movements or Investing cash flow.

### 1.3 Out of scope
Valuation, DCF, intrinsic value, margin of safety, moat/management scoring, investment recommendations, per-share metrics (EPS etc. — excluded this phase per §3/D-6), thresholds (§13), importer/database/UI (Phase 3+, not authorised by this document).

### 1.4 What this document is not
It does not modify any approved decision, restate the Decision Log in full, or approve any threshold. Where this dictionary and `docs/DECISION_LOG.md` appear to differ, the Decision Log prevails and the discrepancy must be reported, not resolved silently. *(v1.1→v1.2: the former live D-3 discrepancy was resolved by explicit user approval of PDA-1 on 2026-12-24 — the Decision Log's D-3 now reads `EBIT = Operating Profit − Depreciation`, identical to §6.B. No known discrepancy remains.)*

### 1.5 MVP vs defined-but-not-approved calculations (v1.1 clarification)
| Class | Calculations |
|---|---|
| **Approved for MVP** (subject to D-3 resolution for ROCE numerator) | Annual revenue growth, total-PAT growth, ROCE (annual, alternative CE), ROE (annual), Borrowings-to-equity (single-line) (annual), annual OCF + annual/cumulative cash conversion |
| **Defined in this dictionary, NOT approved for MVP** | Quarterly YoY growth (§4.D/§5.D), TTM-vs-prior-TTM flow growth (§4.D), Screener comparison variants (§6.B) — specification only; implementation needs separate approval |
| **Blocked by unresolved decisions** | Quarterly/TTM ROCE, ROE, leverage, conversion (§12 U1–U3); any automatic tiny-base/extreme-value classification (§13 W-items); original-definition ROCE (D-2 insufficient data) |

Defining a calculation here never implies implementation authorisation.

---

## 2. Authority and approved decisions

| Source | Role in this dictionary |
|---|---|
| `docs/DECISION_LOG.md` | **Authority for financial definitions** (D-1…D-8) |
| `docs/PHASE1_WORKBOOK_INSPECTION.md` (§§1–21) | **Authority for source mappings**, row references, reconciliations |
| `docs/research/*` (Phase 1B/1B.1/1B.2 record) | Evidence for D-1 basis and D-6 buyback classifications |
| Extracted CSVs | Values used in §14 examples (verified cell-for-cell against the Data Sheet) |

### 2.1 Decisions incorporated (in substance, not re-litigated)
- **D-1 — Basis:** National Aluminium **annual** data (FY2017–FY2026) is `VERIFIED_STANDALONE` in the legacy combined notation; in the separated model of §3.7 this is **basis = `STANDALONE`, verification = `VERIFIED`, scope = FY2017–FY2026 annual**. Scoped to *this workbook's annual block only*; never generalised. **Quarterly basis was not investigated in Phase 1B (§3.7): basis = `UNKNOWN`, verification = `UNVERIFIED`.** General policy unchanged: consolidated preferred, standalone explicit alternative, never auto-fallback, never mix bases, record basis per dataset, unknown basis stays explicitly flagged.
- **D-2 — Capital employed:** Original `Total Assets − Current Liabilities` = **INSUFFICIENT DATA** for this workbook (no current-liabilities field; `Other Liabilities` r60 must not be relabelled). Alternative `Equity + Reserves + Borrowings` allowed **only** under its exact separately-named label.
- **D-3 — EBIT (corrected by explicit user approval, PDA-1, 2026-12-24):** Application EBIT **excludes** Other Income and is **before** Interest: **`EBIT = Operating Profit − Depreciation`** (= `PBT + Interest − Other Income`). The original D-3 text (`Operating Profit − Depreciation − Interest`) double-subtracted Interest, because workbook Operating Profit is derived before Depreciation, Interest and Other Income (`PBT = Operating Profit + Other Income − Depreciation − Interest`); the correction removes that double-count while preserving D-3's exclude-Other-Income intent (proof in §6.B). Screener's `PBT + Interest` remains comparison-only. The superseded formula and its values are retained in §14.3 only as clearly-marked history.
- **D-4 — Debt label:** Exactly **"Borrowings-to-equity (single-line)"**; `Borrowings` unverified as total interest-bearing debt; no ST/LT split.
- **D-5 — ROE:** `Total PAT ÷ Average total equity`, with non-equivalence-to-owner-attributable-ROE disclosure; FY2017 average ROE = **INSUFFICIENT DATA** (no closing-equity substitution).
- **D-6 — Share count:** FY2019 and FY2021 reductions are **`VERIFIED_BUYBACK`** (see §2.2). No per-share calculations in this phase.
- **D-7 — Units:** ₹ crore is this workbook's working unit (verified by `shares × face value = share capital`, 10/10 years); **unit validation at import for every future workbook**; never assume ₹ crore universally.
- **D-8 — Periods:** FY2026 annual, Sep-2026 quarterly, and Trailing TTM are **three distinct concepts**; never mix.

### 2.2 D-6 reconciliations (recorded for traceability; not used in any formula here)
- FY2019: 1,932,928,884 − 67,311,386 = 1,865,617,498 (letter 10 Dec 2018, Reg. 11; NSDL; AR2018-19 Note 17.1)
- FY2021: 1,865,617,498 − 28,985,711 = 1,836,631,787 (letter 18 Mar 2021, Reg. 11; NSDL Annexure-A; corrected capital ₹9,183,158,935)

---

## 3. Shared data and period conventions

### 3.1 Workbook structure (verified fact)
The only stored values are on the **Data Sheet**; the four presentation sheets (`Profit & Loss`, `Quarters`, `Balance Sheet`, `Cash Flow`) contain formulas only (cached values blank in this file). A future importer must read the Data Sheet by **heading blocks and field labels**, never by hard-coded row numbers alone (inspection §2). Column A = field label; each subsequent column = one period, oldest first.

### 3.2 Reporting periods — three distinct concepts (D-8)
| Concept | National Aluminium instance | Nature |
|---|---|---|
| **Annual** | FY2017…FY2026, year-ends 31 Mar (Data Sheet rows 15–31, 55–72, 80–93) | Full-year flows + year-end stocks |
| **Quarter** | 30 Jun 2024 … 30 Sep 2026, 10 quarters (rows 40–50) | Single-quarter flows; **no balance-sheet block** |
| **Trailing TTM** | P&L sheet column L = `SUM(Quarters!H:K)` = Dec-2025 + Mar-2026 + Jun-2026 + Sep-2026 quarters | Sum of 4 quarters ending 30 Sep 2026 |

Rules: (i) an annual flow must never be compared directly with a single quarter or a TTM flow; (ii) TTM growth/ratios are only defined against a **prior TTM** (the 4 quarters ending one year earlier) or another explicitly defined comparable-period calculation; (iii) balance-sheet-based metrics (ROCE-average, ROE-average, Borrowings-to-equity) are **annual only** for this workbook because no quarterly balance sheet exists; (iv) every result must carry its period concept (§11).

### 3.3 Period flows vs point-in-time stocks
- **Period flows** (accrued over the period): Sales, Net profit, Depreciation, Interest, Other Income, Operating Profit (derived), Cash from Operating Activity.
- **Point-in-time stocks** (at period-end date): Equity Share Capital, Reserves, Borrowings, and every sum of them (Total Equity, Capital Employed).
- Growth/conversion formulas use flows; average-denominator formulas (§6, §7) use opening+closing stocks. A stock must never be divided into a flow of a *different* period concept without an approved definition.

### 3.4 Opening balances
Average-based metrics need the **prior year-end closing stock** as opening. FY2017 has no FY2016 closing in this file ⇒ FY2017 average-ROE and average-ROCE are **INSUFFICIENT DATA** (never substitute closing-only and label it "average"). The future engine must treat a missing opening balance as missing data, not zero.

### 3.5 Missing data, gaps, restatements
- Missing input ⇒ metric = **INSUFFICIENT DATA** for that period. Missing is **never** silently converted to 0, in inputs or in intermediate sums.
- A gap (non-adjacent prior period) breaks YoY growth for the year after the gap (no growth % across a gap; absolute change may still be shown only if explicitly labelled cross-gap — default: suppress).
- **Duplicate records (PDA-5C — binding):** if a dataset version contains duplicate `(dataset, period, concept)` records, the **whole dataset version is rejected at import**. Duplicates must never be silently merged, averaged, overwritten, or arbitrarily selected between. (A *restatement* is not a duplicate: it arrives as a new dataset version with provenance per (iii) below; duplicates *within* one version are rejected.)
- **Restatement policy (v1.1):** (i) *Selection* — within a dataset version, the **latest restated comparative** for a period supersedes earlier values for that period (e.g. workbook FY2022 OCF follows the AR2022-23 comparative ₹4,049.61 cr, not AR2021-22-as-printed ₹3,958.35 cr — audit §4 item 3); (ii) *Preservation* — the originally imported observation is **retained as a superseded record**, never overwritten/deleted; (iii) *Provenance* — each restatement records source document, source location, restatement date/context where known, and the superseded value; (iv) *Reproducibility* — every metric result records the dataset version used (§11), so a historical calculation can be reproduced from the data version available at that time; (v) bases/periods must never be mixed to "fill" a gap.

### 3.5a TTM construction from source data (v1.1 — mandatory)
1. TTM values are computed **only from stored quarterly Data Sheet values** (quarterly block rows 41–50). Presentation-sheet formulas (`Profit & Loss` col L `SUM(Quarters!H:K)`) and any cached values must **never** be depended upon (cached values are blank in this file; Excel recalculation is not guaranteed).
2. **Exact flow mappings:** Sales r42 · Other Income r44 · Depreciation r45 · Interest r46 · Profit before tax r47 · Tax r48 · Net profit r49 · Operating Profit r50 (stored quarterly) · Expenses r43 (for V6 only). TTM of a flow = sum of its 4 quarterly values. There is **no quarterly balance-sheet/CF block**, so no stock or OCF TTM exists from this workbook.
3. Each TTM requires **4 consecutive quarters**, all present and valid; a missing/invalid quarter ⇒ **no TTM result** (never substitute the annual figure, never partial-sum).
4. Every TTM is labelled by its **end date** (e.g. "TTM ending 30 Sep 2026 = Dec-2025 + Mar-2026 + Jun-2026 + Sep-2026 quarters").
5. All 4 quarters must share basis/unit consistency (§3.7) — for this workbook quarterly basis is UNKNOWN/UNVERIFIED, so TTM results inherit that status.
6. **Comparison windows:** TTM growth compares the 4 quarters ending at T0 vs the 4 quarters ending 12 months earlier (8 quarters total). Non-consecutive quarters never form a TTM.

### 3.6 Units (D-7)
Working unit for this workbook: **₹ crore** for all monetary inputs/outputs; share counts absolute; ratios unitless; growth/return outputs in %. Percentage-point vs percent must be distinguished in display (not specified numerically here — Phase 3 display decision, recorded §12).

### 3.7 Statement basis vs verification status (D-1, separated model v1.1)
Basis and verification are **separate fields** (v1.0's single `basis` ∈ {STANDALONE, CONSOLIDATED, UNVERIFIED} conflated them — corrected):

| Field | Values | Meaning |
|---|---|---|
| `statement_basis` | `STANDALONE` \| `CONSOLIDATED` \| `UNKNOWN` | What the figures purport to be |
| `basis_verification_status` | `VERIFIED` \| `UNVERIFIED` \| `DISPUTED` | Whether that claim has been evidenced |
| `evidence_scope` | e.g. `FY2017–FY2026 annual` | Exact periods/blocks the evidence covers |
| `evidence_reference` | document ID | Investigation supporting the status |

**Applied to this workbook (Phase 1B evidence inspected):**
- **Annual block (FY2017–FY2026):** `statement_basis=STANDALONE`, `basis_verification_status=VERIFIED`, scope `FY2017–FY2026 annual` (140 item-years; 47 discriminating, 47/47 standalone — D1 investigation §2, audit §5). Legacy combined notation `VERIFIED_STANDALONE` may be cited only with this scope attached.
- **Quarterly block (Jun-2024–Sep-2026):** Phase 1B compared **annual** workbook values only (`NATIONAL_ALUMINIUM_annual.csv` is its stated source). **No quarterly item was compared against Screener-SA/CO quarterly pages or annual reports. Quarterly basis is therefore `statement_basis=UNKNOWN`, `basis_verification_status=UNVERIFIED`.** Annual verification must not be extended to quarterly data.
- **TTM:** inherits the (unverified/unknown) status of its 4 underlying quarters; a TTM must never be labelled verified-standalone on annual evidence.
- Metrics computed on UNVERIFIED-basis data may be calculated but must carry the status visibly and make no basis-specific claim (D-1 design requirement). Never mix bases or verified/unverified blocks in one calculation.
- **Evidence needed to resolve quarterly basis:** the Phase 1B discriminating comparison repeated on quarterly fields (Sales r42, Net profit r49, PBT r47, Operating Profit r50, etc.) against Screener SA/CO quarterly representations and/or audited quarterly results/AR quarterlies, with JV-line absence checked per quarter — a separate investigation task, not assumed here (§12 U12).
- **PDA-3 (2026-12-24): DEFERRED.** The quarterly-basis investigation is **not commissioned**. Quarterly stays `UNKNOWN/UNVERIFIED` and TTM inherits it; no quarterly figure may be represented as basis-verified; no quarterly/TTM ratios in Phase 3a. Reconsider only when quarterly/TTM presentation is separately scoped and authorised.

### 3.8 Validation-status vocabulary (used throughout)
`VALID` · `VALID_WITH_WARNING` (usable, limitation shown) · `INSUFFICIENT_DATA` (input/opening missing) · `NOT_MEANINGFUL` (arithmetically computable, economically misleading — e.g. growth from a zero/negative base; underlying values still shown) · `UNDEFINED` (division by zero) · `NOT_EVALUABLE` (a reconciliation/check that cannot be evaluated because an input is missing — **never reported as passed**; §10.4). The future engine must distinguish these; none may collapse into a numeric 0. Statuses combine with reason codes (§10.5) — neither alone suffices.
- **Metric vs dataset status (PDA-5B — binding):** a metric's status reflects **only its own inputs and calculation**. Dataset-level caveats (e.g. U10 FY2022 quirks, D-1 evidence limits) do **not** automatically downgrade metric status; they remain visible at dataset level, and any caveat that materially affects a specific metric must be disclosed **against that metric** (as a warning/disclosure, with status per the metric's own rules).

---

## 4. Revenue growth

### A. Definition and purpose
- **Exact name:** Revenue growth.
- **Measures:** year-on-year percentage change in annual Sales (revenue). Companion figures: absolute change (₹ crore) and multi-year CAGR under the endpoint rules below.
- **Why examined:** top-line trajectory/scale direction for a value-investing review.
- **Does not measure:** profitability, cash generation, volume vs price split, or organic vs acquired growth (none separable in this workbook).
- **Examine alongside:** profit growth (§5), ROCE (§6), OCF (§9). Never confuse Sales with Operating Profit or Other Income.

### B. Formula
- **Approved (annual YoY):** `Revenue Growth_t (%) = ((Sales_t − Sales_{t−1}) / Sales_{t−1}) × 100`, where both Sales are annual flows for **adjacent** financial years, same dataset/basis/unit.
- **CAGR (supporting, annual endpoints only):** `CAGR (%) = ((Sales_end / Sales_start)^(1/n) − 1) × 100`, where `n` = number of year intervals between the two year-ends (e.g. FY2017→FY2026 ⇒ n = 9). **Path rules (v1.1):**
  - *Endpoints:* only when start > 0 **and** end > 0; zero/negative endpoint ⇒ suppress (undefined/sign-inverted), show absolute change + labels.
  - *Missing/non-consecutive periods:* if any year inside the interval is missing, `n` cannot be certified ⇒ **no CAGR** (never compute as if the interval were complete); report endpoints + absolute change only.
  - *Intervening ≤ 0 values:* if any intermediate year ≤ 0 (loss/zero year), the endpoint arithmetic may still exist, but it must be presented **only with explicit path qualification** ("endpoint CAGR across intervening loss-making period(s) — path not monotonic growth"; list the ≤0 periods) and never as uncomplicated growth. The *mathematical* result and its *investment interpretation* are distinguished in display.
  - *Restated comparatives:* endpoints/intermediates use the dataset version's selected restated values (§3.5); the version is recorded (§11).
  - National Aluminium Sales/PAT FY2017→FY2026 intervals contain no ≤0 or missing year (PAT FY2020 = +138.23 > 0) ⇒ endpoint CAGR computable; path qualification still applies narratively (FY2020 collapse/near-zero inside window).
- Units: inputs ₹ crore; output %. Uses period flows; no opening stock required. Annual is the approved concept; quarterly YoY (same quarter prior year) and TTM-vs-prior-TTM are defined in §D but **not** part of the annual MVP display unless separately approved.

### C. Required raw inputs
| Conceptual name | Exact source label | Sheet / row | Unit | Stored/Derived | Mandatory | Available (NALCO)? | Limitations |
|---|---|---|---|---|---|---|---|
| Sales (annual) | `Sales` | Data Sheet r17 (annual P&L block) | ₹ cr | Stored | Yes (current + prior) | ✅ all 10 yrs | FY2022 presentation-dependent (D-1 caveat); pre-GST years net of excise in workbook/Screener presentation |
| Sales (quarterly) | `Sales` | Data Sheet r42 (quarterly block) | ₹ cr | Stored | Only for quarterly variant | ✅ Jun-24–Sep-26 | No annual comparability without summing 4 quarters |

### D. Period requirements
- **Annual:** adjacent March year-ends; minimum 2 years for one YoY value; CAGR needs ≥2 positive endpoints + stated n.
- **Quarterly (defined, optional):** same quarter one year earlier (4 quarters back); requires 5+ quarters for first value.
- **TTM:** TTM_t vs TTM_{t−12m}; requires 8 quarters of flow data. Never TTM vs single quarter, never TTM vs annual.
- Missing prior year / non-adjacent gap ⇒ that YoY = INSUFFICIENT_DATA (gap rule §3.5).

### E. Edge cases
| Case (prior → current) | Behaviour |
|---|---|
| Positive → positive | Ordinary %, VALID |
| Zero → positive | % UNDEFINED (÷0); show absolute change + label "turnaround from zero base" |
| Negative → positive | % NOT_MEANINGFUL (sign-flip base); show absolute change + "negative-to-positive turnaround" label |
| Positive → negative / zero | % computable if prior > 0 (e.g. −150% to negative) — show % **and** absolute change, label deterioration |
| Negative → negative | % NOT_MEANINGFUL (a "fall" in losses can print as positive %); show absolute change + loss-change label |
| Very small positive prior | % arithmetically valid; absolute change always alongside. **No automatic tiny-base classification** — trigger UNRESOLVED (§10.6, §13-W1); a manual example note may accompany a documented case |
| Missing prior | INSUFFICIENT_DATA |

### F. Validation requirements
Sources same dataset/basis/unit; periods adjacent & both annual (or both same-concept quarterly/TTM); Sales ≥ 0 expected — a present but negative Sales value ⇒ `VALID_WITH_WARNING` + show input and warning; never silently convert to zero/missing (**PDA-5A**); CAGR only pos→pos with n = actual year-interval count.

### G. Example calculation (actual values, §14.1)
FY2022: ((14,214.58 − 8,955.79)/8,955.79)×100 = **+58.72%**, absolute +₹5,258.79 cr. FY2020: −26.33% (real cyclical drop, not error). CAGR FY2017→FY2026 = **+10.04%/yr** over n = 9.

### H. Known limitations
- *Workbook:* FY2022 Sales presentation-dependent (D-1); excise presentation pre-GST.
- *Formula:* % growth from small bases exaggerates; CAGR hides path volatility (FY2020 collapse inside the window).
- *Interpretation:* revenue ≠ profit/cash; price/volume and inorganic effects inseparable here.
- *Importer:* must preserve annual/quarterly/TTM distinction and adjacency (§§3.2, 3.5).

---

## 5. Profit growth

### A. Definition and purpose
- **Exact name:** Profit growth — **labelled "total PAT growth"** in every output (D-5 limitation applies to the numerator concept).
- **Measures:** YoY % change in total Net profit (PAT), plus absolute PAT change.
- **Why examined:** bottom-line trajectory of the whole enterprise.
- **Does not measure:** profit attributable to owners (no attributable-PAT/NCI split exists), margin quality, or cash conversion (see §9).
- **Examine alongside:** revenue growth (§4) for operating leverage, ROE (§7) for equity return, cash conversion (§9.3) for cash backing. **Never label this owner-attributable profit growth.**

### B. Formula
- **Approved:** `Total PAT Growth_t (%) = ((PAT_t − PAT_{t−1}) / PAT_{t−1}) × 100`; adjacent annual PAT flows, same basis/unit. Absolute change `PAT_t − PAT_{t−1}` (₹ cr) is a **mandatory companion display**, never optional.
- CAGR: same endpoint/non-negativity rules as §4.B applied to PAT.
- Annual flow; no opening stock. Quarterly/TTM variants defined as in §4.D (flow concepts only).

### C. Required raw inputs
| Conceptual name | Exact source label | Sheet / row | Unit | Stored/Derived | Mandatory | Available? | Limitations |
|---|---|---|---|---|---|---|---|
| Total PAT (annual) | `Net profit` | Data Sheet r30 | ₹ cr | Stored | Yes (current + prior) | ✅ all 10 yrs | **Total PAT only** — no owners/NCI split; label accordingly |
| Total PAT (quarterly) | `Net profit` | Data Sheet r49 | ₹ cr | Stored | Quarterly variant only | ✅ | Same total-PAT limitation |

### D. Period requirements
Identical structure to §4.D (adjacent years; quarterly = same quarter prior year; TTM vs prior TTM; gaps suppress %).

### E. Edge cases
| Case | Behaviour |
|---|---|
| Profit → profit | Ordinary %; absolute change mandatory alongside. Tiny prior profit: **no automatic flag** (trigger UNRESOLVED, §10.6/W1) — manual example note only where documented (FY2021 below) |
| Loss → profit | % NOT_MEANINGFUL; label "turnaround (loss to profit)", show absolute change |
| Profit → loss | If prior > 0, % computable (≤ −100% possible when crossing zero); show % + absolute + "deterioration to loss" label |
| Loss → loss | % NOT_MEANINGFUL; show absolute change ("loss narrowed/widened by ₹… cr") |
| Zero prior | % UNDEFINED; absolute change + from-zero label |
| Negative current, positive prior (etc.) | As above — never report a bare % without the absolute change and sign-context label |

**FY2021 teaching case (manual example note — NOT an automatic rule, §10.6):** PAT ₹138.23 cr (FY2020) → ₹1,299.53 cr (FY2021) = **+840.12%**, absolute **+₹1,161.30 cr**. The % is arithmetically correct and economically distorted by the small FY2020 base. This explanatory note is documented manually for this case; it must not be generalised into a trigger, and no automatic tiny-base classification exists until separately approved (§13-W1). Absolute change must always accompany the %.

### F. Validation requirements
As §4.F, plus: label must read total-PAT growth; reconciliation `PBT − Tax = Net profit` is a source-data check (§10) — failure ⇒ VALID_WITH_WARNING/INSUFFICIENT_DATA per §10 rules, never silent repair.

### G. Example calculation (§14.2)
FY2021: +840.12% with +₹1,161.30 cr absolute (manual tiny-base note on this example only — **not** an automatic warning; §5.E/§10.6). FY2020: −92.02% (−₹1,594.17 cr). PAT CAGR FY2017→FY2026 (both positive): +27.17%/yr, n = 9 — with path caveat (FY2020 near-zero inside window).

### H. Known limitations
- *Workbook:* total PAT only; no attributable split; exceptional items not broken out (single `Other Income` r25; `Other Expenses` r24 even negative in FY2021) — growth includes non-recurring effects inseparably.
- *Formula:* % explodes near zero base; sign-crossing % misleading.
- *Interpretation:* PAT growth ≠ owner earnings growth ≠ cash growth.
- *Importer:* must carry the total-PAT label into every derived output (ROE §7, conversion §9).

---

## 6. Return on Capital Employed (ROCE)

### A. Definition and purpose
- **Canonical metric name:** `ROCE (alternative capital-employed basis)`.
- **Optional shorter display label:** `ROCE (Eq+Res+Borr basis)`.
- **Mandatory disclosure (must accompany the metric wherever displayed):** *"Capital employed uses the alternative Equity+Reserves+Borrowings basis (Decision Log D-2), not Total Assets − Current Liabilities (insufficient data for this workbook). EBIT excludes Other Income and is before Interest (approved D-3 formula: Operating Profit − Depreciation; §B)."*
- **Measures:** operating return (EBIT excluding non-operating Other Income, before financing cost) per rupee of average alternative-basis capital employed.
- **Why examined:** how productively the capital base generates operating profit, before financing/tax effects in the numerator.
- **Does not measure:** conventional ROCE on `Total Assets − Current Liabilities` (insufficient data here, D-2); return to shareholders (see ROE §7); cash return (see §9).
- **Examine alongside:** ROE (§7), Borrowings-to-equity (§8), OCF (§9). A gap between application ROCE and Screener ROCE is expected and explained by the EBIT treatment — never "fixed" to force agreement.

### B. Formula — approved D-3 (PDA-1, 2026-12-24)
- **Workbook definitions (verified facts):** annual Operating Profit is derived **before** Depreciation, Interest and Other Income (`Profit & Loss` sheet: `Expenses = SUM(Data Sheet r18, r20:r24, −r19)`; `Operating Profit = Sales − Expenses`; inspection §10, re-verified Phase 2.1 from sheet XML). The workbook identity is:
  `PBT = Operating Profit + Other Income − Depreciation − Interest` (exact, 10/10 years).
- **History (superseded, retained for auditability):** D-3 as originally approved read `Operating Profit − Depreciation − Interest`, which double-counts Interest because Operating Profit never deducted it. On 2026-12-24 the user explicitly approved PDA-1 correcting D-3; the Decision Log now carries the corrected formula below. The superseded formula and its values appear in §14.3 only as clearly-marked history and must never be implemented.
- **Approved application EBIT (D-3 as corrected):**
  `EBIT = Operating Profit − Depreciation`
  Equivalent identity: `EBIT = PBT + Interest − Other Income`.
  Derivation: `PBT = EBIT + Other Income − Interest` ⟹ `EBIT = PBT + Interest − Other Income = (Operating Profit + Other Income − Depreciation − Interest) + Interest − Other Income = Operating Profit − Depreciation`. ∎ Other Income remains excluded; Interest is before-the-line (not subtracted) because Operating Profit is already before Interest.
- **FY2022 proof:** Operating Profit 4,550.50 − Depreciation 836.59 = **EBIT ₹3,713.91 cr**. Screener comparison `PBT + Interest` = 3,954.87 + 23.13 = ₹3,978.00 cr. Difference = **₹264.09 cr = Other Income exactly** (v1.0's ₹287.22 cr gap conflated Interest 23.13 with Other Income).
- **Approved capital employed (alternative basis only, D-2):** `Capital Employed (Equity+Reserves+Borrowings basis) = Equity Share Capital + Reserves + Borrowings` (year-end stocks).
- **Average (PDA-4 — binding):** `Average Capital Employed = (Opening CE + Closing CE) / 2`, computed from **exact, unrounded** internal values (averaging two 2dp stocks can yield .xx5 precisely — e.g. FY2022 AvgCE = 11,679.275). Only the final ROCE % is display-rounded. The 2dp figures shown in §14 tables are display forms of the exact averages.
- **Application ROCE:** `ROCE (%) = EBIT / Average Capital Employed × 100` (with approved EBIT above).
- **Original definition:** `Capital Employed = Total Assets − Current Liabilities` ⇒ **INSUFFICIENT DATA** for this workbook (no CL field). Never substitute `Other Liabilities` (r60) for CL.
- **Comparison-only variant:** Screener EBIT `= PBT + Interest` (includes Other Income) over the same average CE ⇒ Screener-displayed ROCE. Record/display separately, labelled comparison-only. The application formula must never be changed to match Screener.
- Units: EBIT ₹ cr (flow); CE ₹ cr (stock); ROCE %. **Annual only** for this workbook (no quarterly balance sheet). Opening CE required ⇒ **FY2017 = INSUFFICIENT DATA**.

### C. Required raw inputs
| Conceptual name | Exact source label | Sheet / row | Unit | Stored/Derived | Mandatory | Available? | Limitations |
|---|---|---|---|---|---|---|---|
| Derived Operating Profit | — (derived, see §6 derivation note) | P&L sheet formula; verified §10 | ₹ cr | **Derived** | Yes | ✅ derivable, 10/10 yrs | Not a Data Sheet row annually (quarterly r50 *is* stored — different concept, annual derivation applies) |
| Depreciation | `Depreciation` | Data Sheet r26 | ₹ cr | Stored | Yes | ✅ | Supporting input; P&L charge |
| Interest | `Interest` | Data Sheet r27 | ₹ cr | Stored | **No** (approved EBIT) / comparison + V1 only | ✅ | Not subtracted in approved EBIT (Operating Profit is before Interest); needed for Screener variant & reconciliation |
| Other Income | `Other Income` | Data Sheet r25 | ₹ cr | Stored | Only for comparison variant + reconciliation | ✅ | Single line, no exceptional split; FY2022 unexplained Δ (D-1) |
| Profit before tax | `Profit before tax` | Data Sheet r28 | ₹ cr | Stored | Comparison variant + reconciliation | ✅ | — |
| Equity Share Capital | `Equity Share Capital` | Data Sheet r57 | ₹ cr | Stored (stock) | Yes (open + close) | ✅ | — |
| Reserves | `Reserves` | Data Sheet r58 | ₹ cr | Stored (stock) | Yes (open + close) | ✅ | — |
| Borrowings | `Borrowings` | Data Sheet r59 | ₹ cr | Stored (stock) | Yes (open + close) | ✅ | Single-line, composition unverified (D-4) — part of alternative CE by D-2 approval |

**Operating Profit derivation (verified fact, inspection §10–§11; sheet XML re-verified Phase 2.1):**
Workbook formula (`Profit & Loss` sheet): `Expenses = SUM('Data Sheet'!r18, 'Data Sheet'!r20:r24, −1×'Data Sheet'!r19)`; `Operating Profit = Sales − Expenses`. Expanded with the same sign convention:
`Operating Profit = Sales − (Raw Material Cost − Change in Inventory + Power and Fuel + Other Mfr. Exp + Employee Cost + Selling and admin + Other Expenses)`.
- **Sign convention for `Change in Inventory` (r19) — explicit:** it is **subtracted** inside Expenses (i.e. **added** within the bracket as `Raw Material Cost − Change in Inventory`): a **positive** stored Change in Inventory *reduces* expenses (inventory build-up credited against material cost); a **negative** stored value (e.g. FY2018 −47.43, FY2026 −173.72) *increases* expenses. This convention is verified for **this workbook only** — do not generalise to other formats without re-verifying their formulas (§12 U4).
- Rows: `Sales` r17, `Raw Material Cost` r18, `Change in Inventory` r19, `Power and Fuel` r20, `Other Mfr. Exp` r21, `Employee Cost` r22, `Selling and admin` r23, `Other Expenses` r24. Reconciliation `Operating Profit + Other Income − Depreciation − Interest = PBT` holds exactly (0.00 diff) for all 10 years (§10). No row has been invented; if a future workbook lacks any component row, Operating Profit — and therefore application EBIT/ROCE — is INSUFFICIENT DATA for that dataset (UNRESOLVED mapping per dataset, §12).

**Screener ROCE recorded separately:** Balance Sheet sheet r24 formula `(PBT + Interest) × 2 / (opening CE + closing CE)`, CE as above; FY2017 blank (no prior year). The engine records this variant distinctly; it is never the application result.

### D. Period requirements
Annual only. Minimum: current EBIT flow + opening & closing CE stocks (⇒ first computable year is FY2018 here). Quarterly ROCE is **not defined** for this workbook (no quarterly CE stocks; quarterly Operating Profit r50 exists but averaging quarterly EBIT against annual CE would mix concepts — prohibited). **Quarterly EBIT (for consistency, flow only):** `Quarterly EBIT = Operating Profit (stored r50) − Depreciation (r45)` — Interest (r46) is **not** subtracted, identically to the annual approved formula; e.g. Sep-2026 quarter: 2,410.56 − 177.74 = ₹2,232.82 cr (the superseded v1.0/D-3-as-originally-written value ₹2,223.26 cr wrongly subtracted Interest — history only). Quarterly EBIT alone yields no ROCE without quarterly CE. TTM EBIT (flow) = Σ4 quarters of (r50 − r45) (TTM ending Sep-2026 = ₹8,893.47 cr) — TTM *ROCE* additionally needs TTM-end CE stocks (unavailable quarterly) ⇒ **UNRESOLVED/not approved** (§12); do not implement inventively. Quarterly/TTM EBIT inherits UNKNOWN/UNVERIFIED basis (§3.7); PDA-3 deferred (2026-12-24) — no quarterly/TTM ratios in Phase 3a.

### E. Edge cases
| Case | Behaviour |
|---|---|
| EBIT > 0, AvgCE > 0 | VALID % |
| EBIT < 0 (e.g. FY2020 −40.60 under approved formula) | Negative % shown as-is (operating loss signal); VALID_WITH_WARNING noting Other Income excluded |
| AvgCE = 0 | UNDEFINED; show EBIT + CE inputs |
| AvgCE < 0 (negative capital employed) | NOT_MEANINGFUL — suppress % headline, show inputs; a "return" on negative capital has no economic reading |
| Missing opening CE (FY2017) | INSUFFICIENT_DATA (both variants) |
| Missing any component (any year) | INSUFFICIENT_DATA for that year; never zero-fill |
| Extreme % (tiny AvgCE) | Value shown with inputs; **no automatic extreme-value classification** — trigger UNRESOLVED (§13 W2); manual explanatory note only where documented |

### F. Validation requirements
Operating-Profit→PBT reconciliation (§10) must pass or ROCE = VALID_WITH_WARNING/INSUFFICIENT_DATA per §10; CE components same basis/unit/adjacent year-ends; alternative-basis label + D-2/D-3 disclosures mandatory; comparison variant stored separately with its own label.

### G. Example calculation (§14.3)
FY2022 (approved EBIT): ₹3,713.91 cr ÷ AvgCE ₹11,679.275 cr (exact) = **31.80%** (unrounded 31.799148…%); Screener variant ₹3,978.00 cr ⇒ 34.06% (difference = Other Income ₹264.09 cr ⇒ 2.26pp). FY2020: **−0.40%** (approved EBIT −40.60; negative). FY2017: INSUFFICIENT_DATA. Full table incl. superseded v1.0 column (history only): §14.3.

### H. Known limitations
- *Workbook:* original CE definition insufficient-data; `Other Liabilities` undifferentiated (alternative CE = Total Assets − Other Liabilities exactly, which ≠ Total Assets − CL unless Other Liabilities were all current — false in general, inspection §18.3a).
- *Formula:* alternative CE may differ materially from conventional ROCE denominators; EBIT excl. OI diverges most in weak years (FY2020 sign flip vs PBT-based variant).
- *Interpretation:* not equivalent to conventional ROCE; do not benchmark against published ROCE computed on CL-based CE without disclosure.
- *Importer:* Operating Profit derivation must be re-verified per workbook (§10); label/disclosure carriage is mandatory.

---

## 7. Return on Equity (ROE)

### A. Definition and purpose
- **Exact name:** ROE — displayed with mandatory qualifier **"(total PAT / average total equity)"**.
- **Measures:** total PAT earned per rupee of average total equity (share capital + reserves).
- **Why examined:** shareholder-capital productivity at whole-enterprise level.
- **Does not measure:** owner-attributable ROE (no attributable PAT/equity or NCI fields exist — D-5). 
- **Examine alongside:** ROCE (§6) (leverage gap between the two is informative), Borrowings-to-equity (§8), profit growth (§5).

### B. Formula
- **Approved:** `Total Equity (year-end) = Equity Share Capital + Reserves`; `Average Total Equity = (Opening + Closing)/2` computed **exactly from unrounded internal values — round only the final ROE %** (PDA-4); `ROE (%) = Total PAT / Average Total Equity × 100`.
- Units: PAT ₹ cr (flow); equity ₹ cr (stock); %. **Annual only.** FY2017 = **INSUFFICIENT DATA** (no FY2016 opening). **Never substitute closing equity** and present it as average ROE (D-5). (Screener's year-end-equity variant, Balance Sheet r23, is a different formula — comparison only if recorded, never the application result.)
- Mandatory disclosures on every display: total-PAT/total-equity basis; not equivalent to owner-attributable ROE; missing attributable/NCI inputs.

### C. Required raw inputs
| Conceptual name | Exact source label | Sheet / row | Unit | Stored/Derived | Mandatory | Available? | Limitations |
|---|---|---|---|---|---|---|---|
| Total PAT | `Net profit` | Data Sheet r30 | ₹ cr | Stored (flow) | Yes | ✅ | Total, not attributable (D-5) |
| Equity Share Capital | `Equity Share Capital` | Data Sheet r57 | ₹ cr | Stored (stock) | Yes, open+close | ✅ | — |
| Reserves | `Reserves` | Data Sheet r58 | ₹ cr | Stored (stock) | Yes, open+close | ✅ | — |
| Total Equity | derived sum r57+r58 | — | ₹ cr | Derived | Yes | ✅ FY17–26 closing; FY16 opening ❌ | No NCI split available |

### D. Period requirements
Annual adjacent year-ends; minimum 2 year-ends ⇒ first value FY2018 here. No quarterly/TTM ROE defined (no quarterly equity stocks).

### E. Edge cases
| Case | Behaviour |
|---|---|
| PAT > 0, AvgEq > 0 | VALID % |
| PAT < 0 | Negative % shown (loss-making return); VALID_WITH_WARNING |
| PAT = 0 | 0.00% arithmetically — display inputs; do not confuse with missing (missing ⇒ INSUFFICIENT_DATA, distinct) |
| AvgEq = 0 | UNDEFINED |
| AvgEq < 0 | NOT_MEANINGFUL headline; show PAT + opening/closing equity |
| Tiny positive AvgEq | Value shown with inputs; **no automatic extreme/tiny classification** — trigger UNRESOLVED (§10.6, §13-W3); manual note only where documented |
| Missing opening (FY2017) | INSUFFICIENT_DATA |

### F. Validation requirements
Equity = r57+r58 both year-ends; adjacency; total-PAT/total-equity + non-equivalence disclosures mandatory; PBT−Tax reconciliation (§10) as source check.

### G. Example calculation (§14.4)
FY2022: ₹2,951.97 cr ÷ ₹11,617.67 cr = **25.41%** (unrounded 25.409311…%). FY2026: **29.15%** (unrounded 29.145456…%). FY2017: INSUFFICIENT_DATA. Full table: §14.4.

### H. Known limitations
- *Workbook:* no attributable PAT/equity, no NCI — ratio is whole-enterprise, not owner return.
- *Formula:* average-stock denominator sensitive to year-end anomalies (single snapshot pair); buyback-era equity (D-6) is already reflected in r57 — no adjustment in this metric.
- *Interpretation:* not comparable to published owner-attributable ROE without disclosure.
- *Importer:* must never backfill FY2016 opening from another source/label silently.

---

## 8. Borrowings-to-equity (single-line)

### A. Definition and purpose
- **Exact approved label (only permitted label):** `Borrowings-to-equity (single-line)`.
- **Measures:** year-end single-line `Borrowings` relative to year-end total equity. A leverage *indicator* on this workbook's own definitions.
- **Why examined:** balance-sheet leverage snapshot alongside profitability.
- **Does not measure:** total interest-bearing debt-to-equity (composition unverified, D-4); net debt (no netting of `Cash & Bank` r69 is approved in this metric); maturity risk (no split exists).
- **Examine alongside:** ROCE/ROE (§§6–7), OCF (§9). **Never present as a fully verified conventional debt-to-equity ratio.**

### B. Formula
- **Approved:** `Borrowings-to-equity (single-line) = Borrowings / (Equity Share Capital + Reserves)` — both year-end stocks, same date/basis/unit.
- Units: ratio (×), unitless. **Point-in-time** (no averaging). Annual only here (no quarterly stocks).
- Mandatory disclosure on every display: *"The workbook's Borrowings field has not been verified as total interest-bearing debt; no short-term/long-term split is available."*
- Alternative formulas (total-liabilities/equity, net-debt/equity): **not approved** in Phase 2; do not silently include all liabilities as debt.

### C. Required raw inputs
| Conceptual name | Exact source label | Sheet / row | Unit | Stored/Derived | Mandatory | Available? | Limitations |
|---|---|---|---|---|---|---|---|
| Borrowings | `Borrowings` | Data Sheet r59 | ₹ cr | Stored (stock) | Yes | ✅ | Single line; composition unknown; ST/LT split ❌; may exclude debt-like items inside `Other Liabilities` r60 |
| Equity Share Capital | `Equity Share Capital` | Data Sheet r57 | ₹ cr | Stored (stock) | Yes | ✅ | — |
| Reserves | `Reserves` | Data Sheet r58 | ₹ cr | Stored (stock) | Yes | ✅ | — |
| Total Equity | derived r57+r58 | — | ₹ cr | Derived (stock) | Yes | ✅ | `Total` r61 is liabilities-side total, **not** equity — never use as denominator |

### D. Period requirements
Same year-end for numerator and denominator; annual. No opening balance needed. Missing year ⇒ INSUFFICIENT_DATA for that year.

### E. Edge cases
| Case | Behaviour |
|---|---|
| Equity > 0, Borrowings ≥ 0 | VALID ratio (NALCO: 0.0012–0.0101 — near-zero leverage on this line) |
| Equity = 0 | UNDEFINED |
| Equity < 0 | NOT_MEANINGFUL headline (sign-inverted); show both inputs + negative-equity warning |
| Borrowings < 0 | Data anomaly (negative debt stock impossible) ⇒ `VALID_WITH_WARNING` + show input and warning (**PDA-5A**); never ABS(), zero-fill, or treat as missing. If the balance-sheet identity depending on Borrowings MISMATCHes, §10.4 failure status applies instead |
| Borrowings = 0, Equity > 0 | Ratio 0.0000 is a **real** zero (distinct from missing) — display inputs |
| Missing any input | INSUFFICIENT_DATA |
| Extreme ratio | Show inputs (tiny-equity effect); **no automatic extreme-value classification** — trigger UNRESOLVED (§10.6, §13-W4); no financial debt threshold approved (§13-T4) |

### F. Validation requirements
Balance-sheet identity `Equity+Reserves+Borrowings+Other Liabilities = Total (liabilities)` (§10) as source check; exact label + D-4 disclosure mandatory; cross-company comparability warning (reporting structures differ — §H).

### G. Example calculation (§14.5)
FY2026: ₹59.83 cr ÷ ₹21,862.76 cr = **0.0027×** (unrounded 0.002737…). FY2025: **0.0101×** (unrounded 0.010071…; peak of this window). FY2020: **0.0012×** (unrounded 0.001232…). Full table: §14.5.

### H. Known limitations
- *Workbook:* Borrowings composition unverified (Interest÷Borrowings ranged 3.6%–166.8% — inspection §18.5 — inconsistent with this line being all interest-bearing debt); year-end snapshot misses intra-year peaks; possible debt-like items inside `Other Liabilities` excluded by construction.
- *Formula:* single-line numerator structurally understates leverage vs total-debt definitions where they differ.
- *Interpretation:* **not comparable across companies** with different reporting structures/classifications without disclosure; near-zero here must not be read as "no obligations" (Other Liabilities is 18–31% of the balance sheet).
- *Importer:* must carry D-4 disclosure into every output; must not relabel `Other Liabilities` as debt.

---

## 9. Operating cash flow and cash conversion

### A. Definition and purpose
- **Exact names:** Operating cash flow (OCF) — a displayed flow series, not a ratio; supporting calculations: **annual cash conversion** and **multi-year cumulative cash conversion**.
- **Measures:** cash generated from operations in the period (OCF level/trend), and how closely accrual PAT is backed by operating cash (conversion).
- **Why examined:** earnings cash-backing and liquidity generation.
- **Does not measure:** free cash flow (requires capex — unavailable, §9.4); investing or financing flows (distinct lines, §B).
- **Examine alongside:** PAT growth (§5), ROCE (§6). Conversion is **supporting interpretation within this metric**, not a seventh MVP metric.

### B. Formula and line distinctions
- **OCF (approved source line):** `Cash from Operating Activity`, Data Sheet **r82** (annual CF block). Display annual values + trend. Negative OCF displays negative — never zeroed/floored.
- **Distinct lines (verified, must not be conflated):** `Cash from Investing Activity` r83; `Cash from Financing Activity` r84; `Net Cash Flow` r85 (= r82+r83+r84 exactly, §10).
- **Annual cash conversion:** `Cash Conversion = OCF / Net Profit (PAT)` — **only** when PAT > 0 **and** numerator/denominator are comparable (same basis/unit/period concept, annual-vs-annual). Output × (ratio).
- **Cumulative cash conversion:** `ΣOCF(selected years) / ΣPAT(same years)`. Always display: exact year list, year count, ΣOCF, ΣPAT, ratio, and whether ΣPAT > 0. If ΣPAT ≤ 0 ⇒ **no meaningful ratio displayed** — show the sums + limitation explanation only.
- **Free cash flow:** `OCF − Capex` is **NOT defined** here because capex is unavailable (§9.4). Do not substitute Investing cash flow (a net figure mixing capex, investments, interest/dividends etc.) for capex.
- Annual flow (OCF/PAT); quarterly OCF line **does not exist** in this workbook's quarterly block (rows 40–50 are P&L only) ⇒ quarterly conversion UNRESOLVED/not approved (§12); TTM conversion likewise not approved (needs TTM OCF source — §12).

### C. Required raw inputs
| Conceptual name | Exact source label | Sheet / row | Unit | Stored/Derived | Mandatory | Available? | Limitations |
|---|---|---|---|---|---|---|---|
| Operating cash flow | `Cash from Operating Activity` | Data Sheet r82 | ₹ cr | Stored (flow) | Yes | ✅ 10/10 yrs | No breakdown (tax paid, WC moves) in this export |
| Net profit (PAT) | `Net profit` | Data Sheet r30 | ₹ cr | Stored (flow) | Conversion only | ✅ | Total PAT (D-5 context) |
| Investing CF (context only) | `Cash from Investing Activity` | Data Sheet r83 | ₹ cr | Stored | No (display context) | ✅ | **Must not be relabelled capex** |
| Financing CF (context only) | `Cash from Financing Activity` | Data Sheet r84 | ₹ cr | Stored | No | ✅ | — |
| Capex | — none — | — | — | — | FCF only | ❌ **Unavailable** | No row exists; Net Block+CWIP movements unreliable (disposals/revaluations/depreciation) |

### D. Period requirements
Annual; conversion requires OCF and PAT of the **same** annual periods. Cumulative window must be contiguous stated years (gaps ⇒ window invalid unless explicitly redefined and labelled — default: contiguous only). Minimum 1 year for annual conversion display; cumulative needs the full stated window present.

### E. Edge cases
| Case | Behaviour |
|---|---|
| PAT > 0, OCF any sign | Ratio shown (negative OCF ⇒ negative ratio, e.g. FY2020 −2.522 — a warning signal, displayed not hidden) |
| PAT = 0 | Annual conversion UNDEFINED; show OCF + PAT |
| PAT < 0 | Annual conversion NOT_MEANINGFUL (negative denominator inverts meaning); show OCF, PAT, absolute gap — no headline ratio |
| ΣPAT > 0 (cumulative) | Ratio + both sums + window |
| ΣPAT = 0 or < 0 | **Sums only**, explicit "cumulative PAT denominator not positive — no meaningful conversion ratio" |
| Missing OCF or PAT year in window | Cumulative = INSUFFICIENT_DATA (never sum over missing-as-zero) |
| OCF = 0, PAT > 0 | Ratio 0.000 is real; display inputs |

### F. Validation requirements
CF identity `r82+r83+r84 = Net Cash Flow` (§10); comparability (same basis/unit/annual concept) gate before any division; window/sums display mandatory for cumulative.

### G. Example calculations (§14.6)
FY2026 annual conversion: 6,437.97 ÷ 5,815.76 = **1.107×** (unrounded 1.106987…). FY2023: **0.588×** (unrounded 0.588052…). FY2020: **−2.522×** (unrounded −2.521594…; negative OCF, positive PAT — shown with sign-context warning). Cumulative FY2022–FY2026: ΣOCF ₹19,929.01 cr ÷ ΣPAT ₹17,696.84 cr = **1.126×** (unrounded 1.126134…; both sums positive ⇒ meaningful). Cumulative FY2017–FY2026: **1.190×** (unrounded 1.189554…; ₹27,214.55 ÷ ₹22,877.94 cr). Full tables: §14.6.

### H. Known limitations
- *Workbook:* capex unavailable ⇒ no FCF; no OCF breakdown; no quarterly CF block.
- *Formula:* single-year conversion is volatile (working-capital timing); cumulative mitigates but hides path.
- *Interpretation:* conversion near/below 1× in a single year is not per se a quality verdict (no threshold, §13); PAT is total PAT.
- *Importer:* must refuse cross-concept division (e.g. annual OCF ÷ quarterly PAT).

---

## 10. Cross-metric validation requirements

### 10.1 Reconciliation checks (verified exact on this workbook, 10/10 years — inspection §11)
| # | Identity | Inputs | Failure consequence |
|---|---|---|---|
| V1 | Operating Profit + Other Income − Depreciation − Interest = PBT | Derived OpProfit (§6.C), r25, r26, r27, r28 | Per deterministic policy §10.4: PASS ⇒ proceed; ROUNDING ⇒ VALID_WITH_WARNING; MISMATCH ⇒ dependent metrics INSUFFICIENT_DATA; NOT_EVALUABLE ⇒ never pass (§10.4) |
| V2 | PBT − Tax = Net profit | r28, r29, r30 | Per §10.4 (no "repeated/material" discretion) |
| V3 | Equity + Reserves + Borrowings + Other Liabilities = Total (liabilities) **and** Net Block + CWIP + Investments + Other Assets = Total (assets); both Totals equal | r57–r61, r62–r66 | Per §10.4 for CE/ROE/B-E years |
| V4 | OCF + Investing CF + Financing CF = Net Cash Flow | r82–r85 | Per §10.4 for OCF year |
| V5 | Shares (r70) × Face value (r72, ₹) = Equity Share Capital (r57, ₹ cr) × 10⁷ — **both sides converted to ₹ before comparing (PDA-4)** | r57, r70, r72 | Per §10.4 with V5 units (u = ₹100,000, k = 1 ⇒ bound ₹50,000; §10.4 item 4); failure ⇒ unit claim unverified at dataset level |
| V6 | Quarterly: Sales − Expenses = Operating Profit; OP + OI − Dep − Int = PBT; PBT − Tax = Net profit | r42–r50 | Per §10.4 (quarterly basis UNKNOWN noted §3.7) |

### 10.4 Deterministic reconciliation policy (v1.2 — PDA-4 units pinned; technical, not financial)
1. **Precision retention:** imported values are stored **exactly as in the source** (this workbook: 2 decimal places in ₹ cr) with their source precision recorded per field. No binary-float rounding is introduced silently: arithmetic uses **decimal arithmetic** (exact base-10 representation of the stored decimals) — justified because source values are decimal strings and identities are decimal additions/subtractions; e.g. 4,550.50 − 836.59 = 3,713.91 exactly in decimal, whereas binary float can yield 3713.909999…. (A future implementation choosing another representation must justify equivalence to decimal at source precision.)
2. **Difference:** `diff = LHS − RHS` computed in decimal from stored values + stated derivation, at full precision (no rounding before comparison).
3. **Display separation:** display rounding (e.g. 2dp) happens **only at presentation**, after status classification; a displayed "0.00" can never turn a mismatch into a pass. Results record both unrounded and display-rounded values (§14). **Averages (AvgCE, AvgEq) are likewise exact internally — round only the final displayed metric (PDA-4).**
4. **ROUNDING classification — units pinned per check (PDA-4):** `|diff| ≤ bound = k × u/2`, derived **mechanically from source precision**, with **(k, u, unit) recorded per reconciliation** so units can never be mixed:
   - **V1–V4, V6:** evaluated in **₹ crore**; source precision `u = ₹0.01 crore`. (k = number of independently-rounded stored values in the identity; the implementation records k per check.)
   - **V5:** **convert both sides to ₹ first** (share count × face value in ₹; capital ₹cr × 10⁷). Source precision of the stored capital field is 0.01 ₹cr = **u = ₹100,000**; with k = 1 (one rounded stored field, capital) the bound is **₹50,000**. Verified against this workbook 2026-12-24: residues are +₹44,420 (FY17–18), −₹12,510 (FY19–20), −₹41,065 (FY21–26) — all ≤ bound ⇒ ROUNDING-side, correctly **not** MISMATCH. (Shares/share-count and face value ₹5 are exact integers here; if a future source stores non-integer face value or shares, k/u are re-derived mechanically.)
   - A correctly assembled source can differ by at most `k × u/2` from the stored total **if** each input was rounded to nearest — *but this workbook's V1–V4/V6 reconcile to 0.00 exactly (10/10 yrs)*, so the operative rule is stricter: `diff = 0.00` at source precision ⇒ **PASS**; `0 < |diff| ≤ k×u/2` ⇒ **ROUNDING** (still usable, flagged); `|diff| > k×u/2` ⇒ **MISMATCH**. This bound is a **data-integrity (technical) tolerance**, computed from precision — it is **not** a financial quality threshold (§13) and must never be widened by judgement. (If a future source stores more precision, u and k change mechanically; the rule does not.)
5. **MISMATCH consequence:** every metric depending on the failed identity for that period ⇒ `INSUFFICIENT_DATA` with reason code `RECONCILIATION_MISMATCH` (§10.5); the failed inputs, diff, identity and formula version are recorded against the result (§11). Never silently adjust an input to force a pass.
6. **Missing input ⇒ `NOT_EVALUABLE`** (distinct status, §10.5): a reconciliation that cannot be evaluated is **never reported as passed**; dependent metrics ⇒ `INSUFFICIENT_DATA` with reason `RECONCILIATION_NOT_EVALUABLE` (or their own missing-input reason).
7. **ROUNDING consequence:** dependent metrics remain calculable ⇒ `VALID_WITH_WARNING` with `RECONCILIATION_ROUNDING` recorded and the exact diff shown.

### 10.2 Consistency gates (any failure ⇒ result not shown as VALID)
Period adjacency & concept purity (§3.2); same dataset/basis/unit for all inputs in one calculation; opening-stock presence for averages (§3.4); denominator sign/zero rules per metric (§§4–9.E); mandatory labels/disclosures present (D-2 alternative-CE label, D-3 comparison-only marking, D-4 label+disclosure, D-5 total-PAT/non-equivalence disclosure, D-1 basis tag, D-7 unit tag).

### 10.3 Invalid vs usable-with-warning
- **Invalid (INSUFFICIENT_DATA / UNDEFINED / NOT_MEANINGFUL):** missing input or opening stock; division by zero; negative-denominator headline ratios; cross-concept mixing; reconciliation MISMATCH/NOT_EVALUABLE (§10.4); basis mixing.
- **Usable with warning (VALID_WITH_WARNING):** negative EBIT/PAT/OCF signals, Screener-only D-1 cells (dataset level), reconciliation ROUNDING (§10.4), present-but-negative Sales/Borrowings anomalies (**PDA-5A**: show input + warning; never zero-fill or treat as missing; if a dependent reconciliation MISMATCHes, the §10.4 failure status applies). **Automatic tiny-base/extreme-value warnings are NOT in this list** — their triggers are unresolved (§13), so no automatic classification may be emitted; see §10.6.
- **Dataset vs metric status (PDA-5B):** dataset-level caveats (e.g. U10, D-1 limits) travel as visible disclosures; they do **not** automatically downgrade a metric whose own inputs are unaffected. A caveat that materially affects a metric is disclosed against that metric (§3.8).
Warnings must travel with the result into every display (§11).

### 10.5 Reason codes (v1.1)
`MISSING_INPUT` · `MISSING_OPENING_BALANCE` · `RECONCILIATION_MISMATCH` · `RECONCILIATION_NOT_EVALUABLE` · `RECONCILIATION_ROUNDING` · `DIVISION_BY_ZERO` · `NEGATIVE_DENOMINATOR` · `CROSS_CONCEPT` · `BASIS_UNVERIFIED` · `WARNING_TRIGGER_UNRESOLVED` (§10.6). Statuses (§3.8) + reason codes together determine display; neither alone suffices.

### 10.6 Warning-trigger separation (v1.1 — P1)
Mathematical calculation is **independent** of warning classification: a result's value/status never depends on an unapproved warning rule. Tiny-base, extreme-ROCE/ROE/leverage and similar warnings are specified as **warning slots with UNRESOLVED triggers** (W1–W4, §13): until a trigger is separately approved, the engine must emit **no automatic warning classification** for them (status unaffected; reason `WARNING_TRIGGER_UNRESOLVED` recorded only if a slot is displayed as empty). A **manually documented** explanatory note on a specific worked example (e.g. FY2021 PAT, §5.E) is permitted and must be labelled *manual example note — not an automatic rule*. No example may be generalised into a trigger.

---

## 11. Source traceability requirements

Every future metric result must be traceable to **all** of the following (information requirement only — no database design in Phase 2):
workbook identity (company, file name) + workbook version/file hash where available · worksheet (`Data Sheet`) · source label(s) · source row/field · reporting period + period concept (annual/quarter/TTM) · **dataset version** used for the calculation (restatement reproducibility, §3.5) · separated basis fields: `statement_basis`, `basis_verification_status`, `evidence_scope`, `evidence_reference` (§3.7; never a single `basis` value) · unit (D-7) · raw input values as imported (source precision retained, §10.4) · transformation/derivation applied (e.g. Operating Profit derivation, averaging, summing) · **exact specification version — `MD-VALUE v1.2`** — plus the Decision Log IDs it implements (D-1…D-8 anchors), recorded on **every** result · calculated value: **unrounded value and display-rounded value both recorded** (§10.4 item 3), with exact (unrounded) internal averages where applicable (PDA-4) · validation status (§3.8) + reason codes (§10.5) · warnings & limitations attached (including any `WARNING_TRIGGER_UNRESOLVED` slots, §10.6) · for ROCE: the §6.A mandatory disclosure (approved D-3 formula; no pending flag — PDA-1 applied 2026-12-24) · for restated inputs: restatement provenance (source document, location, date/context, superseded value — §3.5).

Rules: a result lacking any element is incomplete and must not present as VALID; derived Operating Profit must retain its component inputs in the trace; comparison-only Screener variants (§6) must be traceable **separately** from application results; restated inputs must trace to the restated source (§3.5); quarterly/TTM results must carry `statement_basis=UNKNOWN`, `basis_verification_status=UNVERIFIED` until U12 is resolved (§3.7).

---

## 12. Unresolved issues and limitations

| # | Item | Status / evidence required |
|---|---|---|
| U1 | Quarterly ROCE / ROE / Borrowings-to-equity | **Not defined** — no quarterly balance sheet in this workbook. Requires quarterly stock source + approved averaging rule. |
| U2 | TTM ROCE/ROE/conversion | **Not approved** — would need TTM EBIT/OCF definitions + TTM-end stock averaging approval. TTM *flow* growth (§4.D) is defined; ratio-on-TTM is not. |
| U3 | Quarterly cash conversion | **Not defined** — no quarterly OCF line exists (r82 annual only). |
| U4 | Operating Profit derivation on future workbooks | Verified here (§6.C); each future workbook's component rows must be re-established from its inspection — missing component ⇒ that dataset's ROCE INSUFFICIENT_DATA. Mapping per dataset: **UNRESOLVED until inspected**. |
| U5 | Capex / free cash flow | **Unavailable** (no row; Net Block+CWIP derivation rejected, inspection §12/§19). Requires a capex source (e.g. CF-detail/annual-report) + new approval. Investing CF must never proxy it. |
| U6 | Current Liabilities / original CE (D-2-A) | **INSUFFICIENT_DATA** permanently for this file format unless a CL field appears; `Other Liabilities` never relabelled. |
| U7 | Owner-attributable PAT/equity (D-5) | **Unavailable** — needs attributable split + NCI fields; until then total-PAT labelling is mandatory. |
| U8 | Borrowings composition (D-4) | **Unverified** — needs ST/LT/composition source; Interest÷Borrowings anomaly (3.6%–166.8%) unresolved from this file alone. |
| U9 | Display conventions (rounding, % vs pp, tiny-base flag presentation) | **Unresolved** — Phase 3 presentation decision; must not alter values/statuses defined here. |
| U10 | FY2022 D-1 source quirks (Other Income Δ33.33; Sales presentation) | Carried as dataset-level VALID_WITH_WARNING context (Decision Log D-1); no metric-level adjustment approved. |
| U11 | Price/share-count fields (r70–r72, r90, r93) | Recorded for traceability/unit check (V5) only; **no per-share metric** in Phase 2 (D-6 scope). |
| U12 | Quarterly statement basis (Jun-2024–Sep-2026) | **UNKNOWN / UNVERIFIED** (§3.7). Phase 1B evidence is annual-only; resolution requires the discriminating SA-vs-CO comparison repeated on quarterly fields (r42 Sales, r47 PBT, r49 Net profit, r50 Operating Profit, …) against Screener SA/CO quarterly pages and/or audited quarterly results, incl. JV-line absence per quarter. **PDA-3 DEFERRED (2026-12-24): investigation not commissioned**; reconsider only when quarterly/TTM presentation is separately scoped and authorised. Blocks any verified-basis claim for quarterly/TTM metrics; no quarterly/TTM ratios in Phase 3a. |
| U13 | D-3 correction approval | **RESOLVED — APPROVED (PDA-1, 2026-12-24).** `EBIT = Operating Profit − Depreciation` is the approved D-3 formula (§6.B; Decision Log D-3 amended). Superseded original formula retained in §14.3 as marked history only. |
| U14 | TTM ratio calculations (TTM ROCE/ROE/conversion) | **Blocked**: (i) no quarterly balance-sheet/CF block exists for TTM-end stocks or TTM OCF (U1/U3); (ii) quarterly basis UNVERIFIED (U12); (iii) no approved TTM averaging/stock rule. TTM *flows* (and TTM EBIT flow, §6.D) are computable per §3.5a; TTM *ratios* are not. |
| U15 | Warning-trigger rules (W1–W4, §13) | **UNRESOLVED**: no automatic tiny-base/extreme-value classification may be emitted until separately approved (§10.6). Manual example notes (e.g. FY2021) are not rules. |

**Global limitations:** single-company, single-workbook evidence base; Screener-export semantics (labels/aggregations) taken as inspected — a different source format reopens mapping verification (U4).

---

## 13. Thresholds deliberately left unapproved

**No financial threshold is invented, selected, recommended, or approved in Phase 2.** Two distinct families are recorded below, both **UNAPPROVED** and both requiring separate research + explicit approval:

**Family W — warning triggers (classification rules, §10.6).** These decide *data-quality/interpretation caution flags*, not investment quality. Until approved, **no automatic classification** may be emitted; calculation and VALID status are unaffected:

| # | Warning trigger UNRESOLVED | Applies to | Evidence needed before approval |
|---|---|---|---|
| W1 | Tiny-base growth-% flag | §§4–5 growth (exemplar FY2021 PAT +840.12% — manual note only) | Distribution research; base-size vs absolute-change rule decision |
| W2 | Extreme ROCE/ROE value flag (tiny denominator) | §§6–7.E | Empirical tail behaviour across future workbook universe |
| W3 | Tiny-denominator ROE/ROCE flag | §§6–7.E | As W2 |
| W4 | Extreme leverage-ratio flag | §8.E | As W2 + debt-composition verification (U8) |

**Family T — financial quality thresholds.** These would express *investment* judgement; none exists in Phase 2:

| # | Future rule needing a threshold | Why it may be useful | Evidence needed before approval |
|---|---|---|---|
| T2 | ROCE quality bands | Interpretation aids | Sector-wise return distributions; CE-definition comparability research (D-2 caveat) |
| T3 | ROE quality bands | Interpretation aids | Owner-attributable vs total-PAT comparability research (D-5) |
| T4 | Borrowings-to-equity leverage bands | Leverage judgement | Debt-composition verification (U8) + sector capital-structure evidence |
| T5 | Revenue/PAT growth quality bands | Trend judgement | Cycle/sector growth distributions; base-effect handling (W1) |
| T6 | Cash-conversion acceptability band | Earnings-quality judgement | Multi-year conversion distributions; working-capital cycle evidence |

(The §10.4 reconciliation bound is a **technical data-integrity tolerance derived from source precision**, in neither family — it is not a financial threshold and needs no quality approval.)

Until approved through a separate task, the engine displays values, absolute companions, sign-context labels and validation statuses — **never GOOD/BAD verdicts**.

---

## 14. Example calculation appendix (actual National Aluminium values)

All examples computed from `data/extracted/NATIONAL_ALUMINIUM_annual.csv` (₹ crore) and `…_quarterly.csv`, independently re-calculated cold in Phase 2.1, in the 2026-12-23 independent audit, and again at the v1.2 freeze (2026-12-24; temporary scripts, deleted). Operating Profit derived per §6.C; reconciliation V1 diff = 0.00 for all 10 years (§10.4 PASS). **Recording rule:** every example below records period(s), input mapping, formula, inputs, **unrounded result**, **display-rounded result**, status/reason codes, warnings and limitations. Decimal arithmetic at source precision (§10.4); averages exact internally, only final metrics display-rounded (PDA-4). `MD-VALUE v1.2`.

### 14.1 Revenue growth (§4)
- **FY2022:** inputs Sales FY2022 ₹14,214.58 cr, Sales FY2021 ₹8,955.79 cr (r17). Formula §4.B. Unrounded **+58.719443…%** ⇒ display **+58.72%**; absolute +₹5,258.79 cr. Status: VALID (FY2022-Sales presentation caveat carried at dataset level, U10).
- **FY2020:** Sales 11,499.32 → 8,471.84. Unrounded **−26.327470…%** ⇒ display **−26.33%**; absolute −₹3,027.48 cr. Status: VALID (real decline).
- **Sales CAGR FY2017→FY2026:** endpoints 7,543.04 → 17,843.05, n = 9 consecutive intervals, both > 0, no missing/≤0 intervening year. Unrounded **10.039084…%/yr** ⇒ display **+10.04%/yr**. Status: VALID; path qualification (§4.B): window contains the FY2020 collapse — endpoint CAGR only, not monotonic growth. (v1.0 carried VALID_WITH_WARNING; v1.1: path qualification is narrative, no automatic warning — §10.6.)

### 14.2 Profit growth — total PAT (§5)
- **FY2021:** PAT 138.23 → 1,299.53. Unrounded **+840.121537…%** ⇒ display **+840.12%**; absolute +₹1,161.30 cr. Status: VALID; **manual example note** (small FY2020 base distorts % — §5.E) — **not** an automatic VALID_WITH_WARNING (trigger W1 UNRESOLVED, §13). Label: total PAT growth.
- **FY2020:** 1,732.40 → 138.23. Unrounded **−92.020896…%** ⇒ display **−92.02%**; absolute −₹1,594.17 cr. Status: VALID (real collapse to near-zero base).
- **PAT CAGR FY2017→FY2026:** endpoints 668.53 → 5,815.76, n = 9. Unrounded **27.170766…%/yr** ⇒ display **+27.17%/yr**. Status: VALID with path qualification (FY2020 near-zero inside window; endpoints both > 0 — §4.B path rules).

### 14.3 ROCE (§6) — application (alternative CE basis) + Screener comparison — APPROVED EBIT (PDA-1)
Derived Operating Profit, **approved EBIT** (= OpProfit − Depreciation, D-3 as corrected 2026-12-24) and Screener EBIT (PBT + Interest), ₹ cr. The "Superseded EBIT/ROCE" columns are the original v1.0/D-3-as-first-written values (which subtracted Interest a second time) — **retained as clearly-marked history only; never implement**:

| FY | OpProfit | Depreciation | **Approved EBIT** | Superseded EBIT (history) | Interest | Screener EBIT |
|---|---|---|---|---|---|---|
| 2017 | 1,079.65 | 480.36 | 599.29 | 596.60 | 2.69 | 967.41 |
| 2018 | 1,397.45 | 480.40 | 917.05 | 915.10 | 1.95 | 2,040.78 |
| 2019 | 2,892.53 | 476.10 | 2,416.43 | 2,414.05 | 2.38 | 2,742.30 |
| 2020 | 489.23 | 529.83 | **−40.60** | −46.34 | 5.74 | 231.98 |
| 2021 | 1,782.82 | 605.82 | 1,177.00 | 1,169.92 | 7.08 | 1,323.60 |
| 2022 | 4,550.50 | 836.59 | **3,713.91** | 3,690.78 | 23.13 | 3,978.00 |
| 2023 | 2,450.07 | 715.80 | 1,734.27 | 1,721.35 | 12.92 | 1,967.91 |
| 2024 | 2,872.91 | 749.65 | 2,123.26 | 2,106.05 | 17.21 | 2,800.78 |
| 2025 | 7,564.64 | 727.58 | 6,837.06 | 6,778.09 | 58.97 | 7,194.07 |
| 2026 | 7,946.78 | 745.36 | 7,201.42 | 7,101.62 | 99.80 | 7,867.25 |

CE (Eq+Res+Borr, year-end ₹ cr): FY2021 10,726.81; FY2022 12,631.74 ⇒ AvgCE FY2022 = 11,679.27.

Application ROCE = Approved EBIT ÷ AvgCE(exact) ×100 (unrounded ⇒ display-rounded); Screener variant comparison-only. AvgCE shown to 2dp as display form; ROCE computed from the exact average (PDA-4). **Erratum corrected at v1.2 freeze:** FY2018 unrounded 8.814958…% rounds to **8.81%** (v1.1 printed 8.82% — a display-rounding error in v1.1; the unrounded value was always correct):

| FY | AvgCE ₹cr (display; exact in note) | Approved ROCE (unrounded ⇒ display) | Superseded ROCE (history) | Screener ROCE (comparison) |
|---|---|---|---|---|
| 2018 | 10,403.34 (exact 10,403.34) | 8.814958…% ⇒ **8.81%** *(v1.1 erratum: printed 8.82%)* | 8.80% | 19.62% |
| 2019 | 10,550.55 (exact 10,550.55) | 22.903356…% ⇒ **22.90%** | 22.88% | 25.99% |
| 2020 | 10,275.84 (exact 10,275.84) | −0.395102…% ⇒ **−0.40%** | −0.45% | +2.26% |
| 2021 | 10,363.59 (exact 10,363.595) | 11.357063…% ⇒ **11.36%** | 11.29% | 12.77% |
| 2022 | 11,679.27 (exact 11,679.275) | 31.799148…% ⇒ **31.80%** | 31.60% | 34.06% |
| 2023 | 12,987.40 (exact 12,987.40) | 13.353481…% ⇒ **13.35%** | 13.25% | 15.15% |
| 2024 | 14,005.55 (exact 14,005.55) | 15.160133…% ⇒ **15.16%** | 15.04% | 20.00% |
| 2025 | 16,447.77 (exact 16,447.77) | 41.568310…% ⇒ **41.57%** | 41.21% | 43.74% |
| 2026 | 20,075.04 (exact 20,075.045) | 35.872497…% ⇒ **35.87%** | 35.38% | 39.19% |

- FY2022 proof: 3,713.91 / 11,679.275 (exact AvgCE) = 31.799148…% ⇒ **31.80%**. Screener gap 3,978.00 − 3,713.91 = **₹264.09 cr = Other Income exactly** (2.26pp). Status: VALID — mandatory §6.A disclosure on every display (approved D-3 formula named; no pending flag).
- FY2020: −40.60 / 10,275.84 ⇒ **−0.40%** (negative application EBIT; Screener variant +2.26% — sign divergence fully explained by the ₹272.58 cr Other Income exclusion). Status: VALID_WITH_WARNING (negative EBIT signal, §6.E).
- FY2017: **INSUFFICIENT_DATA** (no opening CE, reason `MISSING_OPENING_BALANCE`). Original `Total Assets − CL` ROCE: **INSUFFICIENT_DATA** all years (D-2).
- Identity check (all 10 yrs): Approved EBIT = PBT + Interest − Other Income exactly (diff 0.00).

### 14.4 ROE — total PAT / average total equity (§7)
Total Equity year-end (₹ cr): FY2021 10,680.70; FY2022 12,554.64 ⇒ AvgEq FY2022 = 11,617.67. Formula §7.B (PAT r30 ÷ AvgEq r57+r58).
- **FY2022:** 2,951.97 / 11,617.67 ⇒ unrounded **25.409312…%** ⇒ display **25.41%**. Status: VALID.
- **FY2026:** 5,815.76 / 19,954.26 ⇒ unrounded **29.145456…%** ⇒ display **29.15%**. Status: VALID.
- **FY2020:** 138.23 / 10,236.29 ⇒ unrounded **1.350392…%** ⇒ display **1.35%**. Status: VALID (near-zero PAT — values shown, no automatic tiny-value flag, §13-W3).
- FY2017: **INSUFFICIENT_DATA** (no FY2016 opening, reason `MISSING_OPENING_BALANCE`, D-5). Disclosures (total basis, non-equivalence to owner-attributable ROE) apply to every value above.

### 14.5 Borrowings-to-equity (single-line) (§8)
Formula §8.B (Borrowings r59 ÷ Total Equity r57+r58, same year-end).
- **FY2026:** 59.83 / 21,862.76 ⇒ unrounded **0.002737…×** ⇒ display **0.0027×**. Status: VALID.
- **FY2025:** 181.74 / 18,045.76 ⇒ unrounded **0.010071…×** ⇒ display **0.0101×** (peak of this window). Status: VALID.
- **FY2020:** 12.31 / 9,988.07 ⇒ unrounded **0.001232…×** ⇒ display **0.0012×**. Status: VALID.
- Mandatory D-4 disclosure (Borrowings composition unverified) applies to every value. Label exactly `Borrowings-to-equity (single-line)`.

### 14.6 Operating cash flow & cash conversion (§9)
OCF (₹ cr): FY2020 −348.56; FY2022 4,049.61; FY2023 908.24; FY2026 6,437.97.
- **Annual FY2026:** 6,437.97/5,815.76 ⇒ unrounded **1.106987…×** ⇒ display **1.107×**. Status: VALID.
- **Annual FY2023:** 908.24/1,544.49 ⇒ unrounded **0.588052…×** ⇒ display **0.588×**. Status: VALID.
- **Annual FY2020:** −348.56/138.23 ⇒ unrounded **−2.521594…×** ⇒ display **−2.522×** (PAT > 0 ⇒ ratio shown as negative sign-context warning). Status: VALID_WITH_WARNING.
- **Cumulative FY2022–FY2026 (5 yrs):** ΣOCF 19,929.01 ÷ ΣPAT 17,696.84 ⇒ unrounded **1.126134…×** ⇒ display **1.126×** (ΣPAT > 0 ⇒ meaningful; window+sums displayed). Status: VALID.
- **Cumulative FY2017–FY2026 (10 yrs):** 27,214.55 ÷ 22,877.94 ⇒ unrounded **1.189554…×** ⇒ display **1.190×**. Status: VALID.

### 14.7 Period-concept illustration (no mixing) + corrected quarterly/TTM EBIT
TTM ending 30 Sep 2026 = Dec-2025 + Mar-2026 + Jun-2026 + Sep-2026 quarters, from stored quarterly Data Sheet rows 41–50 only (§3.5a — never P&L col L / cached values): Sales ₹20,465.59 cr (r42); PAT ₹7,156.20 cr (r49); Operating Profit ₹9,646.83 cr (r50); Depreciation ₹753.36 cr (r45); Other Income ₹812.23 cr (r44); Interest ₹102.51 cr (r46); PBT ₹9,603.19 cr (r47). Sep-2026 single-quarter Sales ₹5,419.44 cr ≠ TTM ≠ FY2026 annual ₹17,843.05 cr — concepts never mixed.
- Quarterly YoY illustration: Sep-2026 Sales vs Sep-2025 (4,292.34) ⇒ unrounded **+26.258405…%** ⇒ display **+26.26%** (same-quarter concept only). Basis: `statement_basis=UNKNOWN`, `basis_verification_status=UNVERIFIED` (§3.7/U12) — reason `BASIS_UNVERIFIED` recorded.
- **Quarterly EBIT Sep-2026 (approved formula, flow only):** stored Operating Profit r50 2,410.56 − Depreciation r45 177.74 = **₹2,232.82 cr** (superseded v1.0 value ₹2,223.26 cr subtracted Interest 9.56 — history only). No ROCE — no quarterly CE stocks (U1).
- **TTM EBIT ending 30 Sep 2026 (flow only):** ₹9,646.83 − ₹753.36 = **₹8,893.47 cr** (superseded v1.0 value ₹8,790.96 cr — history only). No TTM ROCE — blocked (U14). Basis UNVERIFIED (U12); PDA-3 deferred.

---

## 15. Acceptance tests (frozen specification — normative for Phase 3a)

These tests are part of the frozen specification. A Phase 3a implementation **must** reproduce every expectation below exactly (unrounded value, display value, status, reason codes) before any other work proceeds. All values from `data/extracted/NATIONAL_ALUMINIUM_annual.csv` / `…_quarterly.csv` (₹ crore unless stated), decimal arithmetic, exact internal averages (PDA-4).

### 15.1 The 34 mathematical examples (§14) — must reproduce exactly

| # | Example | Expected unrounded ⇒ display | Status |
|---|---|---|---|
| 1 | §14.1 FY2022 revenue growth | 58.719443…% ⇒ **+58.72%** (abs +5,258.79) | VALID |
| 2 | §14.1 FY2020 revenue growth | −26.327470…% ⇒ **−26.33%** (abs −3,027.48) | VALID |
| 3 | §14.1 Sales CAGR FY17→26 (n=9) | 10.039084…% ⇒ **+10.04%/yr** | VALID |
| 4 | §14.2 FY2021 PAT growth | 840.121537…% ⇒ **+840.12%** (abs +1,161.30) | VALID + manual note |
| 5 | §14.2 FY2020 PAT growth | −92.020896…% ⇒ **−92.02%** (abs −1,594.17) | VALID |
| 6 | §14.2 PAT CAGR FY17→26 (n=9) | 27.170766…% ⇒ **+27.17%/yr** | VALID |
| 7–15 | §14.3 ROCE FY2018–FY2026 (approved EBIT ÷ exact AvgCE) | **8.81%** (8.814958…%), **22.90%**, **−0.40%**, **11.36%**, **31.80%**, **13.35%**, **15.16%**, **41.57%**, **35.87%** | VALID (FY2020 VALID_WITH_WARNING) |
| 16 | §14.3 FY2017 ROCE | — | INSUFFICIENT_DATA (`MISSING_OPENING_BALANCE`) |
| 17–19 | §14.4 ROE FY2022 / FY2026 / FY2020 | **25.41%**, **29.15%**, **1.35%** | VALID |
| 20 | §14.4 FY2017 ROE | — | INSUFFICIENT_DATA (`MISSING_OPENING_BALANCE`) |
| 21–23 | §14.5 Borrowings-to-equity FY2026 / FY2025 / FY2020 | **0.0027×**, **0.0101×**, **0.0012×** | VALID |
| 24–28 | §14.6 Conversion FY2026 / FY2023 / FY2020 / cum FY22–26 / cum FY17–26 | **1.107×**, **0.588×**, **−2.522×**, **1.126×**, **1.190×** | VALID (FY2020 VALID_WITH_WARNING) |
| 29–34 | §14.7 TTM-flows ending Sep-2026 (Sales 20,465.59; PAT 7,156.20; OpProfit 9,646.83; Dep 753.36; EBIT 8,893.47; quarterly YoY Sales +26.26%) | exact sums ⇒ as shown in §14.7 | values exact; basis UNKNOWN/UNVERIFIED (`BASIS_UNVERIFIED`) |

Reconciliations V1–V4, V6: diff **0.00** in all periods ⇒ PASS. V5 (in ₹): diffs +44,420 / −12,510 / −41,065 with bound ₹50,000 ⇒ ROUNDING (never MISMATCH) — see §15.2 T-PDA4-3.

### 15.2 PDA-4 precision / reconciliation tests

- **T-PDA4-1 (exact averages):** FY2022 AvgCE exact = 11,679.275 (not 11,679.27); FY2021 = 10,363.595; FY2026 = 20,075.045. ROCE must be computed from the exact value; display-rounding the average first is a **failure**.
- **T-PDA4-2 (display rounding):** FY2018 ROCE unrounded 8.814958…% ⇒ display **8.81%** (v1.2 erratum value; 8.82% is wrong).
- **T-PDA4-3 (V5 units):** V5 computed in ₹: FY2017 diff = +₹44,420.00 ≤ ₹50,000 bound ⇒ ROUNDING/`VALID_WITH_WARNING` path, **not** MISMATCH. An implementation that compares ₹cr against ₹ (or uses u = ₹0.01 against rupee diffs) and flags MISMATCH **fails**.
- **T-PDA4-4 (V1–V4/V6 units):** diffs evaluated in ₹cr at u = ₹0.01cr; reference workbook diffs are exactly 0.00 ⇒ PASS.

### 15.3 PDA-5 ruling tests

- **T-PDA5-A1 (negative Borrowings):** synthetic input Borrowings = −10, Equity = 100 ⇒ Borrowings-to-equity = −0.1000× with status `VALID_WITH_WARNING`, input shown, warning recorded. Never 0, never missing, never ABS().
- **T-PDA5-A2 (negative Sales):** synthetic Sales = −50 (prior 100) ⇒ growth −150.00% shown with absolute change, status `VALID_WITH_WARNING`.
- **T-PDA5-A3 (reconciliation override):** same negative-Borrowings dataset but balance-sheet identity MISMATCHes ⇒ dependent metric `INSUFFICIENT_DATA` (`RECONCILIATION_MISMATCH`) per §10.4 — PDA-5A does not rescue it.
- **T-PDA5-B1 (no auto-downgrade):** FY2022 dataset caveat (U10) present, metric inputs unaffected ⇒ FY2022 metrics keep their own statuses (e.g. revenue growth VALID); dataset caveat still displayed. Auto-downgrade to `VALID_WITH_WARNING` **fails**.
- **T-PDA5-B2 (material caveat disclosed):** a caveat affecting a metric's own input (e.g. Screener-only cell used by that metric) ⇒ disclosure attached to that metric's result.
- **T-PDA5-C1 (duplicate rejection):** import a dataset version containing two records with identical `(dataset, period, concept)` ⇒ **whole version rejected**; no merge/average/overwrite/arbitrary pick; rejection recorded. A later *restated version* (new dataset version, §3.5) is accepted — that is not a duplicate.

### 15.4 Phase 2 completion checklist (v1.2 freeze, 2026-12-24)

- [x] All six metrics present (§§4–9), each with A–H structure
- [x] Every raw input mapped to exact label/sheet/row or marked unavailable/UNRESOLVED (§12) — **no row invented** (Operating Profit derivation is workbook-formula-verified, §6.C; `Change in Inventory` sign convention explicit, this workbook only)
- [x] **P0 EBIT/ROCE error corrected and APPROVED** (§6.B, PDA-1): `EBIT = Operating Profit − Depreciation`; FY2022 ROCE **31.80%** (superseded v1.0: 31.60%); all EBIT/ROCE/quarterly/TTM EBIT references aligned (§14.3, §14.7); superseded values retained only as marked history. Decision Log D-3 amended accordingly
- [x] D-1…D-8 respected; no live dictionary/Decision-Log discrepancy remains (§§1.4, 2.1)
- [x] Basis model separated (`statement_basis` / `basis_verification_status` / `evidence_scope` / `evidence_reference`, §3.7); annual VERIFIED scoped FY2017–FY2026; **quarterly UNKNOWN/UNVERIFIED** (U12, PDA-3 DEFERRED); TTM inherits quarterly status
- [x] Deterministic reconciliation policy (§10.4, PDA-4): decimal arithmetic, per-check (k, u, unit) — V1–V4/V6 in ₹cr (u = ₹0.01cr), V5 in ₹ (u = ₹100,000, bound ₹50,000), exact internal averages, distinct `NOT_EVALUABLE`, reason codes (§10.5)
- [x] PDA-5 rulings pinned (§3.5 duplicates, §3.8/§10.3 metric-vs-dataset status, §§4.F/8.E/10.3 negative Sales/Borrowings) with tests (§15.3)
- [x] Calculation independent of warning classification (§10.6); automatic tiny-base/extreme warnings absent — triggers UNRESOLVED (W1–W4, §13); FY2021 note manual-only (§5.G wording corrected, F-7)
- [x] Dangling "§8" references corrected (F-3): §1.5 and §10.3 now cite §13; §6.E cites §13-W2
- [x] CAGR path rules (§4.B); TTM construction from stored quarterly rows only (§3.5a); restatement selection/preservation/provenance/reproducibility (§3.5)
- [x] One canonical ROCE name + optional short label + mandatory disclosure (§6.A); MVP vs defined vs blocked distinguished (§1.5)
- [x] All §14 examples re-calculated cold at freeze: unrounded + display values verified (34/34, with the single FY2018 display erratum corrected and recorded in §14.3)
- [x] Spec version `MD-VALUE v1.2` recorded per result (§11)
- [x] **No financial thresholds invented or approved** (§13); §10.4 bound is a precision-derived technical tolerance only
- [x] **No code, importer, schema/database, migrations, calculation engine, tests, or UI created**; Phase 3 not authorised

**This dictionary (MD-VALUE v1.2) is APPROVED AND FROZEN as the calculation specification for a future implementation phase, per PDA-2 (2026-12-24). Phase 3a additionally requires separate explicit user authorisation and is NOT authorised by this freeze.**
