"""Focused tests for the annual workbook reader (Task 2).

Synthetic fixtures are minimal XLSX packages built as raw ZIP/XML
(the same representation the reader consumes), so cell states,
formula/cache shapes and <v> text are controlled exactly. The real
reference workbook test compares against data/extracted CSV values.
"""

import csv
import zipfile
from datetime import date
from decimal import Decimal
from pathlib import Path
from xml.sax.saxutils import escape

import pytest

from value_analyser.importer.workbook_reader import (
    AMBIGUOUS_LABEL,
    DUPLICATE_LABEL,
    NON_NUMERIC_VALUE,
    extract_annual_workbook,
    normalize_label,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
REAL_WORKBOOK = REPO_ROOT / "uploads" / "Natl. Aluminium.xlsx"
ANNUAL_CSV = REPO_ROOT / "data" / "extracted" / "NATIONAL_ALUMINIUM_annual.csv"

EPOCH = date(1899, 12, 30)


def serial(d: date) -> int:
    return (d - EPOCH).days


def _label_cell(ref: str, text: str) -> str:
    return f'<c r="{ref}" t="inlineStr"><is><t>{escape(text)}</t></is></c>'


def _num_cell(ref: str, raw: str) -> str:
    return f'<c r="{ref}"><v>{escape(raw)}</v></c>'


def _row_xml(row: int, cells: list[str]) -> str:
    return f'<row r="{row}">{"".join(cells)}</row>'


def report_date_row(row: int, dates: list[date], start_col: int = 1) -> str:
    # start_col is 0-based offset from column B (start_col=1 -> column B)
    cells = [_label_cell(f"A{row}", "Report Date")]
    for i, d in enumerate(dates):
        col = chr(ord("A") + start_col + i)
        cells.append(_num_cell(f"{col}{row}", f"{serial(d)}.0"))
    return _row_xml(row, cells)


def make_xlsx(path: Path, sheet_rows_xml: str, sheet_name: str = "Data Sheet") -> Path:
    sheet_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f"<sheetData>{sheet_rows_xml}</sheetData></worksheet>"
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<sheets><sheet name="{escape(sheet_name)}" sheetId="1" r:id="rId1"/></sheets>'
        "</workbook>"
    )
    rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        'Target="worksheets/sheet1.xml"/></Relationships>'
    )
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", rels_xml)
        zf.writestr("xl/worksheets/sheet1.xml", sheet_xml)
    return path


def annual_rows(
    dates=(date(2017, 3, 31), date(2018, 3, 31)),
    pl_extra: str = "",
    bs_extra: str = "",
    cf_extra: str = "",
    bs_dates=None,
    cf_dates=None,
    pl_heading: str = "PROFIT & LOSS",
    include_bs: bool = True,
    include_cf: bool = True,
    quarters_block: str = "",
) -> str:
    """Minimal valid annual workbook rows; extras are raw row XML."""
    n = len(dates)
    cols = [chr(ord("B") + i) for i in range(n)]
    rows = []
    rows.append(_row_xml(1, [_label_cell("A1", pl_heading)]))
    rows.append(report_date_row(2, list(dates)))
    rows.append(
        _row_xml(
            3,
            [_label_cell("A3", "Sales")]
            + [_num_cell(f"{c}3", str(100 + i)) for i, c in enumerate(cols)],
        )
    )
    if pl_extra:
        rows.append(pl_extra)
    if quarters_block:
        rows.append(quarters_block)
    if include_bs:
        r = 10
        rows.append(_row_xml(r, [_label_cell(f"A{r}", "BALANCE SHEET")]))
        rows.append(report_date_row(r + 1, list(bs_dates or dates)))
        rows.append(
            _row_xml(
                r + 2,
                [_label_cell(f"A{r+2}", "Other Liabilities")]
                + [_num_cell(f"{c}{r+2}", "10") for c in cols],
            )
        )
        rows.append(
            _row_xml(
                r + 3,
                [_label_cell(f"A{r+3}", "Total")]
                + [_num_cell(f"{c}{r+3}", "110") for c in cols],
            )
        )
        rows.append(
            _row_xml(
                r + 4,
                [_label_cell(f"A{r+4}", "Other Assets")]
                + [_num_cell(f"{c}{r+4}", "20") for c in cols],
            )
        )
        rows.append(
            _row_xml(
                r + 5,
                [_label_cell(f"A{r+5}", "Total")]
                + [_num_cell(f"{c}{r+5}", "110") for c in cols],
            )
        )
        if bs_extra:
            rows.append(bs_extra)
    if include_cf:
        r = 30
        rows.append(_row_xml(r, [_label_cell(f"A{r}", "CASH FLOW:")]))
        rows.append(report_date_row(r + 1, list(cf_dates or dates)))
        rows.append(
            _row_xml(
                r + 2,
                [_label_cell(f"A{r+2}", "Cash from Operating Activity")]
                + [_num_cell(f"{c}{r+2}", "7") for c in cols],
            )
        )
        if cf_extra:
            rows.append(cf_extra)
    return "".join(rows)


