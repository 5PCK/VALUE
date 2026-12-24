"""C1 tests: PDA-18 exact arithmetic helpers (metrics/_exact.py)."""

from decimal import Decimal, getcontext
from fractions import Fraction

import pytest

from value_analyser.metrics._exact import (
    _display_from_fraction,
    _division_to_stored_decimal,
    _fraction_from_decimal,
    _pinned_context,
)
from value_analyser.metrics.results import MetricComputationError


# --------------------------------------------------------------------------
# _display_from_fraction: exact negative-zero-safe display (PDA-18)
# --------------------------------------------------------------------------


def test_display_from_fraction_negative_zero_is_positive():
    result = _display_from_fraction(Fraction(-1, 1000), 2)
    assert result == Decimal("0.00")
    assert result.as_tuple().sign == 0  # never -0.00


def test_display_from_fraction_half_away_from_zero_on_magnitude():
    assert _display_from_fraction(Fraction(1, 8), 2) == Decimal("0.13")   # 0.125 -> 0.13
    assert _display_from_fraction(Fraction(-1, 8), 2) == Decimal("-0.13")  # -0.125 -> -0.13
    assert _display_from_fraction(Fraction(1, 40), 2) == Decimal("0.03")  # 0.025 -> 0.03


def test_display_from_fraction_exact_cases():
    assert _display_from_fraction(Fraction(0), 2) == Decimal("0.00")
    assert _display_from_fraction(Fraction(58719443, 1000000), 2) == Decimal("58.72")
    assert _display_from_fraction(Fraction(-26327470, 1000000), 2) == Decimal("-26.33")
    assert _display_from_fraction(Fraction(5, 2), 0) == Decimal("3")  # places=0 accepted


def test_display_from_fraction_places_contract():
    for bad in (True, False, 2.0, "2", None):
        with pytest.raises(TypeError):
            _display_from_fraction(Fraction(1, 2), bad)
    with pytest.raises(ValueError):
        _display_from_fraction(Fraction(1, 2), -1)


def test_display_from_fraction_rejects_non_fraction():
    with pytest.raises(TypeError):
        _display_from_fraction(Decimal("0.5"), 2)  # no coercion of numeric-looking values


def test_display_from_fraction_huge_magnitude_beyond_int_str_limit():
    # D-1 regression: scaled magnitude has 4503 digits, beyond Python's
    # 4300-digit int-to-string limit; digits are extracted arithmetically.
    result = _display_from_fraction(Fraction(10**4500, 1), 2)
    sign, digits, exponent = result.as_tuple()
    assert sign == 0
    assert exponent == -2
    assert digits == (1,) + (0,) * 4502


def test_display_from_fraction_negative_tiny_places_zero_is_positive_zero():
    result = _display_from_fraction(Fraction(-1, 3), 0)
    assert result == Decimal("0")
    assert result.as_tuple().sign == 0


def test_pinned_context_trap_configuration():
    from decimal import (
        Clamped,
        DivisionByZero,
        FloatOperation,
        Inexact,
        InvalidOperation,
        Overflow,
        Rounded,
        Subnormal,
        Underflow,
    )

    ctx = _pinned_context()
    assert ctx.traps[InvalidOperation] is True
    assert ctx.traps[DivisionByZero] is True
    assert ctx.traps[Overflow] is True
    assert ctx.traps[FloatOperation] is True
    assert ctx.traps[Underflow] is False
    assert ctx.traps[Subnormal] is False
    assert ctx.traps[Clamped] is False
    assert ctx.traps[Inexact] is False
    assert ctx.traps[Rounded] is False
    assert not any(ctx.flags.values())  # flags cleared on a fresh context


def test_division_extreme_but_valid_large_quotient():
    result = _division_to_stored_decimal(Fraction(10**60, 7))
    assert result.is_finite()
    # 10^60/7 = 142857... repeating; prec-50 keeps 50 significant digits.
    assert len(result.as_tuple().digits) == 50


# --------------------------------------------------------------------------
# _division_to_stored_decimal: precision-50 pinned context (PDA-18)
# --------------------------------------------------------------------------


def test_division_stored_decimal_precision50_pinned():
    # 1/3 to prec-50: 50 threes after the decimal point.
    result = _division_to_stored_decimal(Fraction(1, 3))
    assert result == Decimal("0." + "3" * 50)
    assert result.as_tuple().exponent == -50


def test_division_ambient_context_ignored_and_not_mutated():
    from decimal import ROUND_UP, Inexact, InvalidOperation, setcontext

    saved = getcontext().copy()
    try:
        ambient = getcontext()
        ambient.prec = 6
        ambient.rounding = ROUND_UP
        ambient.Emin = -99
        ambient.Emax = 99
        ambient.traps[InvalidOperation] = False
        ambient.flags[Inexact] = True

        def fingerprint(ctx):
            return (
                ctx.prec, ctx.rounding, ctx.Emin, ctx.Emax,
                ctx.capitals, ctx.clamp,
                dict(ctx.traps), dict(ctx.flags),
            )

        before = fingerprint(ambient)
        result = _division_to_stored_decimal(Fraction(2, 3))
        _pinned_context()
        after = fingerprint(getcontext())
        assert after == before  # the ambient context itself is untouched
        assert result == Decimal("0." + "6" * 49 + "7")  # pinned prec-50 result
    finally:
        setcontext(saved)


def test_division_inexact_rounded_permitted():
    # Repeating division sets Inexact/Rounded inside the context; must not raise.
    assert _division_to_stored_decimal(Fraction(1, 7)) == Decimal("0." + "142857" * 8 + "14")


def test_division_underflow_raises_metric_computation_error():
    # 10^-999999-adjacent quotient underflows the pinned Emin range.
    tiny = Fraction(1, 10 ** 60) / Fraction(10 ** 999940, 1)
    with pytest.raises(MetricComputationError):
        _division_to_stored_decimal(tiny)


def test_division_non_finite_guard_and_type_contract():
    with pytest.raises(TypeError):
        _division_to_stored_decimal(Decimal("0.5"))  # Fraction required, no coercion
    ctx = _pinned_context()
    assert ctx.prec == 50 and ctx.capitals == 1 and ctx.clamp == 0
    assert ctx.Emin == -999999 and ctx.Emax == 999999


# --------------------------------------------------------------------------
# _fraction_from_decimal: Task 1 type convention
# --------------------------------------------------------------------------


def test_fraction_from_decimal_exact():
    assert _fraction_from_decimal(Decimal("-12.340")) == Fraction(-1234, 100)
    assert _fraction_from_decimal(Decimal("0")) == Fraction(0)


def test_fraction_from_decimal_type_contract():
    for bad in (True, 1, 1.5, "1.5", None):
        with pytest.raises(TypeError):
            _fraction_from_decimal(bad)
    with pytest.raises(ValueError):
        _fraction_from_decimal(Decimal("NaN"))
    with pytest.raises(ValueError):
        _fraction_from_decimal(Decimal("Infinity"))
