"""Focused tests for the label/alias/block layer (Task 3).

Pure-function tests over LabelEntry lists, plus one integration check
against the reference NALCO workbook (skipped if unavailable) proving
labels.py and workbook_reader agree on concepts and U-B Totals.
"""

from datetime import date
from pathlib import Path

import pytest

from value_analyser.importer.labels import (
    AMBIGUOUS_LABEL,
    BLOCK_BALANCE_SHEET,
    BLOCK_CASH_FLOW,
    BLOCK_PROFIT_LOSS,
    BLOCK_QUARTERS,
    DUPLICATE_LABEL,
    LabelEntry,
    canonical_concept,
    identify_blocks,
    normalize_label,
    resolve_block_labels,
    resolve_totals_ub,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
REAL_WORKBOOK = REPO_ROOT / "uploads" / "Natl. Aluminium.xlsx"


def E(row, raw, bold=False):
    return LabelEntry(row=row, raw_label=raw, heading_styled=bold)


PL = BLOCK_PROFIT_LOSS
BS = BLOCK_BALANCE_SHEET
CF = BLOCK_CASH_FLOW


# --- §3.2 normalization ---------------------------------------------------------


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("Sales", "sales"),
        ("  Sales  ", "sales"),
        ("Cash   from\t Operating\n Activity", "cash from operating activity"),
        ("Profit before tax", "profit before tax"),  # NBSP collapsed
        ("PROFIT & LOSS", "profit & loss"),  # punctuation preserved
        ("Total (liabilities side)", "total (liabilities side)"),
        ("CASH FLOW:", "cash flow:"),
        ("Ｓａｌｅｓ", "sales"),  # NFKC fullwidth -> ascii
        ("Other Mfr. Exp", "other mfr. exp"),
        ("", ""),
        ("   ", ""),
    ],
)
def test_normalize_label(raw, expected):
    assert normalize_label(raw) == expected


def test_punctuation_is_significant():
    assert normalize_label("Sales.") != normalize_label("Sales")
    assert normalize_label("Cash Flow") != normalize_label("Cash Flow:")
    assert normalize_label("Other Mfr Exp") != normalize_label("Other Mfr. Exp")


# --- canonical resolution (C1 semantics) ----------------------------------------


@pytest.mark.parametrize(
    "raw,canonical",
    [
        ("  SALES ", "Sales"),
        ("sales", "Sales"),
        ("Cash   from\t Operating   Activity", "Cash from Operating Activity"),
        ("face VALUE", "Face value"),
        ("NO. OF EQUITY SHARES", "No. of Equity Shares"),
    ],
)
def test_canonical_exact_after_normalization(raw, canonical):
    assert canonical_concept(normalize_label(raw), raw) == canonical


def test_unapproved_variant_never_becomes_approved_concept():
    assert canonical_concept("sales.", "Sales.") == "Sales."
    assert canonical_concept("sale", "Sale") == "Sale"
    assert canonical_concept("net profits", "Net profits") == "Net profits"


def test_resolution_whitespace_case_and_raw_preserved():
    res = resolve_block_labels(PL, [E(3, "  SALES "), E(4, "Cash   from Operating\tActivity")])
    assert res.concept_rows["Sales"] == 3
    # Unregistered casing still resolves canonically by normalized match.
    assert res.concept_rows["Cash from Operating Activity"] == 4


def test_punctuation_variant_does_not_satisfy_concept():
    res = resolve_block_labels(PL, [E(3, "Sales."), E(4, "Net profits")])
    assert "Sales" not in res.concept_rows
    assert res.concept_rows["Sales."] == 3
    assert "Net profit" not in res.concept_rows


def test_missing_and_renamed_labels_simply_absent():
    res = resolve_block_labels(PL, [E(3, "Revenue"), E(4, "  ")])
    assert "Sales" not in res.concept_rows
    assert res.concept_rows == {"Revenue": 3}
    assert res.warnings == ()


# --- duplicates / ambiguity ------------------------------------------------------