def write(tmp_path: Path, rows: str, sheet_name: str = "Data Sheet") -> Path:
    return make_xlsx(tmp_path / "book.xlsx", rows, sheet_name=sheet_name)


# --- valid workbook ------------------------------------------------------------


def test_valid_synthetic_workbook(tmp_path):
    ext = extract_annual_workbook(write(tmp_path, annual_rows()))
    assert ext.periods == (date(2017, 3, 31), date(2018, 3, 31))
    assert all(o.period_concept == "annual" for o in ext.observations)
    sales = ext.by_concept("Sales")
    assert [o.value for o in sales] == [Decimal("100"), Decimal("101")]
    assert sales[0].source_sheet == "Data Sheet"
    assert sales[0].source_coordinate == "B3"
    assert sales[0].source_label_raw == "Sales"
    assert sales[0].block == "profit & loss"
    # Both Total aliases resolved (U-B).
    liab = ext.by_concept("Total (liabilities side)")
    assets = ext.by_concept("Total (assets side)")
    assert liab and all(o.value == Decimal("110") for o in liab)
    assert assets and all(o.value == Decimal("110") for o in assets)


def test_quarters_block_skipped(tmp_path):
    quarters = "".join(
        [
            _row_xml(5, [_label_cell("A5", "Quarters")]),
            report_date_row(6, [date(2026, 9, 30)]),
            _row_xml(7, [_label_cell("A7", "Sales"), _num_cell("B7", "9999")]),
        ]
    )
    ext = extract_annual_workbook(write(tmp_path, annual_rows(quarters_block=quarters)))
    assert [o.value for o in ext.by_concept("Sales")] == [Decimal("100"), Decimal("101")]
    assert all(o.period_end in ext.periods for o in ext.observations)


# --- structure errors -----------------------------------------------------------


def test_missing_data_sheet(tmp_path):
    path = write(tmp_path, annual_rows(), sheet_name="Profit & Loss")
    with pytest.raises(Exception) as excinfo:
        extract_annual_workbook(path)
    assert getattr(excinfo.value, "code", None) == "WORKSHEET_NOT_FOUND"


@pytest.mark.parametrize(
    "rows,code",
    [
        (annual_rows(include_bs=False), "HEADING_NOT_FOUND"),
        (annual_rows(include_cf=False), "HEADING_NOT_FOUND"),
        (annual_rows(pl_heading="Profit and Loss"), "HEADING_NOT_FOUND"),
    ],
)
def test_missing_or_renamed_heading(tmp_path, rows, code):
    with pytest.raises(Exception) as excinfo:
        extract_annual_workbook(write(tmp_path, rows))
    assert getattr(excinfo.value, "code", None) == code


def test_cf_heading_alias_without_colon(tmp_path):
    rows = annual_rows().replace("CASH FLOW:", "Cash Flow")
    ext = extract_annual_workbook(write(tmp_path, rows))
    assert ext.by_concept("Cash from Operating Activity")


def test_period_alignment_mismatch_rejected(tmp_path):
    rows = annual_rows(bs_dates=[date(2017, 3, 31), date(2019, 3, 31)])
    with pytest.raises(Exception) as excinfo:
        extract_annual_workbook(write(tmp_path, rows))
    assert excinfo.value.code == "PERIOD_STRUCTURE_MISMATCH"


