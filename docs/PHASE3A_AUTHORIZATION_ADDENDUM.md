# Phase 3a Authorization Addendum — VALUE (NSE Value Investing Analysis System)

**Status:** **APPROVED by the user** as the final Phase 3a specification. This approval is
limited to this addendum itself (including approved decisions U-A and U-B, recorded in §11); it
does **not** authorise implementation. **Phase 3a implementation status: UNAUTHORIZED** — Phase 3a
begins only on separate explicit user authorization (§12 remains a proposed statement, not an
executed authorization).
**Date:** 2026-12-24 · **Scope decision:** Option A — Strict Annual-Only MVP (user-selected).
**Companion documents:** `docs/METRIC_DICTIONARY.md` (MD-VALUE v1.2, FROZEN — unmodified by
this addendum), `docs/DECISION_LOG.md` (unmodified by this addendum).

---

## 1. Scope decision: Option A (strict annual-only)

### 1.1 Included in Phase 3a

- Read-only import of **annual** financial data from the workbook `Data Sheet`.
- Annual periods only (March year-ends).
- Six annual metrics per MD-VALUE v1.2: revenue growth; profit growth (total PAT);
  ROCE (alternative capital-employed basis); ROE (total PAT / average total equity);
  Borrowings-to-equity (single-line); operating cash flow + annual/cumulative cash conversion.
- Reconciliations **V1–V5 only**, gates per §5 of this addendum (dictionary §10.4 + pinned k).
- Decimal arithmetic at source precision; exact internal averages (PDA-4).
- Missing-data, negative-input (PDA-5A), dataset-vs-metric status (PDA-5B) and
  duplicate-record (PDA-5C) handling.
- Result traceability per dictionary §11.
- Local **SQLite** storage (one file, no server) — see §6.
- Automated acceptance tests per §8; reproducible outputs.

### 1.2 Explicitly deferred (pending a separately scoped/authorised quarterly phase, incl. PDA-3 reconsideration)

- Quarterly import/processing; quarterly YoY; quarterly EBIT/ROCE; TTM construction/calculations;
  reconciliation V6; dictionary §15.1 tests 29–34; anything quarterly-dependent.

### 1.3 Explicitly excluded

DCF/valuation/fair value; scores, grades, GOOD/BAD classifications or recommendations;
financial thresholds; capex/FCF; per-share metrics; moat/management/peer systems; PDF import;
UI/dashboards; cloud deployment; broker/trading integrations; AI API dependency.

### 1.4 Effect on the frozen dictionary's §15

Dictionary §15.1 states a Phase 3a implementation "must reproduce every expectation." Under
Option A this is **narrowed by user decision**: the Phase 3a acceptance obligation is tests
1–28 (§15.1) + §15.2 + §15.3. Tests 29–34 are deferred, not failed. Quarterly basis remains
`UNKNOWN/UNVERIFIED` (PDA-3 DEFERRED); nothing quarterly is imported, stored, calculated or
displayed in Phase 3a — the importer must *skip* the quarterly block, not misread it as annual.

## 2. Frozen dictionary hash verification

Verified by the preparer on 2026-12-24 (recompute before any implementation work):

```
sha256sum docs/METRIC_DICTIONARY.md
90d791f57e7287665a1deded9ea7476cb011c34df85d5229ba6d810084b16aac  docs/METRIC_DICTIONARY.md
```

This **matches** the frozen hash recorded in `docs/DECISION_LOG.md` (PDA-2 freeze record).
If a future check differs, STOP: the file is no longer the frozen MD-VALUE v1.2; do not code
against it until the discrepancy is resolved by the user. This addendum performs no edit to it.

## 3. F-2 rulings — importer behaviour (binding for Phase 3a)

All rules below are deterministic. Anything not covered here must stop with an explicit
`UNSPECIFIED_STRUCTURE` error, never a guess.

### 3.1 Worksheet and block identification (no hard-coded rows/columns)

- Read **only** the worksheet named `Data Sheet`. If absent ⇒ import error
  `WORKSHEET_NOT_FOUND`; never read presentation sheets (`Profit & Loss`, `Quarters`,
  `Balance Sheet`, `Cash Flow`) — their cells are formulas and cached values are unreliable.
- Identify blocks by **heading labels** in column A, matched after the normalisation in §3.2:
  `PROFIT & LOSS`, `BALANCE SHEET`, `CASH FLOW:` (heading-alias set in §3.2 resolves the
  trailing colon). A block runs from its heading row to the next heading row or EOF.
- The `Quarters` heading block (if present) is **skipped entirely** in Phase 3a (Option A).
  Its presence/absence never affects annual import.
- Period columns are discovered from the `Report Date` row inside the `PROFIT & LOSS` block:
  every non-empty cell to the right of the label is one candidate annual period. Excel serial
  dates are converted to calendar dates (serial 42825 = 2017-03-31 in the reference workbook).
  **Annual period validation (binding — two separate stages; failure at either stage rejects
  the entire dataset version; never skip, repair, relabel or coerce invalid dates):**
  - **Stage 1 — year-end form:** every period-end must be a **31 March** date (month = 03,
    day = 31). Any period-end that is not 31 March (e.g. 30 June, 30 September, 31 December)
    ⇒ whole dataset version rejected with `UNSUPPORTED_YEAR_END`. It must not be silently
    accepted as a valid annual period.
  - **Stage 2 — sequence structure:** the (all-31-March) period-ends must form a **strictly
    consecutive, correctly ordered annual sequence with no gaps and no duplicates** (each
    successive period exactly one year after the previous, in chronological order). A gap in
    the March year-ends, a duplicate March year-end, or March year-ends out of chronological
    order ⇒ whole dataset version rejected with `PERIOD_STRUCTURE_MISMATCH`.
  (Consecutiveness is required because growth/CAGR/average calculations assume adjacent years;
  dictionary §3.5/§4–§5.)
  `BALANCE SHEET` and `CASH FLOW:` blocks must expose a `Report Date` row whose dates, by
  column position, equal the P&L dates column-for-column. **Mismatch ⇒ whole dataset version
  rejected** with `PERIOD_STRUCTURE_MISMATCH` (structural inconsistency is never patched by
  shifting columns). Duplicate period-end dates within a block ⇒ also
  `PERIOD_STRUCTURE_MISMATCH` (see also PDA-5C).