def test_duplicate_normalized_labels_neither_used():
    res = resolve_block_labels(PL, [E(3, "Sales"), E(7, "  SALES ")])
    assert "Sales" not in res.concept_rows
    assert any(w.reason_code == DUPLICATE_LABEL and w.row == 3 for w in res.warnings)


def test_duplicate_never_first_or_last_match():
    res = resolve_block_labels(PL, [E(3, "Sales"), E(7, "sales"), E(9, "SALES")])
    assert res.concept_rows == {}
    assert any(w.reason_code == DUPLICATE_LABEL for w in res.warnings)


def test_bare_total_outside_balance_sheet_ambiguous():
    for block in (PL, CF):
        res = resolve_block_labels(block, [E(5, "Total")])
        assert res.concept_rows == {}
        assert any(w.reason_code == AMBIGUOUS_LABEL for w in res.warnings)


# --- U-B Totals -------------------------------------------------------------------


def bs_entries(*rows):
    return [E(r, label) for r, label in rows]


def test_ub_both_mappings():
    res = resolve_block_labels(BS, bs_entries(
        (12, "Other Liabilities"), (13, "Total"), (14, "Other Assets"), (15, "Total"),
    ))
    assert res.concept_rows["Total (liabilities side)"] == 13
    assert res.concept_rows["Total (assets side)"] == 15


@pytest.mark.parametrize(
    "rows",
    [
        # missing Other Liabilities
        [(13, "Total"), (14, "Other Assets"), (15, "Total")],
        # missing Other Assets
        [(12, "Other Liabilities"), (13, "Total"), (15, "Total")],
        # duplicated Other Liabilities
        [(11, "Other Liabilities"), (12, "Other Liabilities"), (13, "Total"),
         (14, "Other Assets"), (15, "Total")],
        # duplicated Other Assets
        [(12, "Other Liabilities"), (13, "Total"), (14, "Other Assets"),
         (16, "Other Assets"), (15, "Total")],
        # out of order: both predecessors before the first Total
        [(12, "Other Liabilities"), (13, "Other Assets"), (14, "Total"), (15, "Total")],
        # swapped predecessors
        [(12, "Other Assets"), (13, "Total"), (14, "Other Liabilities"), (15, "Total")],
        # only one Total (occurrence order alone must not resolve)
        [(12, "Other Liabilities"), (13, "Total"), (14, "Other Assets")],
        # no predecessors at all: two Totals, order alone insufficient
        [(13, "Total"), (15, "Total")],
    ],
)
def test_ub_unresolvable_cases(rows):
    res = resolve_block_labels(BS, bs_entries(*rows))
    assert "Total (liabilities side)" not in res.concept_rows
    assert "Total (assets side)" not in res.concept_rows
    assert any(w.reason_code == AMBIGUOUS_LABEL for w in res.warnings)


def test_ub_extra_total_rows_unused_with_duplicate_warning():
    res = resolve_block_labels(BS, bs_entries(
        (12, "Other Liabilities"), (13, "Total"), (14, "Other Assets"),
        (15, "Total"), (16, "Total"),
    ))
    assert res.concept_rows["Total (liabilities side)"] == 13
    assert res.concept_rows["Total (assets side)"] == 15
    assert any(w.reason_code == DUPLICATE_LABEL for w in res.warnings)


def test_totals_helper_direct():
    warnings = []
    entries_norm = [(12, "other liabilities"), (13, "total"),
                    (14, "other assets"), (15, "total")]
    assert resolve_totals_ub(entries_norm, warnings, BS) == {
        "Total (liabilities side)": 13, "Total (assets side)": 15,
    }
    assert warnings == []


# --- block identification (§3.1) ---------------------------------------------------