@pytest.mark.parametrize(
    "dates,code",
    [
        ((date(2017, 3, 31), date(2017, 9, 30)), "UNSUPPORTED_YEAR_END"),
        ((date(2017, 3, 31), date(2019, 3, 31)), "PERIOD_STRUCTURE_MISMATCH"),  # gap
        ((date(2017, 3, 31), date(2017, 3, 31)), "PERIOD_STRUCTURE_MISMATCH"),  # dup
        ((date(2018, 3, 31), date(2017, 3, 31)), "PERIOD_STRUCTURE_MISMATCH"),  # order
        ((date(2020, 6, 30), date(2021, 3, 31)), "UNSUPPORTED_YEAR_END"),
    ],
)
def test_period_validation(tmp_path, dates, code):
    with pytest.raises(Exception) as excinfo:
        extract_annual_workbook(write(tmp_path, annual_rows(dates=dates)))
    assert excinfo.value.code == code


# --- label normalisation ---------------------------------------------------------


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
    ],
)
def test_normalize_label(raw, expected):
    assert normalize_label(raw) == expected


def test_punctuation_is_significant():
    assert normalize_label("Total (liabilities side)") != normalize_label("Total")
    assert normalize_label("Cash from Operating Activity") != normalize_label(
        "Cash from Operating Activity."
    )


def test_duplicate_normalized_labels_neither_used(tmp_path):
    dup = _row_xml(4, [_label_cell("A4", "  SALES "), _num_cell("B4", "42"), _num_cell("C4", "43")])
    ext = extract_annual_workbook(write(tmp_path, annual_rows(pl_extra=dup)))
    assert ext.by_concept("Sales") == ()
    assert any(
        w.reason_code == DUPLICATE_LABEL and w.block == "profit & loss"
        for w in ext.warnings
    )


def test_ambiguous_bare_total_in_pl(tmp_path):
    bare = _row_xml(4, [_label_cell("A4", "Total"), _num_cell("B4", "1"), _num_cell("C4", "2")])
    ext = extract_annual_workbook(write(tmp_path, annual_rows(pl_extra=bare)))
    assert ext.by_concept("Total") == ()
    assert any(w.reason_code == AMBIGUOUS_LABEL for w in ext.warnings)


def test_incorrect_total_predecessor_order(tmp_path):
    # Remove Other Liabilities row: U-B order cannot be established.
    rows = annual_rows().replace("Other Liabilities", "Something Else")
    ext = extract_annual_workbook(write(tmp_path, rows))
    assert ext.by_concept("Total (liabilities side)") == ()
    assert ext.by_concept("Total (assets side)") == ()
    assert any(w.reason_code == AMBIGUOUS_LABEL for w in ext.warnings)


def test_swapped_total_predecessors(tmp_path):
    rows = annual_rows().replace("Other Liabilities", "TEMP").replace(
        "Other Assets", "Other Liabilities"
    ).replace("TEMP", "Other Assets")
    ext = extract_annual_workbook(write(tmp_path, rows))
    assert ext.by_concept("Total (liabilities side)") == ()
    assert any(w.reason_code == AMBIGUOUS_LABEL for w in ext.warnings)


# --- five cell states -------------------------------------------------------------


def _cell_states_rows() -> str:
    rows = [
        _row_xml(1, [_label_cell("A1", "PROFIT & LOSS")]),
        report_date_row(2, [date(2017, 3, 31), date(2018, 3, 31)]),
        # Row 3 Sales: col B valid numeric with trailing-zero text,
        # col C absent (blank).
        _row_xml(3, [_label_cell("A3", "Sales"), '<c r="B3"><v>146.60</v></c>']),
        # Row 4: formula with numeric cache (cached 42; formula would be 200).
        _row_xml(
            4,
            [_label_cell("A4", "FormulaNumeric"), '<c r="B4"><f>B3*2</f><v>42</v></c>', '<c r="C4"><v>7</v></c>'],
        ),
        # Row 5: formula with NO cache in col B; numeric in col C.
        _row_xml(
            5,
            [_label_cell("A5", "FormulaNoCache"), '<c r="B5"><f>SUM(B3:B4)</f></c>', '<c r="C5"><v>7</v></c>'],
        ),
        # Row 6: stored text in col B; stored numeric-looking text in col C.
        _row_xml(
            6,
            [
                _label_cell("A6", "StoredText"),
                '<c r="B6" t="inlineStr"><is><t>N/A</t></is></c>',
                '<c r="C6" t="str"><v>123</v></c>',
            ],
        ),
        # Row 7: formula with nonnumeric (text) cache.
        _row_xml(
            7,
            [
                _label_cell("A7", "FormulaTextCache"),
                '<c r="B7" t="str"><f>TEXT(B3,"0")</f><v>oops</v></c>',
                '<c r="C7"><v>9</v></c>',
            ],
        ),
        # Row 8: boolean stored.
        _row_xml(
            8,
            [_label_cell("A8", "BoolRow"), '<c r="B8" t="b"><v>1</v></c>', '<c r="C8"><v>9</v></c>'],
        ),
        # Row 9: error stored.
        _row_xml(
            9,
            [_label_cell("A9", "ErrorRow"), '<c r="B9" t="e"><v>#DIV/0!</v></c>', '<c r="C9"><v>9</v></c>'],
        ),
        _row_xml(10, [_label_cell("A10", "BALANCE SHEET")]),
        report_date_row(11, [date(2017, 3, 31), date(2018, 3, 31)]),
        _row_xml(30, [_label_cell("A30", "CASH FLOW:")]),
        report_date_row(31, [date(2017, 3, 31), date(2018, 3, 31)]),
    ]
    return "".join(rows)