- Column A = concept label; column position only establishes *alignment*, never identity.
  Row numbers are never used to identify concepts.

### 3.2 Label normalisation (deterministic; no fuzzy matching)

Normalisation pipeline, applied identically to workbook labels and to dictionary concept names:

1. Unicode-normalise (NFKC).
2. Replace every run of Unicode whitespace (incl. NBSP) with a single ASCII space; trim ends.
3. Case-fold (Unicode casefold).
4. **Punctuation is significant** — `&`, parentheses, colons are kept, except the documented
   heading aliases below. `Total (liabilities side)` ≠ `Total` unless an alias says so.

Matching is then **exact string equality** on normalised keys. No fuzzy/edit-distance matching,
ever: a renamed label without an alias is simply unmatched (§3.4).

**Documented alias table (complete for Phase 3a; additions require user-approved addendum revision):**

| Normalised workbook label | Dictionary concept | Context |
|---|---|---|
| `total` (1st occurrence in BALANCE SHEET block, i.e. after `other liabilities`) | `Total (liabilities side)` | Order-scoped alias — see note |
| `total` (2nd occurrence, after `other assets`) | `Total (assets side)` | Order-scoped alias — see note |
| `cash flow:` / `cash flow` | heading `CASH FLOW:` | Heading only |
| `profit & loss` | heading `PROFIT & LOSS` | Heading only |

Note on the two `Total` rows (workbook rows 61 and 66): both normalise to `total`. Within the
BALANCE SHEET block they are disambiguated **by documented order** (first = liabilities side,
second = assets side), assigned only if the expected predecessor labels (`other liabilities`,
`other assets`) are present in that order. If the order/predecessors cannot be established,
both totals are treated as ambiguous-missing per §3.4 — never guessed. **Approved decision U-B (user-approved, §11):**
first `Total`, following `Other Liabilities` → `Total (liabilities side)`; second `Total`, following
`Other Assets` → `Total (assets side)`; both require the documented predecessor labels in order,
else both are ambiguous-missing. It is the only positional rule in Phase 3a, forced by the source
format; the alternative — treating both totals as missing — would make V3 permanently
NOT_EVALUABLE on the reference workbook.

`Face Value` in the META block is **not** the V5 input; V5 uses `Face value` inside the
BALANCE SHEET block (scope-restricted lookup). META values are recorded in the import log only.

### 3.3 Cell values: blank vs zero vs non-numeric (binding)

| Source cell | Internal representation | Disclosure |
|---|---|---|
| Empty cell | `None` (missing) | Field absent; dependent metrics `INSUFFICIENT_DATA`/`NOT_EVALUABLE` per dictionary. **Never 0.** |
| Numeric `0` (incl. `0.0`, `-0`) | `Decimal("0")` — a real observed zero | Shown as a real zero where the dictionary distinguishes it (e.g. Borrowings = 0 ⇒ ratio 0.0000 is real, dictionary §8) |
| Numeric non-zero | `Decimal` parsed from the cell's stored decimal string at full precision | — |
| Text (incl. numeric-looking text) or boolean | `TYPE_ERROR` sentinel — stored raw for audit, **never parsed, never coerced** | Treated as missing for calculation + dataset-level warning `NON_NUMERIC_VALUE` recorded against that (period, concept) |
| Error value (stored constant cell) | `TYPE_ERROR` sentinel — stored raw for audit, **never parsed, never coerced** | As above |
| Formula cell — cached value present and numeric | Cached `Decimal` used as the observation value (same rules as a stored constant); formula text recorded as provenance | See formula-cell rules below |
| Formula cell — cached value missing | `None` (missing) with reason `FORMULA_WITHOUT_CACHED_VALUE` — **not** zero, **not** `TYPE_ERROR`; formula text logged | Concept missing for that period (dependents `INSUFFICIENT_DATA`/`NOT_EVALUABLE` per §3.4) + dataset warning `FORMULA_WITHOUT_CACHED_VALUE` |
| Formula cell — cached value present but non-numeric (text/error) | `TYPE_ERROR` sentinel — stored raw for audit, **never parsed, never coerced**; formula text logged | Treated as missing for calculation + warning `NON_NUMERIC_VALUE` |

Missing (blank, or formula without cached value) and invalid (`TYPE_ERROR`) are **distinct**
representations throughout: missing means "no value was supplied"; `TYPE_ERROR` means "a
non-numeric value was supplied." They must never be conflated, and neither is ever 0.
Formulas are never evaluated or recalculated (see detailed rules below).

**Formula cells (binding — the importer must NEVER evaluate formulas):**
- Detection/inspection is purely syntactic on the stored cell: a cell is a formula cell iff it
  carries a formula element (in XLSX XML, an `<f>` element; equivalently, a reader exposing a
  distinct `value` vs `formula`/`data_type == 'f'` distinction). The importer reads and stores
  **both** fields separately when present: (a) the raw **formula text** exactly as stored, and
  (b) the **cached value** exactly as stored alongside it. It must never compute, re-evaluate,
  or "recalculate" a formula — with openpyxl this means `load_workbook(..., data_only=True)`
  semantics (or reading the cached `<v>` directly from XML): the formula string is taken from a
  non-`data_only` pass / the `<f>` element, the cached value from the `data_only` pass / `<v>`.
- **Cached value present and numeric:** use that cached `Decimal` as the observation value
  (same rules as a stored constant); record the formula text in the import log/
  observation provenance (`source_formula`) for audit.