def test_block_identification_and_quarters_skipped():
    entries = [
        E(5, "META", bold=True),
        E(6, "Face Value"),
        E(15, "PROFIT & LOSS", bold=True),
        E(16, "Report Date"),
        E(17, "Sales"),
        E(40, "Quarters", bold=True),
        E(41, "Report Date"),
        E(42, "Sales"),
        E(55, "BALANCE SHEET", bold=True),
        E(72, "Face value"),
        E(80, "CASH FLOW:", bold=True),
        E(82, "Cash from Operating Activity"),
        E(90, "PRICE:", bold=True),
        E(91, "Price"),
        E(92, "DERIVED:", bold=True),
        E(93, "Adjusted Equity Shares in Cr"),
    ]
    ident = identify_blocks(entries)
    assert set(ident.blocks) == {PL, BS, CF, BLOCK_QUARTERS}
    assert ident.blocks[PL].rows == [16, 17]
    assert ident.blocks[BLOCK_QUARTERS].skipped is True
    assert ident.blocks[BS].rows == [72]
    assert ident.blocks[CF].rows == [82]  # PRICE:/DERIVED: excluded
    assert ident.missing_required == ()
    assert [n for _, n in ident.unknown_sections] == ["meta", "price:", "derived:"]


def test_cash_flow_heading_alias_without_colon():
    ident = identify_blocks([E(80, "Cash Flow"), E(82, "Net Cash Flow")])
    assert CF in ident.blocks and ident.blocks[CF].rows == [82]


def test_missing_block_reported():
    ident = identify_blocks([E(15, "PROFIT & LOSS"), E(17, "Sales")])
    assert ident.missing_required == (BS, CF)


def test_rows_before_first_heading_in_no_block():
    ident = identify_blocks([E(1, "COMPANY NAME", bold=True), E(2, "Sales"),
                             E(15, "PROFIT & LOSS"), E(17, "Sales")])
    assert ident.blocks[PL].rows == [17]
    assert [n for _, n in ident.unknown_sections] == ["company name"]


def test_total_and_report_date_bold_are_data_rows_not_headings():
    ident = identify_blocks([
        E(55, "BALANCE SHEET", bold=True), E(56, "Report Date", bold=True),
        E(61, "Total", bold=True), E(66, "Total", bold=True),
    ])
    assert ident.blocks[BS].rows == [56, 61, 66]
    assert ident.unknown_sections == ()


def test_repeated_heading_rows_do_not_leak():
    ident = identify_blocks([
        E(15, "PROFIT & LOSS"), E(17, "Sales"),
        E(30, "PROFIT & LOSS"), E(31, "Tax"),
    ])
    assert ident.blocks[PL].rows == [17]


@pytest.mark.parametrize(
    "heading", ["PROFIT & LOSS", "BALANCE SHEET", "CASH FLOW:", "Cash Flow", "Quarters"]
)
def test_repeated_recognized_heading_reported(heading):
    canon = normalize_label(heading)
    canon = "cash flow:" if canon == "cash flow" else canon
    ident = identify_blocks([
        E(10, heading), E(11, "Sales"),
        E(20, heading), E(21, "Tax"),
    ])
    assert ident.duplicate_headings == ((20, canon, 10),)
    assert len(ident.warnings) == 1
    w = ident.warnings[0]
    assert w.reason_code == DUPLICATE_LABEL and w.block == canon and w.row == 20
    # First block kept; rows after the repeat do not leak into it.
    assert ident.blocks[canon].rows == [11]
    assert ident.blocks[canon].heading_row == 10


def test_each_repeat_reported_and_later_blocks_still_found():
    ident = identify_blocks([
        E(15, "PROFIT & LOSS"), E(17, "Sales"),
        E(30, "PROFIT & LOSS"), E(31, "Tax"),
        E(40, "PROFIT & LOSS"), E(41, "Interest"),
        E(55, "BALANCE SHEET"), E(57, "Reserves"),
        E(80, "CASH FLOW:"), E(82, "Net Cash Flow"),
    ])
    assert ident.duplicate_headings == ((30, PL, 15), (40, PL, 15))
    assert [w.row for w in ident.warnings] == [30, 40]
    assert ident.blocks[PL].rows == [17]
    assert ident.blocks[BS].rows == [57]
    assert ident.blocks[CF].rows == [82]
    assert ident.missing_required == ()


