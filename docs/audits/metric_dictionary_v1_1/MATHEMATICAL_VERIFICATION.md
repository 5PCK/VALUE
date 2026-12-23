# Mathematical Verification — MD-VALUE v1.1 Examples & Reconciliations

**Date:** 2026-12-23 · **Method:** cold recalculation from `data/extracted/NATIONAL_ALUMINIUM_{annual,quarterly}.csv` using decimal arithmetic (prec=50); workbook formulas verified in sheet XML. No source document was corrected where a discrepancy was found — discrepancies are recorded as verdicts.
**Scope of recalculation:** every numbered example in dictionary §14 (14.1–14.7), the §6.B FY2022 proof, all §10.1 reconciliations (V1–V6, annual and quarterly), and the internal-consistency checks the dictionary relies on (annual = sum of 4 quarters).

Verdict key: **PASS** = document value reproduced (at its stated rounding). **FAIL** = not reproduced. **UNRESOLVED** = cannot be verified from available evidence. "Document value" = value printed in MD-VALUE v1.1.

## 1. Revenue growth (§14.1) — inputs: Sales r17

| Example | Document value | Independently calculated | Difference | Formula | Source inputs | Verdict |
|---|---|---|---|---|---|---|
| FY2022 YoY | +58.72% (unrounded +58.719443…%) | 58.7194429525…% ⇒ +58.72% | 0 at display rounding | ((14214.58−8955.79)/8955.79)×100 | Sales FY22 14214.58, FY21 8955.79 | PASS |
| FY2020 YoY | −26.33% (−26.327470…%) | −26.3274697982…% ⇒ −26.33% | 0 | ((8471.84−11499.32)/11499.32)×100 | 8471.84, 11499.32 | PASS |
| Sales CAGR FY17→26 | +10.04%/yr (10.039084…%) | 10.0390835206…%/yr ⇒ +10.04% | 0 | ((17843.05/7543.04)^(1/9)−1)×100, n=9 | endpoints 7543.04 → 17843.05 | PASS |
| Absolutes | +5258.79 / −3027.48 | 5258.79 / −3027.48 | 0.00 | difference | as above | PASS |

## 2. Profit growth — total PAT (§14.2) — inputs: Net profit r30

| Example | Document value | Independently calculated | Difference | Formula | Source inputs | Verdict |
|---|---|---|---|---|---|---|
| FY2021 YoY | +840.12% (840.121537…%), abs +1161.30 | 840.1215365695…% ⇒ +840.12%; abs 1161.30 | 0 | ((1299.53−138.23)/138.23)×100 | PAT 1299.53, 138.23 | PASS |
| FY2020 YoY | −92.02% (−92.020896…%), abs −1594.17 | −92.0208958670…% ⇒ −92.02%; abs −1594.17 | 0 | ((138.23−1732.40)/1732.40)×100 | 138.23, 1732.40 | PASS |
| PAT CAGR FY17→26 | +27.17%/yr (27.170766…%) | 27.1707656839…%/yr ⇒ +27.17% | 0 | ((5815.76/668.53)^(1/9)−1)×100 | 668.53 → 5815.76 | PASS |

Note: §14.2 status wording (VALID + manual note) is consistent with §5.E/§10.6 — but §5.G's parenthetical "(tiny-base warning)" contradicts it (Finding F-7). The number itself PASSes.

## 3. EBIT / ROCE (§14.3) — Operating Profit derived per §6.C; CE = r57+r58+r59

Operating Profit derivation inputs (r17−(r18−r19+r20+r21+r22+r23+r24)) reproduced exactly for all 10 years (e.g. FY2022: 4550.50). Proposed EBIT = OpProfit − Depreciation (r26); Screener EBIT = PBT (r28) + Interest (r27); v1.0 EBIT = proposed − Interest.