- **Cached value missing** (formula cell with no `<v>`/no cached result — e.g. a file written
  by a generator that never calculated it): representation is **`None` (missing) with reason
  `FORMULA_WITHOUT_CACHED_VALUE`**, *not* zero and *not* a `TYPE_ERROR`. The concept is treated
  as missing for that period (dependents `INSUFFICIENT_DATA`/`NOT_EVALUABLE` per §3.4), the
  formula text is logged, and a dataset warning `FORMULA_WITHOUT_CACHED_VALUE` is recorded
  against that (period, concept). The value must never be derived by evaluating the formula.
- **Cached value present but non-numeric** (text/error cached result): `TYPE_ERROR` per the
  table above; formula text still logged.
- (In the reference workbook every required field is a stored constant; the META
  `Number of shares` formula cell is out of scope and is only logged if encountered.)

### 3.4 Missing, renamed, ambiguous or duplicated labels

Per-metric consequences (other metrics with available inputs still evaluate — PDA-5B):

- **Required label absent** in its block, or **renamed without alias**: the concept is missing
  for every period. Metrics depending on it ⇒ `INSUFFICIENT_DATA` (`MISSING_INPUT`);
  reconciliations depending on it ⇒ `NOT_EVALUABLE` (§10.4.6). Import itself **succeeds**
  (dataset stored with the gaps disclosed) unless a *structural* rule (§3.1) fails.
- **Label present but value cell non-numeric** for a period: the observation is stored as
  `TYPE_ERROR` with its raw source value preserved (§3.3, §6) and dataset warning
  `NON_NUMERIC_VALUE` recorded against that (period, concept). The value is **unavailable for
  calculation** for that period (dependents `INSUFFICIENT_DATA`/`NOT_EVALUABLE`), but it is
  **not** converted into a genuine blank and must **not** be silently stored as ordinary `None`.
  (Contrast §3.3: a formula cell with *no* cached value is genuinely missing — `None` with
  `FORMULA_WITHOUT_CACHED_VALUE`; that rule is unchanged.)
- **Ambiguous** (cannot be resolved by §3.2, e.g. totals out of order): concept = missing,
  as above, plus dataset warning `AMBIGUOUS_LABEL`.
- **Same normalised label twice in one block** (other than the `Total` alias pair):
  `DUPLICATE_LABEL` — neither occurrence is used (never first/last); the concept is missing
  for that block, dependents get `INSUFFICIENT_DATA`/`NOT_EVALUABLE`. This is distinct from
  PDA-5C duplicate *records* (§3.5): a duplicate label is a workbook-structure defect;
  a duplicate record is two values for one `(dataset, period, concept)` key.

### 3.5 Duplicate records (PDA-5C restated for the importer)

After extraction, observations are keyed `(dataset_version, period_end, concept,
period_concept=annual)`. Any duplicate key — e.g. two columns with the same period-end date
carrying the same concept — **rejects the whole dataset version** before storage of any of
its observations; the rejection (key, values, source coordinates) is written to the import
log. Never merge, average, overwrite, or pick one. A re-import that *corrects* a workbook is
a new dataset version (§6), which is the only legitimate way values change.

### 3.6 Statement-basis assertion (explicit; never inferred)

- The importer **requires** an explicit assertion at import time (CLI flag/config, recorded in
  the dataset record): `statement_basis ∈ {STANDALONE, CONSOLIDATED, UNKNOWN}` and
  `basis_verification_status ∈ {VERIFIED, UNVERIFIED, DISPUTED}` and a free-text
  `evidence_reference`.
- **Default when omitted:** `UNKNOWN` / `UNVERIFIED` / empty. The system must **never** infer
  basis from company name, file name, Screener behaviour, or figure-matching.
- Asserting `VERIFIED` with an empty `evidence_reference` is invalid input ⇒ recorded as
  `UNVERIFIED` + dataset warning `BASIS_ASSERTION_DOWNGRADED` (fail-safe, never fail-silent).
- **Workbook-specific pre-registered assertion (the only one):** NATIONAL ALUMINIUM COMPANY
  LTD, workbook SHA-256
  `2691ce5ccc4c7d0885a388c78c6d9e623dda8cf96760512933c7b748ea538922` ⇒ `STANDALONE` / `VERIFIED` /
  evidence `docs/research/D1_STATEMENT_BASIS_INVESTIGATION.md`, scope `FY2017–FY2026 annual`
  (annual periods ending 31 March 2017 through 31 March 2026). This assertion is keyed to that exact file hash;
  any other file — even the same company — requires a fresh explicit assertion.
- Mixing prevention: every calculation takes inputs from **exactly one** `dataset_version`;
  the API does not accept values from two versions. Every result copies the dataset's four
  basis fields (§11). A calculation whose inputs somehow span bases is structurally impossible
  in Phase 3a (no cross-dataset function exists); dataset-level operations that list multiple
  versions must display each version's basis separately.

### 3.7 Units

Workbook unit is **asserted at import** (default `INR_CRORE` only when the importer operator
confirms it; the reference workbook is ₹ crore) and validated by V5 (§5). The unit is stored
per dataset and per observation, and copied to every result (§11). A future workbook in other
units is out of Phase 3a scope: V5 failure ⇒ unit claim unverified at dataset level (dictionary
§10.1), never silent rescaling.

## 4. (Reserved — F-3 tolerance table follows as §5.)

## 5. F-3 rulings — V1–V5 tolerance table (binding; dictionary §10.4 unchanged)

**Derivation principle (from dictionary §10.4.4):** `bound = k × u/2`, where `u` is the unit in
the last place of the stored source values and `k` is the number of **independently rounded
stored values participating in the identity, on both sides**. A *derived* intermediate (e.g.
Operating Profit, computed from stored components) is not itself rounded, so its rounding
uncertainty is the sum of its components' — it contributes its component count, not 1.
PASS/ROUNDING/MISMATCH/NOT_EVALUABLE semantics are exactly dictionary §10.4.4–7. `diff` is
always computed in decimal at full precision before any comparison.