@pytest.fixture(scope="module")
def states_ext(tmp_path_factory):
    d = tmp_path_factory.mktemp("states")
    return extract_annual_workbook(make_xlsx(d / "states.xlsx", _cell_states_rows()))


def test_state5_valid_numeric_preserves_raw_v_text(states_ext):
    obs = states_ext.get("Sales", date(2017, 3, 31))
    assert obs.value == Decimal("146.60")
    assert obs.value.as_tuple().exponent == -2
    assert obs.raw_source_value == "146.60"  # raw <v> text, trailing zero kept
    assert obs.raw_cell_type == "numeric"
    assert obs.source_formula is None
    assert obs.reason_code is None


def test_state1_blank_is_missing_not_zero(states_ext):
    obs = states_ext.get("Sales", date(2018, 3, 31))
    assert obs.value is None and not obs.is_type_error and obs.is_missing
    assert obs.raw_source_value is None
    assert obs.raw_cell_type == "blank"
    assert obs.reason_code is None


def test_state5_formula_numeric_cache_not_evaluated(states_ext):
    obs = states_ext.get("FormulaNumeric", date(2017, 3, 31))
    assert obs.value == Decimal("42")  # cached <v>, NOT B3*2 evaluated
    assert obs.raw_source_value == "42"
    assert obs.source_formula == "B3*2"
    assert obs.raw_cell_type == "formula-numeric-cache"
    assert obs.reason_code is None


def test_state2_formula_no_cache(states_ext):
    obs = states_ext.get("FormulaNoCache", date(2017, 3, 31))
    assert obs.value is None and obs.is_missing and not obs.is_type_error
    assert obs.raw_source_value is None
    assert obs.source_formula == "SUM(B3:B4)"
    assert obs.raw_cell_type == "formula-no-cache"
    assert obs.reason_code == "FORMULA_WITHOUT_CACHED_VALUE"
    assert any(
        w.reason_code == "FORMULA_WITHOUT_CACHED_VALUE" and w.concept == "FormulaNoCache"
        for w in states_ext.warnings
    )


def test_state3_stored_nonnumeric_distinct_from_missing(states_ext):
    obs = states_ext.get("StoredText", date(2017, 3, 31))
    assert obs.value is None and obs.is_type_error
    assert obs.raw_source_value == "N/A"
    assert obs.raw_cell_type == "text"
    assert obs.reason_code == NON_NUMERIC_VALUE
    assert obs.source_formula is None
    # Numeric-looking stored text is still nonnumeric.
    obs2 = states_ext.get("StoredText", date(2018, 3, 31))
    assert obs2.is_type_error and obs2.raw_source_value == "123"
    # Boolean and error constants likewise.
    assert states_ext.get("BoolRow", date(2017, 3, 31)).raw_cell_type == "boolean"
    assert states_ext.get("BoolRow", date(2017, 3, 31)).is_type_error
    assert states_ext.get("ErrorRow", date(2017, 3, 31)).raw_cell_type == "error"
    assert any(w.reason_code == NON_NUMERIC_VALUE for w in states_ext.warnings)


