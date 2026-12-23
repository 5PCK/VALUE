# Phase 1B.1 — Proposed Decision Log updates (NOT applied)

**Date:** 2026-12-23 · **Status:** proposals only. `docs/DECISION_LOG.md` has **not** been edited. These take effect only on explicit user approval. Basis: `PHASE1B1_INDEPENDENT_AUDIT.md` §§3–7 (independent recomputation + primary-source checks, Phase 1B.1).

---

## Proposed replacement for D-1 — Statement basis of the National Aluminium workbook

> - **Status:** ✅ **RESOLVED — `VERIFIED_STANDALONE`** (this workbook only; Phase 2 gate condition (a) satisfied by this update, condition (b) separate authorisation still required)
> - **Scope:** Applies **only** to `uploads/Natl. Aluminium.xlsx` (NATIONAL ALUMINIUM COMPANY LTD, FY2017–FY2026 annual values). Every future workbook/dataset must record its own basis; nothing here assumes a basis for any other file.
> - **Evidence:** 140 item-years compared (workbook vs Screener SA/CO vs audited NALCO AR SA/CO). 47 discriminating cells; **47/47 match standalone, 0 consolidated**, 93 identical-basis, 0 neither (independently reproduced Phase 1B.1, zero flips). 27 discriminating cells verified directly against audited AR pairs; workbook PBT/PAT exclude the consolidated-only JV share line in all 10 years (FY2023 JV −₹109.83cr … FY2026 −₹18.75cr). FY2017 consolidated extracted by audit (AR2016-17, JV −0.81; PBT 963.91 vs workbook/standalone 964.72).
> - **Known limitations retained:** 20/47 discriminating cells rest on Screener discrimination without a transcribed AR pair; FY2022 Other Income Δ₹33.33cr to AR face untraced (*partially verified*); FY2022 Sales discrimination presentation-dependent. None reverses the conclusion.
> - **Application policy (unchanged):** (1) consolidated preferred default; (2) standalone explicit alternative; (3) never auto-fallback; (4) never mix bases; (5) record actual basis per dataset; (6) unverified basis flagged explicitly, never assumed. Unknown-basis handling design requirement in previous D-1 text remains in force for future datasets.
> - **Note:** Verification was by documentary cross-check against audited annual reports (the §21 D-1 resolution path), not by any basis field in the workbook (none exists) or download-workflow selection (none recorded).

## Proposed amendment for D-6 — Share-count reductions FY2019 & FY2021

> - **Status:** ✅ **VERIFIED — both reductions are buybacks** (documentary evidence; replaces interim "close-standing investigation" status)
> - **FY2019:** `VERIFIED_BUYBACK`. 1,932,928,884 − 67,311,386 = 1,865,617,498. Evidence: NALCO letter to BSE/NSE 10 Dec 2018 (SEBI Buy-Back Regulations 2018, Reg. 11; tendering 13–28 Nov 2018), NSDL confirmation 07 Dec 2018, audited AR2018-19 Note 17.1 reconciliation explicitly labelling "Buy-back of shares". Post-buyback capital ₹932.81cr.
> - **FY2021:** `VERIFIED_BUYBACK`. 1,865,617,498 − 28,985,711 = 1,836,631,787. Evidence: NALCO letter 18 Mar 2021 (Reg. 11; tendering 25 Feb–10 Mar 2021; NSDL Annexure-A 18 Mar 2021) with pre/post reconciliation. Corrected post-buyback share capital **₹9,183,158,935 = ₹918.32cr** (filing prints nonstandard grouping `91,83,158,935`; digits = 1,836,631,787 × ₹5; = ₹9,328,087,490 − ₹144,928,555).
> - Face value ₹5 constant; New Bonus Shares (r71) empty throughout; Equity Share Capital is Data Sheet **row 57**, No. of Equity Shares **row 70**, face value **row 72** (audit-verified against workbook XML).
> - Classification rests on explicit buyback documents, not on extinguishment alone.

## Proposed Phase 2 gate wording (replaces gate rule)

> **Phase 2 gate (updated on approval):** Condition (a) — D-1 formally resolved — is satisfied for the National Aluminium workbook by the D-1 update above (scoped to that workbook only). Condition (b) — **separate, explicit user authorisation of Phase 2** — remains outstanding. Phase 2 (`PHASE 2 = NOT STARTED`, `PHASE 2 AUTHORIZATION = NOT GRANTED`) must not begin until condition (b) is separately and explicitly granted. D-6 verification does not bypass this gate.

---

**Phase 1B.1 audit end-state:** no Decision Log change applied; nothing staged/committed/pushed by the audit; Phase 2 not started.