| ID | Identity (diff = LHS − RHS) | Unit | Stored components (both sides) | u | k | Bound = k·u/2 |
|---|---|---|---|---|---|---|
| V1 | (Operating Profit + Other Income − Depreciation − Interest) − PBT | ₹ cr | Operating Profit is **derived** from 8 stored values (Sales, Raw Material Cost, Change in Inventory, Power and Fuel, Other Mfr. Exp, Employee Cost, Selling and admin, Other Expenses) + Other Income, Depreciation, Interest, PBT = **12** | ₹0.01 cr | **12** | **₹0.06 cr** |
| V2 | (PBT − Tax) − Net profit | ₹ cr | PBT, Tax, Net profit = **3** | ₹0.01 cr | **3** | **₹0.015 cr** |
| V3a | (Equity Share Capital + Reserves + Borrowings + Other Liabilities) − Total (liabilities side) | ₹ cr | 4 components + total = **5** | ₹0.01 cr | **5** | **₹0.025 cr** |
| V3b | (Net Block + Capital Work in Progress + Investments + Other Assets) − Total (assets side) | ₹ cr | 4 components + total = **5** | ₹0.01 cr | **5** | **₹0.025 cr** |
| V3c | Total (liabilities side) − Total (assets side) | ₹ cr | 2 totals = **2** | ₹0.01 cr | **2** | **₹0.01 cr** |
| V4 | (OCF + Investing CF + Financing CF) − Net Cash Flow | ₹ cr | 3 components + net = **4** | ₹0.01 cr | **4** | **₹0.02 cr** |
| V5 | (No. of Equity Shares × Face value) − (Equity Share Capital × 10⁷) | **₹** (both sides converted) | Equity Share Capital only = **1** (share count and ₹5 face value are exact integers in this format) | ₹100,000 (= ₹0.01 cr × 10⁷) | **1** | **₹50,000** |

**Smallest representable residual increments** (derived — see §5 boundary tests): for V1–V4 every
participating stored value is a multiple of ₹0.01 cr (verified: reference-workbook monetary cells
are uniformly stored to 2dp in ₹ cr) and every identity coefficient is ±1, so any achievable
`diff` is a multiple of **₹0.01 cr** — the smallest positive increment `s = ₹0.01 cr` (= u), regardless
of bound size. For V5, share counts are integers and face value is ₹5, so `No. of Equity Shares ×
Face value` can move in steps of ₹5; `Equity Share Capital × 10⁷` moves in steps of ₹100,000. Their
difference can therefore achieve increments of **₹5** (`s = ₹5`) in principle — *not* ₹100,000
(u of the rounded input). E.g. perturbing the share count by 1 share moves diff by ₹5. (Whether the
reference workbook's stored share counts happen to land on coarser residues — +₹44,420, −₹12,510,
−₹41,065 — is a property of that file, not of the identity's representable increments.)

**Why V1's k = 12 (not 5):** Operating Profit is not a stored, rounded number — the dictionary
§6.C derivation computes it from 8 stored values. Each carries up to u/2 rounding error, and
those errors propagate into the derived value. Counting it as 1 would understate the possible
accumulated rounding by more than half and could false-flag MISMATCH on a correctly assembled
future workbook. k = 12 is the honest count under §10.4.4's own definition. *(Approved decision
U-A in §11 — derived, not invented; user-approved k=12, k=5 rejected; not implementation
authorization.)*

**Why these bounds cannot hide a material error:** the largest bound is ₹0.06 cr (V1) against
identity magnitudes of ₹10³–10⁴ cr — roughly 0.001% or less. A genuine misstatement, swapped
row, or restatement difference (cf. the ₹33.33 cr FY2022 Other Income gap) exceeds every bound
by two to three orders of magnitude and will correctly classify as MISMATCH. The bounds exist
solely to absorb source-precision rounding, exactly as §10.4 intends.

**Outcomes per check** (apply per period; for V3 apply per sub-check V3a/V3b/V3c and then take
the worst severity: MISMATCH > NOT_EVALUABLE > ROUNDING > PASS — V3 as a whole inherits the
worst sub-verdict, and dependent-metric consequences follow §10.4.5–7):

| Outcome | Condition |
|---|---|
| PASS | `diff = 0` exactly at source precision |
| ROUNDING | `0 < |diff| ≤ bound` |
| MISMATCH | `|diff| > bound` |
| NOT_EVALUABLE | any participating input missing / TYPE_ERROR / ambiguous (§3.3–3.4) |

**Boundary tests (mandatory in the acceptance suite, synthetic fixtures):** for each bound B
with smallest representable positive increment `s` (derived above: `s = ₹0.01 cr` for V1–V4,
`s = ₹5` for V5), construct diffs `0` (PASS), a positive value `≤ B` (ROUNDING — use `B` itself
only when `B` is representable: V1 ₹0.06, V3c ₹0.01, V4 ₹0.02, V5 ₹50,000. For V2 (B ₹0.015) and
V3a/b (B ₹0.025) the bound is **not** a multiple of ₹0.01 and therefore not representable from
2dp source values, so use the largest representable value ≤ B instead: V2 ₹0.01, V3a/b ₹0.02),
the **smallest
representable value strictly above B** (MISMATCH), and one missing-input case (NOT_EVALUABLE).
The smallest-above-B values are **not** uniformly `B + u`:

| Check | B | s | Largest representable ≤ B (ROUNDING) | Smallest representable > B (MISMATCH) |
|---|---|---|---|---|
| V1 | ₹0.06 cr | ₹0.01 cr | ₹0.06 cr (= B, inclusive) | ₹0.07 cr (B + s) |
| V2 | ₹0.015 cr | ₹0.01 cr | ₹0.01 cr | ₹0.02 cr |
| V3a | ₹0.025 cr | ₹0.01 cr | ₹0.02 cr | ₹0.03 cr |
| V3b | ₹0.025 cr | ₹0.01 cr | ₹0.02 cr | ₹0.03 cr |
| V3c | ₹0.01 cr | ₹0.01 cr | ₹0.01 cr (= B, inclusive) | ₹0.02 cr (B + s) |
| V4 | ₹0.02 cr | ₹0.01 cr | ₹0.02 cr (= B, inclusive) | ₹0.03 cr (B + s) |
| V5 | ₹50,000 | ₹5 | ₹50,000 (= B, inclusive; e.g. share count perturbed so residue = 50,000) | ₹50,005 (B + s) |