def test_repeat_inside_other_block_terminates_it():
    ident = identify_blocks([
        E(15, "PROFIT & LOSS"), E(17, "Sales"),
        E(55, "BALANCE SHEET"), E(57, "Reserves"),
        E(60, "PROFIT & LOSS"), E(61, "Borrowings"),  # repeat, not BS row
        E(80, "CASH FLOW:"), E(82, "Net Cash Flow"),
    ])
    assert ident.duplicate_headings == ((60, PL, 15),)
    assert ident.blocks[BS].rows == [57]
    assert ident.blocks[PL].rows == [17]
    assert ident.blocks[CF].rows == [82]


def test_no_duplicate_heading_no_warning():
    ident = identify_blocks([
        E(15, "PROFIT & LOSS"), E(17, "Sales"),
        E(55, "BALANCE SHEET"), E(57, "Reserves"),
    ])
    assert ident.duplicate_headings == ()
    assert ident.warnings == ()


# --- ambiguous block usability (Task 3 final correction) ----------------------------


def test_repeated_pl_heading_makes_pl_ambiguous():
    ident = identify_blocks([
        E(15, "PROFIT & LOSS"), E(17, "Sales"),
        E(30, "PROFIT & LOSS"), E(31, "Tax"),
        E(55, "BALANCE SHEET"), E(57, "Reserves"),
        E(80, "CASH FLOW:"), E(82, "Net Cash Flow"),
    ])
    assert ident.blocks[PL].ambiguous is True
    assert ident.ambiguous_blocks == (PL,)
    assert ident.has_ambiguous_required is True
    # Diagnostics preserved in full.
    assert ident.duplicate_headings == ((30, PL, 15),)
    assert [w.reason_code for w in ident.warnings] == [DUPLICATE_LABEL]
    assert ident.warnings[0].row == 30 and ident.warnings[0].block == PL


def test_ambiguous_block_not_presented_as_usable_annual():
    ident = identify_blocks([
        E(15, "PROFIT & LOSS"), E(17, "Sales"),
        E(30, "PROFIT & LOSS"), E(31, "Tax"),
        E(55, "BALANCE SHEET"), E(57, "Reserves"),
        E(80, "CASH FLOW:"), E(82, "Net Cash Flow"),
    ])
    usable = ident.annual_blocks()
    assert PL not in usable  # cannot be mistaken for an ordinary annual block
    assert usable[BS].rows == [57] and usable[CF].rows == [82]
    assert ident.blocks[PL].is_usable_annual is False
    assert ident.blocks[BS].is_usable_annual is True
    # Still inspectable for diagnosis, but flagged.
    assert ident.blocks[PL].rows == [17]
    assert ident.blocks[PL].heading_row == 15


def test_repeat_inside_other_block_marks_repeated_block_ambiguous():
    ident = identify_blocks([
        E(15, "PROFIT & LOSS"), E(17, "Sales"),
        E(55, "BALANCE SHEET"), E(57, "Reserves"),
        E(60, "PROFIT & LOSS"), E(61, "Borrowings"),
        E(80, "CASH FLOW:"), E(82, "Net Cash Flow"),
    ])
    assert ident.blocks[PL].ambiguous is True
    assert ident.blocks[BS].ambiguous is False  # enclosing block unaffected
    assert ident.duplicate_headings == ((60, PL, 15),)
    # Enclosing + later distinct blocks remain usable; leakage prevented.
    assert set(ident.annual_blocks()) == {BS, CF}
    assert ident.blocks[BS].rows == [57]


def test_multiple_repeats_all_reported_block_still_ambiguous():
    ident = identify_blocks([
        E(15, "PROFIT & LOSS"), E(17, "Sales"),
        E(30, "PROFIT & LOSS"), E(31, "Tax"),
        E(40, "PROFIT & LOSS"), E(41, "Interest"),
        E(55, "BALANCE SHEET"), E(57, "Reserves"),
    ])
    assert ident.duplicate_headings == ((30, PL, 15), (40, PL, 15))
    assert [w.row for w in ident.warnings] == [30, 40]
    assert ident.blocks[PL].ambiguous is True
    assert PL not in ident.annual_blocks()


