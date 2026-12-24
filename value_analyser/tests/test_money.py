"""Focused tests for value_analyser.core.money (Task 1).

Covers parsing exactness, float/bool/None rejection, HALF_UP display
rounding, and exact (unrounded) averaging per MD-VALUE v1.2 §10.4/PDA-4.
No workbook or database fixtures — pure helper tests only.
"""

from decimal import Decimal

import pytest

from value_analyser.core.money import (
    LEVERAGE_PLACES,
    MONEY_PLACES,
    PERCENT_PLACES,
    RATIO_PLACES,
    display_round,
    exact_average,
    parse_decimal,
)


# --- parse_decimal: exactness -------------------------------------------------


def test_parse_preserves_trailing_zero_precision():
    value = parse_decimal("4550.50")
    assert value == Decimal("4550.50")
    # Precision as written is preserved (exponent -2), not normalized away.
    assert value.as_tuple().exponent == -2


def test_exact_subtraction_4550_50_minus_836_59():
    # Dictionary FY2022 proof: OpProfit 4550.50 - Depreciation 836.59 = EBIT 3713.91.
    assert parse_decimal("4550.50") - parse_decimal("836.59") == Decimal("3713.91")


@pytest.mark.parametrize(
    "raw,expected_exponent",
    [("1.23456789", -8), ("0.001", -3), ("123456789012345678.91", -2), ("-42.5", -1)],
)
def test_parse_preserves_additional_decimal_places(raw, expected_exponent):
    assert parse_decimal(raw).as_tuple().exponent == expected_exponent


def test_parse_decimal_passthrough():
    assert parse_decimal(Decimal("3.140")) == Decimal("3.140")


def test_large_financial_numbers_without_precision_loss():
    big = parse_decimal("1932928884")  # share-count magnitude (integer string)
    assert big == Decimal("1932928884")
    capital = parse_decimal("966.46") * Decimal("10000000")  # ₹cr -> ₹ (V5 scale)
    assert capital == Decimal("9664600000")
    # 20 significant digits survive intact — a float would lose the tail.
    huge = parse_decimal("12345678901234567890.12")
    assert huge + Decimal("0.01") == Decimal("12345678901234567890.13")


@pytest.mark.parametrize("raw", ["-0", "-0.0", "-0.00"])
def test_negative_zero_normalized(raw):
    value = parse_decimal(raw)
    assert value == Decimal("0")
    assert str(value) == "0"  # never "-0" / "-0.00"


# --- parse_decimal: rejection ---------------------------------------------------


@pytest.mark.parametrize(
    "raw", ["", "   ", "abc", "12a3", "1,234.56", "NaN", "Infinity", "-inf"]
)
def test_parse_rejects_invalid_strings(raw):
    with pytest.raises(ValueError):
        parse_decimal(raw)


def test_parse_rejects_none():
    with pytest.raises(TypeError):
        parse_decimal(None)


@pytest.mark.parametrize("raw", [1.5, 0.0, -2.75])
def test_parse_rejects_float(raw):
    with pytest.raises(TypeError):
        parse_decimal(raw)


@pytest.mark.parametrize("raw", [True, False])
def test_parse_rejects_bool(raw):
    with pytest.raises(TypeError):
        parse_decimal(raw)


def test_parse_rejects_int():
    # Integers carry no source scale; callers must pass the string form.
    with pytest.raises(TypeError):
        parse_decimal(100)


# --- display_round --------------------------------------------------------------


@pytest.mark.parametrize(
    "raw,places,expected",
    [
        ("1.235", 2, "1.24"),  # HALF_UP (17)
        ("1.225", 2, "1.23"),  # HALF_UP (banker's round() would give 1.22)
        ("1.234", 2, "1.23"),
        ("-1.235", 2, "-1.24"),  # HALF_UP negative: away from zero
        ("-1.225", 2, "-1.23"),
        ("-1.224", 2, "-1.22"),
        ("8.814958", 2, "8.81"),  # FY2018 ROCE display (dictionary §14.3 erratum)
        ("58.719443", 2, "58.72"),
        ("0.588052", 3, "0.588"),
        ("0.002737", 4, "0.0027"),
        ("2.5", 0, "3"),
        ("-2.5", 0, "-3"),
    ],
)
def test_display_round_half_up(raw, places, expected):
    assert display_round(Decimal(raw), places) == Decimal(expected)


def test_display_round_fy2018_roce_value():
    # Approved test value from dictionary §14.3/§15.2 T-PDA4-2 (no ROCE
    # calculation is performed in Task 1 — display helper only).
    assert display_round(Decimal("8.814958"), PERCENT_PLACES) == Decimal("8.81")


def test_display_round_does_not_modify_input():
    value = Decimal("1.235")
    display_round(value, 2)
    assert value == Decimal("1.235")


@pytest.mark.parametrize("places", [-1, -10])
def test_display_round_rejects_negative_places(places):
    with pytest.raises(ValueError):
        display_round(Decimal("1.5"), places)


@pytest.mark.parametrize("places", [2.0, 1.5, True, False, "2", None])
def test_display_round_rejects_non_int_places(places):
    with pytest.raises(TypeError):
        display_round(Decimal("1.5"), places)


@pytest.mark.parametrize("value", [1.5, 2, True, "1.5", None])
def test_display_round_rejects_non_decimal_value(value):
    with pytest.raises(TypeError):
        display_round(value, 2)


# --- exact_average ---------------------------------------------------------------


def test_exact_average_required_value():
    assert exact_average(Decimal("8.81"), Decimal("8.82")) == Decimal("8.815")


def test_exact_average_retains_display_exceeding_precision():
    # PDA-4: FY2022 AvgCE exact = 11679.275 (3dp), display form 11679.28 (2dp).
    avg = exact_average(Decimal("11679.27"), Decimal("11679.28"))
    assert avg == Decimal("11679.275")
    assert display_round(avg, MONEY_PLACES) == Decimal("11679.28")


@pytest.mark.parametrize(
    "a,b",
    [(1.5, Decimal("2")), (Decimal("2"), 2.5), (2, Decimal("2")), (Decimal("2"), "2")],
)
def test_exact_average_rejects_non_decimal(a, b):
    with pytest.raises(TypeError):
        exact_average(a, b)


def test_exact_average_rejects_bool_and_none():
    with pytest.raises(TypeError):
        exact_average(True, Decimal("2"))
    with pytest.raises(TypeError):
        exact_average(Decimal("2"), None)


# --- constants -------------------------------------------------------------------


def test_display_precision_constants_match_dictionary_examples():
    assert PERCENT_PLACES == 2
    assert RATIO_PLACES == 3
    assert LEVERAGE_PLACES == 4
    assert MONEY_PLACES == 2