Note the correction this makes to naive `B + u` reasoning: for V2/V3a/V3b the bound itself is not
representable from 2dp source values (multiples of ₹0.01 cr), so "B exactly" cannot be constructed
from real-shaped inputs — the test uses the nearest representable values on each side instead.
For V5, `B + u = ₹150,000` would be a valid MISMATCH example but **not** the smallest: because the
share-count side moves in ₹5 steps, ₹50,005 is the smallest representable above-bound residue.
Fixture construction is by perturbing a single stored component by the stated amount (never by
writing a bare diff), so each fixture remains a physically possible workbook.
Reference-workbook regression: V1–V4 diffs are exactly 0.00 in all 10 years (independently
confirmed); V5 residues are +₹44,420 (FY17–18), −₹12,510 (FY19–20), −₹41,065 (FY21–26) — all
ROUNDING, none MISMATCH.

## 6. F-6 rulings — local SQLite storage design (no database yet)

One SQLite file (e.g. `value.db` in the project dir), no server, no network. Decimal values are
stored as **TEXT** (exact decimal strings) — never REAL/float. Tables:

| Table | Contents (key fields) |
|---|---|
| `datasets` | `dataset_version_id` (PK), workbook filename, workbook SHA-256, importer version, `MD-VALUE v1.2` + dictionary SHA-256, asserted unit, the four basis fields + assertion provenance text, import timestamp (UTC ISO-8601), status (`ACCEPTED`/`REJECTED` + reason), supersedes-version link |
| `observations` | `dataset_version_id`, `period_end` (date), `period_concept`=`annual`, `concept`, source sheet, source coordinates (row/column as read), source row label (raw + normalised), `value` TEXT (exact `Decimal` string) or NULL, `raw_source_value` TEXT (lossless raw stored cell content, NULL only for a genuinely blank cell), `source_formula` TEXT (original formula text, NULL for non-formula cells), `raw_cell_type` (e.g. `blank`/`numeric`/`text`/`boolean`/`error`/`formula-numeric-cache`/`formula-nonnumeric-cache`/`formula-no-cache`), `reason_code` TEXT (NULL when no reason applies; otherwise e.g. `FORMULA_WITHOUT_CACHED_VALUE`, `NON_NUMERIC_VALUE`), UNIQUE(`dataset_version_id`, `period_end`, `concept`, `period_concept`) — the PDA-5C enforcement point |
| `reconciliations` | dataset version, period, check ID (V1/V2/V3a/V3b/V3c/V4/V5), diff TEXT, bound TEXT, outcome, reason code |
| `metric_results` | dataset version, metric ID, period/concept, unrounded value TEXT, display value TEXT, status, reason codes (JSON list), disclosures (JSON list), spec version + hash, basis fields snapshot, input trace (JSON: each input's sheet/label/row/value plus its `observations` provenance — `raw_source_value`, `source_formula`, `raw_cell_type`, `reason_code`) |
| `import_log` | timestamped events: structural errors, TYPE_ERRORs, duplicate rejections, alias resolutions, basis downgrades |

**Observation-level audit provenance (binding — persisted on every `observations` row, linked
to the exact `dataset_version_id` + `period_end` + `concept`; the generic `import_log` is a
supplement, never the sole record of cell-level provenance):** columns `raw_source_value`
(lossless raw stored content; NULL only for a genuinely blank cell), `source_formula` (NULL
exactly for non-formula cells), `raw_cell_type`, `reason_code` (NULL when no reason applies),
plus `value`, source sheet/coordinates/label. The five cell states are stored distinctly and
must be reconstructible from the row alone:

| # | Cell state | `value` | `raw_source_value` | `source_formula` | `raw_cell_type` | `reason_code` |
|---|---|---|---|---|---|---|
| 1 | Genuinely blank cell | NULL | NULL | NULL | `blank` | NULL |
| 2 | Formula, no cached value | NULL | NULL (no cached content) | formula text as stored | `formula-no-cache` | `FORMULA_WITHOUT_CACHED_VALUE` |
| 3 | Stored nonnumeric (text/boolean/error constant) | NULL | raw stored content, lossless | NULL | `text`/`boolean`/`error` | `NON_NUMERIC_VALUE` (state: `TYPE_ERROR`) |
| 4 | Formula, nonnumeric cached result | NULL | cached raw content, lossless | formula text as stored | `formula-nonnumeric-cache` | `NON_NUMERIC_VALUE` (state: `TYPE_ERROR`) |
| 5 | Valid numeric (constant, or numeric formula cache) | exact `Decimal` TEXT (incl. real `0`) | stored / cached numeric string | formula text if formula cell, else NULL | `numeric` / `formula-numeric-cache` | NULL |

Rules: (i) `value` NULL alone never distinguishes states 1–4 — `raw_cell_type` + `reason_code`
(+ `source_formula`) do; a `TYPE_ERROR` row retains its `raw_source_value` and is never
rewritten as an ordinary blank/`None` row. (ii) No formula is ever evaluated to fill any
field. (iii) Provenance is part of row identity for §6 rule (a) idempotency: a changed raw
value, formula, or reason produces a new dataset version, never an in-place edit.

Rules: (a) **Dataset-version identity & idempotency** — the identity comparison comprises
**all** of: (1) workbook SHA-256; (2) statement-basis assertion + verification status;
(3) evidence reference and other import assertions, incl. asserted unit; (4) frozen dictionary
version (`MD-VALUE v1.2`) + SHA-256; (5) **importer version** (already a `datasets` field);
(6) extraction/provenance specification version, if separately versioned. Phase 3a has no
separate extraction-spec version: **the importer version must identify the
extraction/provenance behaviour** (§3.3–§3.4 rules as implemented), so any change to that
behaviour bumps the importer version — no new versioning mechanism is introduced. Irrelevant
operational metadata (import timestamp, workbook filename) is **not** part of identity.
**No-op:** if every identity input (1)–(6) matches an existing ACCEPTED dataset, re-import
returns its `dataset_version_id` unchanged (stored observations/provenance untouched, no
duplicate version). **New version:** if *any* identity input differs — including an importer-
version change that alters extraction, hence any `value`/`raw_source_value`/`source_formula`/
`raw_cell_type`/`reason_code`/coordinates/label outcome — create a new dataset version with a
new ID; the earlier version is **immutable** (never modified or deleted; restatement
reproducibility, dictionary §3.5). A changed extraction result therefore never overwrites an
existing observation in place — this is the same rule as provenance rule (iii) above, viewed
from the dataset side. (b) Rejected imports
(§3.1/§3.5) store **only** an `import_log` entry + a `REJECTED` dataset row — no observations.
(c) Every query that produces a user-facing number joins back to `observations` + `datasets`;
a result without a complete trace row must not be emitted (§11 rule).

## 7. F-8 ruling — concrete T-PDA5-B2 fixture (FY2022 Other Income)

**Fixture inputs (all pre-existing evidence; nothing new is asserted):**

- Workbook (Screener standalone) FY2022 `Other Income` = **₹264.09 cr** — the stored
  observation. Annual Report face value (both bases) = **₹297.42 cr**; difference **₹33.33 cr**,
  unexplained/untraced, cell classified *partially verified* (D1 investigation §4.4;
  Decision Log D-1 limitations). Screener consolidated ≈ ₹298 cr ≈ AR face.

**Expected treatment (PDA-5B applied):**

1. The stored observation stays ₹264.09 cr. Nothing is overwritten, adjusted or averaged.
2. The dataset carries a caveat record:
   `{type: PARTIALLY_VERIFIED_CELL, period: FY2022, concept: Other Income,
     workbook_value: 264.09, alternative_evidence_value: 297.42, delta: 33.33,
     source: "D1 investigation §4.4 / Decision Log D-1", affects: [ROCE via V1/EBIT-identity]}`.
3. FY2022 ROCE result: value **31.80%** (unchanged — computed from workbook values),
   status **VALID** (unchanged — the caveat does not alter ROCE's own inputs' validity;
   V1 on workbook values is exact), and `disclosures` **includes the caveat ID above**.
   Status must **not** become `VALID_WITH_WARNING` merely because the caveat exists
   (T-PDA5-B1), and the disclosure must **not** be dropped (T-PDA5-B2).
4. The alternative ₹297.42 cr is stored only inside the caveat record (evidence), never as an
   observation, and is never substituted into any calculation (screener-comparison trace rules,
   dictionary §11, apply the same way).

This matches the frozen dictionary's actual treatment (U10: dataset-level context, "no
metric-level adjustment approved") — the fixture pins *where* that context appears (attached
disclosure on the affected metric), which is the only point §15.3 left open.