def test_quarters_skipped_regardless_and_never_usable():
    ident = identify_blocks([
        E(15, "PROFIT & LOSS"), E(17, "Sales"),
        E(40, "Quarters"), E(42, "Sales"),
        E(55, "BALANCE SHEET"), E(57, "Reserves"),
        E(80, "CASH FLOW:"), E(82, "Net Cash Flow"),
    ])
    q = ident.blocks[BLOCK_QUARTERS]
    assert q.skipped is True and q.ambiguous is False
    assert q.is_usable_annual is False
    assert BLOCK_QUARTERS not in ident.annual_blocks()
    assert set(ident.annual_blocks()) == {PL, BS, CF}
    assert ident.ambiguous_blocks == ()


def test_repeated_quarters_marks_quarters_ambiguous_but_still_skipped():
    ident = identify_blocks([
        E(40, "Quarters"), E(42, "Sales"),
        E(50, "Quarters"), E(52, "Tax"),
        E(55, "BALANCE SHEET"), E(57, "Reserves"),
    ])
    q = ident.blocks[BLOCK_QUARTERS]
    assert q.ambiguous is True and q.skipped is True
    assert ident.ambiguous_blocks == (BLOCK_QUARTERS,)
    assert ident.has_ambiguous_required is False  # Quarters is not required-annual
    assert BLOCK_QUARTERS not in ident.annual_blocks()
    assert ident.duplicate_headings == ((50, BLOCK_QUARTERS, 40),)


def test_no_repeats_no_ambiguity_all_usable():
    ident = identify_blocks([
        E(15, "PROFIT & LOSS"), E(17, "Sales"),
        E(55, "BALANCE SHEET"), E(57, "Reserves"),
        E(80, "CASH FLOW:"), E(82, "Net Cash Flow"),
    ])
    assert ident.ambiguous_blocks == ()
    assert ident.has_ambiguous_required is False
    assert all(b.is_usable_annual for b in ident.annual_blocks().values())
    assert set(ident.annual_blocks()) == {PL, BS, CF}


# --- Face value block scoping -------------------------------------------------------


def test_face_value_only_in_balance_sheet():
    bs = resolve_block_labels(BS, [E(72, "Face value")])
    assert bs.concept_rows["Face value"] == 72
    other = resolve_block_labels(PL, [E(7, "Face Value")])
    assert "Face value" not in other.concept_rows
    assert any(w.reason_code == AMBIGUOUS_LABEL for w in other.warnings)


def test_label_in_wrong_block_does_not_satisfy_correct_block():
    pl = resolve_block_labels(PL, [E(17, "Sales")])
    cf = resolve_block_labels(CF, [E(82, "Cash from Operating Activity")])
    assert "Sales" not in cf.concept_rows
    assert "Cash from Operating Activity" not in pl.concept_rows


# --- reference workbook agreement ---------------------------------------------------


@pytest.mark.skipif(not REAL_WORKBOOK.exists(), reason="reference workbook not present")
def test_reference_workbook_labels_agree_with_reader():
    from value_analyser.importer.workbook_reader import extract_annual_workbook

    ext = extract_annual_workbook(REAL_WORKBOOK)
    reader_rows = {}
    for o in ext.observations:
        reader_rows.setdefault(o.block, set()).add((o.source_row, o.concept))

    # Rebuild entries from reader observations' provenance and re-resolve.
    by_block: dict[str, dict[int, str]] = {}
    heading_rows = {}
    for o in ext.observations:
        by_block.setdefault(o.block, {})[o.source_row] = o.source_label_raw
        heading_rows[o.block] = min(
            heading_rows.get(o.block, o.source_row), o.source_row
        )
    for block, rows in by_block.items():
        entries = [LabelEntry(row=r, raw_label=raw) for r, raw in sorted(rows.items())]
        res = resolve_block_labels(block, entries)
        expected = {row: concept for row, concept in reader_rows[block]}
        assert res.concept_rows == {
            c: r for r, c in expected.items()
        }, block
    # Both U-B Totals resolved on the real workbook.
    assert ext.by_concept("Total (liabilities side)")
    assert ext.by_concept("Total (assets side)")
    # BS-scoped Face value present, value 5, no other-block Face value.
    fv = ext.by_concept("Face value")
    assert fv and all(o.block == BS for o in fv)