| FY | OpProfit (doc = calc) | Proposed EBIT (doc = calc) | AvgCE ₹cr (doc = calc) | Proposed ROCE unrounded⇒display (doc = calc) | Screener ROCE (doc = calc) | Verdict |
|---|---|---|---|---|---|---|
| 2018 | 1397.45 | 917.05 | 10403.34 | 8.814958…% ⇒ 8.82% | 19.62% (19.616585…%) | PASS |
| 2019 | 2892.53 | 2416.43 | 10550.55 | 22.903356…% ⇒ 22.90% | 25.99% (25.992010…%) | PASS |
| 2020 | 489.23 | −40.60 | 10275.84 | −0.395102…% ⇒ −0.40% | +2.26% (2.257528…%) | PASS |
| 2021 | 1782.82 | 1177.00 | 10363.59* | 11.357063…% ⇒ 11.36% | 12.77% (12.771630…%) | PASS |
| 2022 | 4550.50 | 3713.91 | 11679.27* | 31.799148…% ⇒ 31.80% | 34.06% (34.060333…%) | PASS |
| 2023 | 2450.07 | 1734.27 | 12987.40 | 13.353481…% ⇒ 13.35% | 15.15% (15.152455…%) | PASS |
| 2024 | 2872.91 | 2123.26 | 14005.55 | 15.160133…% ⇒ 15.16% | 20.00% (19.997644…%) | PASS |
| 2025 | 7564.64 | 6837.06 | 16447.77 | 41.568310…% ⇒ 41.57% | 43.74% (43.738878…%) | PASS |
| 2026 | 7946.78 | 7201.42 | 20075.04* | 35.872497…% ⇒ 35.87% | 39.19% (39.189202…%) | PASS |

\* Decimal-exact averages are 10363.595, 11679.275, 20075.045 (third-decimal .xx5 from averaging two 2dp stocks); the dictionary prints 2dp forms (10363.59, 11679.27, 20075.04). Unrounded ROCE above uses the **exact** average; using the printed 2dp average changes the 4th decimal of the % only (e.g. FY2022: 3713.91/11679.27 = 31.799148…% vs exact-average 31.799010…%). Display values unchanged. Recorded as a presentation note, not a failure — but §11 traceability should record which average (exact vs rounded) a future engine used. See Finding in AUDIT_SUMMARY (minor).

Identity checks (all exact, diff 0.00, 10/10 years): Screener EBIT − proposed EBIT = Other Income; proposed EBIT = PBT + Interest − Other Income; v1.0 EBIT column = proposed − Interest (596.60 … 7101.62) — all PASS. FY2017 ROCE INSUFFICIENT_DATA (no opening CE) — correct per §3.4. FY2022 proof (4550.50−836.59=3713.91; gap 3978.00−3713.91=264.09=O​I) — PASS.

## 4. ROE (§14.4) — PAT r30 ÷ avg(r57+r58)

| Example | Document | Calculated | Difference | Verdict |
|---|---|---|---|---|
| FY2022 | 25.41% (25.409312…%), AvgEq 11617.67 | 25.4093118500…% ⇒ 25.41%; AvgEq exact 11617.67 | 0 | PASS |
| FY2026 | 29.15% (29.145456…%) | 29.1454556571…% ⇒ 29.15%; AvgEq 19954.26 | 0 | PASS |
| FY2020 | 1.35% (1.350392…%) | 1.3503915970…% ⇒ 1.35%; AvgEq 10236.29 | 0 | PASS |
| FY2017 | INSUFFICIENT_DATA | no FY2016 closing in file | — | PASS (correct status) |

## 5. Borrowings-to-equity (single-line) (§14.5) — r59 ÷ (r57+r58)

| Example | Document | Calculated | Difference | Verdict |
|---|---|---|---|---|
| FY2026 | 0.0027× (0.002737…), 59.83/21862.76 | 0.0027366170…× ⇒ 0.0027× | 0 | PASS |
| FY2025 | 0.0101× (0.010071…), 181.74/18045.76 | 0.0100710638…× ⇒ 0.0101× | 0 | PASS |
| FY2020 | 0.0012× (0.001232…), 12.31/9988.07 | 0.0012324703…× ⇒ 0.0012× | 0 | PASS |

## 6. OCF & cash conversion (§14.6) — r82 ÷ r30

| Example | Document | Calculated | Difference | Verdict |
|---|---|---|---|---|
| Annual FY2026 | 1.107× (1.106987…), 6437.97/5815.76 | 1.1069868770…× ⇒ 1.107× | 0 | PASS |
| Annual FY2023 | 0.588× (0.588052…), 908.24/1544.49 | 0.5880517193…× ⇒ 0.588× | 0 | PASS |
| Annual FY2020 | −2.522× (−2.521594…), −348.56/138.23 | −2.5215944440…× ⇒ −2.522× | 0 | PASS |
| Cumulative FY22–26 | 1.126× (1.126134…), ΣOCF 19929.01/ΣPAT 17696.84 | 1.1261338182…×; sums exact | 0 | PASS |
| Cumulative FY17–26 | 1.190× (1.189554…), 27214.55/22877.94 | 1.1895542169…×; sums exact | 0 | PASS |