## 8. Acceptance-test traceability matrix (Phase 3a suite)

No implementation exists; nothing below claims a pass. "Module" names are the proposed
structure in §9. Fixture = real NALCO workbook / CSV values unless marked *synthetic*.

| Test (§15) | Requirement validated | Expected behaviour | Module | Fixture |
|---|---|---|---|---|
| 15.1 #1–3 | §4 revenue growth + CAGR path rules | 58.72% / −26.33% / 10.04% | `metrics/growth` | real |
| 15.1 #4–6 | §5 total-PAT growth; manual note, no auto-flag | 840.12% / −92.02% / 27.17%, VALID + manual note | `metrics/growth` | real |
| 15.1 #7–15 | §6 ROCE, approved EBIT, exact AvgCE | 8.81/22.90/−0.40/11.36/31.80/13.35/15.16/41.57/35.87% | `metrics/roce` | real |
| 15.1 #16, #20 | §3.4/§7 FY2017 insufficient | `INSUFFICIENT_DATA` + `MISSING_OPENING_BALANCE` | `metrics/roce`, `metrics/roe` | real |
| 15.1 #17–19 | §7 ROE total-PAT/avg-equity | 25.41 / 29.15 / 1.35% | `metrics/roe` | real |
| 15.1 #21–23 | §8 single-line label + D-4 disclosure | 0.0027× / 0.0101× / 0.0012×, exact label | `metrics/leverage` | real |
| 15.1 #24–28 | §9 conversion windows/sign rules | 1.107× / 0.588× / −2.522× / 1.126× / 1.190× | `metrics/cashflow` | real |
| 15.2 T-PDA4-1 | PDA-4 exact averages | AvgCE 11679.275 / 10363.595 / 20075.045 used internally | `metrics/roce` | real |
| 15.2 T-PDA4-2 | Display rounding | 8.814958…% ⇒ 8.81% | `core/money` | real |
| 15.2 T-PDA4-3 | V5 ₹ conversion | +44,420 ≤ 50,000 ⇒ ROUNDING, never MISMATCH | `recon/v5` | real + *synthetic* (₹50,000 ⇒ ROUNDING; ₹50,005 ⇒ MISMATCH per §5) |
| 15.2 T-PDA4-4 | V1–V4 units/bounds | diffs 0.00 ⇒ PASS; boundary fixtures per §5 | `recon/*` | real + *synthetic* |
| 15.3 T-PDA5-A1 | PDA-5A negative Borrowings | −0.1000×, `VALID_WITH_WARNING`, input shown | `metrics/leverage` | *synthetic* (Borrowings −10, Equity 100) |
| 15.3 T-PDA5-A2 | PDA-5A negative Sales | −150.00%, abs change shown, `VALID_WITH_WARNING` | `metrics/growth` | *synthetic* (−50 vs prior 100) |
| 15.3 T-PDA5-A3 | PDA-5A reconciliation override | identity MISMATCH ⇒ `INSUFFICIENT_DATA`/`RECONCILIATION_MISMATCH` | `recon` + `metrics/leverage` | *synthetic* |
| 15.3 T-PDA5-B1 | PDA-5B no auto-downgrade | FY2022 metrics keep own statuses; caveat visible at dataset level | `core/status` | real (U10 caveat) |
| 15.3 T-PDA5-B2 | PDA-5B material caveat disclosed | §7 fixture: FY22 ROCE 31.80% VALID **with** caveat disclosure attached | `core/status` + trace | real-evidence fixture (§7) |
| 15.3 T-PDA5-C1 | PDA-5C duplicate rejection | whole version rejected; restated new version accepted | `importer` + storage UNIQUE | *synthetic* |
| §3.1 Stage 1 | Period validation — year-end form | non-31-March period-end ⇒ `UNSUPPORTED_YEAR_END`, whole dataset version rejected (nothing stored) | `importer` | *synthetic* (e.g. one 30-Sep column) |
| §3.1 Stage 2 | Period validation — sequence structure | gapped, duplicated, or out-of-order March year-ends ⇒ `PERIOD_STRUCTURE_MISMATCH`, whole dataset version rejected | `importer` | *synthetic* (3 fixtures) |
| §3.3/§6 prov. 1 | Provenance state 1 — blank cell | persisted row: `value` NULL, `raw_source_value` NULL, `source_formula` NULL, `raw_cell_type`=`blank`, `reason_code` NULL | `importer` + `storage` | *synthetic* |
| §3.3/§6 prov. 2 | Provenance state 2 — formula, no cached value | `value` NULL, formula text kept in `source_formula`, `raw_cell_type`=`formula-no-cache`, `reason_code`=`FORMULA_WITHOUT_CACHED_VALUE`; never evaluated | `importer` + `storage` | *synthetic* |
| §3.3/§6 prov. 3 | Provenance state 3 — stored nonnumeric | `value` NULL, raw content kept losslessly, `source_formula` NULL, `raw_cell_type`∈{`text`,`boolean`,`error`}, `reason_code`=`NON_NUMERIC_VALUE` (`TYPE_ERROR`) | `importer` + `storage` | *synthetic* |
| §3.3/§6 prov. 4 | Provenance state 4 — formula, nonnumeric cache | `value` NULL, cached raw kept + formula text kept, `raw_cell_type`=`formula-nonnumeric-cache`, `reason_code`=`NON_NUMERIC_VALUE` (`TYPE_ERROR`) | `importer` + `storage` | *synthetic* |
| §3.3/§6 prov. 5 | Provenance state 5 — valid numeric | `value` = exact Decimal TEXT (incl. real `0`), raw numeric string kept, `reason_code` NULL; formula text kept iff formula cell | `importer` + `storage` | real + *synthetic* |
| §3.3–§3.4 | Nonnumeric ≠ missing | states 3–4 never rewritten as blank/`None` (raw + reason preserved); affected metrics `INSUFFICIENT_DATA`, reconciliations `NOT_EVALUABLE`; calculations never consume them as numeric | `importer` + `metrics`/`recon` | *synthetic* |
| §6 idempotency | Dataset identity & immutability | identical identity (workbook hash, assertions incl. unit/evidence, dictionary version+hash, importer version) ⇒ no-op, same `dataset_version_id`; changed hash/assertion **or importer version** ⇒ new immutable version; existing observations/provenance never overwritten | `storage` | *synthetic* (re-import fixtures) |