def test_state4_formula_nonnumeric_cache(states_ext):
    obs = states_ext.get("FormulaTextCache", date(2017, 3, 31))
    assert obs.value is None and obs.is_type_error
    assert obs.raw_source_value == "oops"
    assert obs.source_formula == 'TEXT(B3,"0")'
    assert obs.raw_cell_type == "formula-nonnumeric-cache"
    assert obs.reason_code == NON_NUMERIC_VALUE


def test_real_zero_is_valid_numeric(tmp_path):
    zero_row = _row_xml(4, [_label_cell("A4", "ZeroRow"), '<c r="B4"><v>0.0</v></c>', '<c r="C4"><v>-0</v></c>'])
    ext = extract_annual_workbook(write(tmp_path, annual_rows(pl_extra=zero_row)))
    b = ext.get("ZeroRow", date(2017, 3, 31))
    c = ext.get("ZeroRow", date(2018, 3, 31))
    assert b.value == Decimal("0") and b.raw_source_value == "0.0"
    assert c.value == Decimal("0") and str(c.value) == "0"  # -0 normalized


# --- PDA-5C duplicate key ----------------------------------------------------------


def test_duplicate_record_key_rejected(tmp_path):
    # Same concept "Sales" in two blocks -> same (period, concept, annual) key.
    bs_sales = _row_xml(20, [_label_cell("A20", "Sales"), _num_cell("B20", "555"), _num_cell("C20", "556")])
    with pytest.raises(Exception) as excinfo:
        extract_annual_workbook(write(tmp_path, annual_rows(bs_extra=bs_sales)))
    assert excinfo.value.code == "DUPLICATE_RECORD"
    dups = excinfo.value.duplicates
    assert dups and dups[0].concept == "Sales"
    assert "B20" in str(excinfo.value) or "B3" in str(excinfo.value)


# --- real reference workbook ---------------------------------------------------------


@pytest.mark.skipif(not REAL_WORKBOOK.exists(), reason="reference workbook not present")
def test_real_workbook_matches_extracted_csv():
    ext = extract_annual_workbook(REAL_WORKBOOK)
    assert ext.workbook_sha256 == (
        "2691ce5ccc4c7d0885a388c78c6d9e623dda8cf96760512933c7b748ea538922"
    )
    assert ext.periods == tuple(date(y, 3, 31) for y in range(2017, 2027))
    assert set(ext.periods) <= {o.period_end for o in ext.observations}
    # Quarters skipped: no observation carries quarterly period-ends.
    assert all(o.period_end.month == 3 and o.period_end.day == 31 for o in ext.observations)

    with ANNUAL_CSV.open(newline="") as fh:
        csv_rows = {r[0]: r[1:] for r in csv.reader(fh) if r}
    # Every CSV concept row inside the three annual blocks must match
    # exactly. (The CSV also carries post-CF rows such as Price and
    # Adjusted Equity Shares, which the Phase 3a reader does not treat
    # as annual-block concepts beyond what lies in P&L/BS/CF blocks;
    # concepts extracted there are still compared when present.)
    checked = 0
    for concept, values in csv_rows.items():
        if concept == "Report Date":
            continue
        if concept == "Price":
            continue  # not an annual-block financial concept in Phase 3a
        obs_by_period = {o.period_end: o for o in ext.by_concept(concept)}
        assert obs_by_period, f"concept {concept!r} missing from extraction"
        for period, raw in zip(ext.periods, values):
            obs = obs_by_period[period]
            assert obs.value == Decimal(raw), (concept, period, obs.value, raw)
            checked += 1
    assert checked > 200
    # Spot checks pinned by the frozen dictionary.
    assert ext.get("Sales", date(2022, 3, 31)).value == Decimal("14214.58")
    assert ext.get("Other Income", date(2022, 3, 31)).value == Decimal("264.09")
    assert ext.get("Cash from Operating Activity", date(2026, 3, 31)).value == Decimal("6437.97")
    # Scope-restricted BS Face value (not the META block one).
    fv = ext.by_concept("Face value")
    assert fv and all(o.value == Decimal("5") for o in fv)
    assert all(o.block == "balance sheet" for o in fv)
    # Both Totals alias-resolved.
    assert ext.get("Total (liabilities side)", date(2017, 3, 31)).value == Decimal("14501.65")
    assert ext.get("Total (assets side)", date(2017, 3, 31)).value == Decimal("14501.65")