## 7. Quarterly / TTM (§14.7) — stored rows 41–50

| Item | Document | Calculated | Difference | Verdict |
|---|---|---|---|---|
| TTM Sales ending Sep-26 | 20465.59 | 4730.95+5012.82+5302.38+5419.44 = 20465.59 | 0.00 | PASS |
| TTM PAT | 7156.20 | 1601.02+1717.71+2002.38+1835.09 = 7156.20 | 0.00 | PASS |
| TTM Operating Profit | 9646.83 | 2179.28+2349.49+2707.50+2410.56 = 9646.83 | 0.00 | PASS |
| TTM Depreciation | 753.36 | 182.09+211.18+182.35+177.74 = 753.36 | 0.00 | PASS |
| TTM Other Income / Interest / PBT | 812.23 / 102.51 / 9603.19 | 812.23 / 102.51 / 9603.19 | 0.00 | PASS |
| Quarterly EBIT Sep-26 | 2232.82 (2410.56−177.74) | 2232.82 | 0.00 | PASS |
| TTM EBIT ending Sep-26 | 8893.47 | 9646.83−753.36 = 8893.47 (Σ quarterly EBITnew identical) | 0.00 | PASS |
| Quarterly YoY Sales Sep-26 | +26.26% (26.258405…%), vs Sep-25 4292.34 | 26.2584045066…% ⇒ +26.26% | 0 | PASS |

Basis status for all quarterly/TTM rows: document states UNKNOWN/UNVERIFIED — arithmetic PASS, basis **UNRESOLVED** (see QUARTERLY_TTM_BASIS_AUDIT).

## 8. Reconciliations (§10.1) — cold recalculation

| Check | Identity | Result (10 annual periods) | Verdict |
|---|---|---|---|
| V1 | OpProfit+OI−Dep−Int = PBT | diff 0.00 ×10 | PASS |
| V2 | PBT−Tax = Net profit | diff 0.00 ×10 | PASS |
| V3a | Eq+Res+Borr+OtherLiab = Total(liab) | diff 0.00 ×10 | PASS |
| V3b | NetBlock+CWIP+Inv+OtherAssets = Total(assets) | diff 0.00 ×10; totals equal | PASS |
| V4 | OCF+InvCF+FinCF = Net CF | diff 0.00 ×10 | PASS |
| V5 | Shares×FV = Capital×10⁷ | diff ₹ +44,420 (FY17–18), −12,510 (FY19–20), −41,065 (FY21–26) = −0.0044…−0.0013 cr — pure 2dp-₹cr source rounding of capital | PASS-WITH-NOTE (see Finding F-4: §10.4 bound must be unit-aware) |
| V6 | Quarterly: Sales−Exp=OP; OP+OI−Dep−Int=PBT; PBT−Tax=NP | diff 0.00 ×10 quarters ×3 identities | PASS |

Internal consistency (not claimed in §14 but relied on by §3.5a): sum of quarters Jun24–Mar25 = annual FY2025 exactly (Sales 16787.63, PBT 7135.10, PAT 5324.67); Jun25–Mar26 = FY2026 exactly (17843.05, 7767.45, 5815.76). PASS.

## 9. Supporting figures quoted in the dictionary

| Claim | Verification | Verdict |
|---|---|---|
| Interest÷Borrowings 3.6%–166.8% (§8.H, D-4) | Min FY2019 3.5634…%, max FY2026 166.8060…% | PASS |
| Other Liabilities 18–31% of BS (§8.H) | 18.21% (FY26) … 31.27% (FY20) | PASS |
| +5 more quarters needed for first quarterly YoY… (§4.D) | 10 quarters ⇒ first YoY at Q5 (Jun-25 vs Jun-24); dictionary needs 5 — correct | PASS |
| 8 quarters for TTM-vs-prior-TTM (§4.D) | TTM Sep-26 needs Dec24–Sep26 (8 quarters) — available (10) | PASS |

## 10. Tally

- Example checks: **34 PASS, 0 FAIL** (V5 counted PASS-WITH-NOTE; quarterly basis UNRESOLVED is an evidence verdict, not a maths failure).
- The only numerical presentation caveat: AvgCE exact half-paisa averages (§3 above) — immaterial at display precision, must be pinned by the §10.4/§11 recording rule in any implementation (exact-average recommended).