Deferred (not in Phase 3a): §15.1 #29–34, V6, all quarterly/TTM tests.

## 9. Beginner-friendly implementation sequence

Each step is independently testable; do not start a step until the previous step's criteria pass.
Python concepts are named so you know what to learn *before* writing that step.

| # | Build | Learn first | Deliverable | Tests / completion criteria |
|---|---|---|---|---|
| 0 | Project skeleton: folder `src/value_analyser/`, venv, `requirements.txt` (only `openpyxl`, `pytest`) | venv, pip, modules/packages | Empty package; `python -m value_analyser` prints version | Runs; no other deps |
| 1 | `core/money.py`: parse cell→`Decimal`; display-round (HALF_UP); exact-average helper | `decimal` module, quantize, why float is banned | Money helpers | 4550.50−836.59 = 3713.91 exactly; T-PDA4-2 passes |
| 2 | `importer/workbook_reader.py`: open `.xlsx` read-only (`data_only` cached values + separate formula-text pass, never evaluate — §3.3); dump Data Sheet labels/values/dates to JSON | openpyxl read modes, dicts, file/hashlib SHA-256 | Raw dump of reference workbook | Dump matches CSVs cell-for-cell; workbook hash = `2691ce5ccc4c7d0885a388c78c6d9e623dda8cf96760512933c7b748ea538922` |
| 3 | `importer/labels.py`: §3.2 normalisation + alias table; block finder §3.1 | string methods, Unicode, exceptions | Concept extraction per block/period | Renamed/missing/duplicate-label fixtures behave per §3.4; `Total` alias resolves on reference file |
| 4 | `importer/dataset.py`: dataset model, blank/zero/TYPE_ERROR handling (§3.3), duplicate-key check (§3.5), basis assertion (§3.6) | dataclasses, sets, enums | In-memory dataset version | T-PDA5-C1 passes; blank≠zero fixtures pass |
| 5 | `recon/`: V5 first (units!), then V1–V4; result objects with bound/outcome/reason | functions returning objects, comparison logic | Reconciliation engine | §5 boundary fixtures (incl. smallest-above-bound values) + real-file regression (0.00 / ROUNDING residues) pass |
| 6 | `metrics/` pure functions (one file per metric, §9 modules): inputs→(value, status, reasons, disclosures) | pure functions, edge-case tables, enums for statuses | Six metric calculators | §15.1 #1–28 pass verbatim |
| 7 | `core/status.py`: PDA-5A/B rules incl. §7 caveat attachment | enums, dicts of disclosures | Status/disclosure layer | T-PDA5-A1…B2 pass |
| 8 | `storage/sqlite_store.py`: schema §6, idempotent import, TEXT decimals | sqlite3 module, transactions, UNIQUE constraints | `value.db` creation + save/load | Re-import same file = same version id; duplicate insert impossible |
| 9 | `cli.py` + `trace/export.py`: run import→gates→metrics→JSON report with full §11 trace | json, argparse, pathlib | End-to-end run on reference workbook | Report contains every §11 field incl. spec version `MD-VALUE v1.2` + hash; hand-check FY2022 ROCE trace |
| 10 | `tests/`: full §8 suite as pytest, golden-file comparison for report | pytest fixtures/parametrize | Green suite + golden report | All §8 tests pass; suite reruns deterministically (identical output hash) |

PostgreSQL is **not** used (one local user, one file — a server would add setup with no benefit).
Postponed beyond 3a: UI, quarterly (PDA-3), thresholds, capex/FCF, per-share metrics, deployment.

## 10. Financial and engineering protections (binding restatement)

No invented thresholds; no scores/grades/recommendations/GOOD-BAD verdicts; no automatic
warning triggers (dictionary §10.6 prevails over the Decision Log readiness-table wording —
F-4; FY2021 +840.12% is a manual example note, never a rule); missing never becomes zero;
no silent repairs of source data or reconciliation failures; no statement-basis inference;
no mixing of standalone/consolidated or of dataset versions; Borrowings-to-equity (single-line)
never presented as conventional debt-to-equity (D-4 disclosure mandatory); total-PAT ROE never
presented as owner-attributable (D-5 disclosure mandatory); alternative CE always under its
separately-named label (D-2); no FCF without capex (none exists); no quarterly/TTM data used
at all in Phase 3a (V5 residuals are ROUNDING-tolerance events, not exact-equality failures —
F-5; the presentation-sheet Trailing column is never read); original workbooks never modified;
no AI-API dependency; calculations deterministic and reproducible; every result traceable to
source sheet/label/row/value and to `MD-VALUE v1.2` (hash-verified).

**F-7 cosmetics (non-blocking, frozen text untouched):** §1.5 "subject to D-3 resolution"
phrasing, §9.4/§6.3/§9.3 cross-references to non-existent subsections, and residual "(v1.1)"
labels are recorded here as known cosmetics. They do not affect any computation and must not
be "fixed" by editing the frozen file (that would break the PDA-2 hash).

## 11. Unresolved questions

| # | Item | Status |
|---|---|---|
| U-A | V1 k = 12 (derived Operating Profit counted by its 8 components). Derived from §10.4.4's definition, but it is the one tolerance number the frozen text does not state outright. | **APPROVED by user:** **k = 12**, V1 rounding bound **₹0.06 crore**; the k=5 alternative (derived OP counted as 1) is **rejected**. Recording here is *not* implementation authorization. |
| U-B | Order-scoped alias for the two BALANCE SHEET `Total` rows (§3.2): first `Total` following `Other Liabilities` → `Total (liabilities side)`; second `Total` following `Other Assets` → `Total (assets side)`. Alternative (both totals missing) would make V3 permanently NOT_EVALUABLE on this format and is rejected. | **APPROVED by user:** adopt the **order-scoped aliases above**, with safeguards — both predecessor labels and their expected order must be established; if the expected structure cannot be established, both totals are ambiguous-missing; never guess or use fuzzy matching. Recording here is *not* implementation authorization. |
| U-C | None further known. All other F-2/F-3/F-6/F-8 items are fully specified above; no value in §5 was guessed — every k is counted from the identity's stored components (§5), and u values come from PDA-4 / the workbook's uniform 2dp ₹cr storage (verified: 0 of 280 monetary cells exceed 2dp). | — |

## 12. Exact proposed authorization statement (for user review)

> I authorize Phase 3a for VALUE under Option A (strict annual-only), as specified in
> `docs/PHASE3A_AUTHORIZATION_ADDENDUM.md` and the frozen `MD-VALUE v1.2`
> (SHA-256 `90d791f57e7287665a1deded9ea7476cb011c34df85d5229ba6d810084b16aac` — hash to be
> re-verified before coding). Scope: annual Data Sheet importer (labels/blocks, §3 rulings),
> reconciliations V1–V5 with the §5 tolerance table (incl. U-A), six annual metrics,
> SQLite storage (§6), §11 traceability, and the §8 acceptance suite (tests 1–28, §15.2, §15.3
> incl. the §7 T-PDA5-B2 fixture). Excluded: all quarterly/TTM processing (tests 29–34, V6
> deferred pending PDA-3), UI, thresholds/scores/verdicts, capex/FCF, per-share metrics,
> PostgreSQL, deployment. The frozen dictionary and Decision Log must not be edited.
> Implementation starts only after this authorization — not before.

---

*End of addendum. Prepared 2026-12-24; corrected 2026-12-23 (final correction review: complete
workbook hash, FY2017–FY2026 scope wording, §5 representable-increment boundary tests, §3.1 annual
31-March period validation, §3.3 formula-cell inspection rules, U-A/U-B initially recorded as
proposed decisions — **superseded by the later explicit user approvals** below); final consistency corrections (§3.1 two-stage annual-period error classification —
`UNSUPPORTED_YEAR_END` vs `PERIOD_STRUCTURE_MISMATCH`; §3.3 cell-value table aligned with
formula-cell rules — formula without cached value is missing, not `TYPE_ERROR`); audit-provenance
clarification (§3.4 nonnumeric ≠ blank; §6 observation-level provenance persisted per row);
idempotency/versioning clarification (§6 dataset-version identity incl. importer version);
U-A (k=12) and U-B (order-scoped `Total` aliases) **APPROVED by the user** and recorded in §11;
final audit corrections (§8 M-1 test rows, minor wording fixes) applied and verified.
**This addendum is APPROVED by the user as the final Phase 3a specification. Phase 3a
implementation remains UNAUTHORIZED** — §12 is a proposed authorization statement only, not an
executed authorization; implementation begins only on separate explicit user authorization.*
