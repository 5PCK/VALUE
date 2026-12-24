"""Exact arithmetic helpers for VALUE Task 6 metrics (PDA-18, R-3).

Non-CAGR divisions are computed as exact ``Fraction``\\ s from stored
Decimals; the stored unrounded Decimal is a documented precision-50
approximation produced in a fresh pinned context (never derived from
the ambient context). Display rounding for rational results is
computed exactly from the preserved Fraction by integer-only
magnitude arithmetic — no context-sensitive operation is involved.

The pinned context here is the single factory reused by the C2 CAGR
root computation (R-3 extends this discipline to the root; that
algorithm itself lands in C2, not here).
"""

from __future__ import annotations

from decimal import (
    Clamped,
    Context,
    Decimal,
    DivisionByZero,
    FloatOperation,
    Inexact,
    InvalidOperation,
    Overflow,
    Rounded,
    Subnormal,
    Underflow,
)
from decimal import localcontext
from fractions import Fraction

from value_analyser.metrics.results import MetricComputationError

__all__ = [
    "_display_from_fraction",
    "_division_to_stored_decimal",
    "_fraction_from_decimal",
    "_pinned_context",
]

_TRAPPED = (InvalidOperation, DivisionByZero, Overflow, FloatOperation)


def _pinned_context() -> Context:
    """Fresh PDA-18 pinned context, flags cleared.

    prec=50, ROUND_HALF_EVEN, Emin=-999999, Emax=999999, capitals=1,
    clamp=0; traps InvalidOperation/DivisionByZero/Overflow/
    FloatOperation; Underflow/Subnormal/Clamped untrapped but
    flag-inspected by callers (see ``_division_to_stored_decimal``).
    """
    ctx = Context(
        prec=50,
        rounding="ROUND_HALF_EVEN",
        Emin=-999999,
        Emax=999999,
        capitals=1,
        clamp=0,
    )
    for signal in _TRAPPED:
        ctx.traps[signal] = True
    for signal in (Underflow, Subnormal, Clamped):
        ctx.traps[signal] = False
    ctx.clear_flags()
    return ctx


def _fraction_from_decimal(value: object) -> Fraction:
    """Exact Fraction from a finite Decimal (Task 1 type convention)."""
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError(
            f"_fraction_from_decimal: value must be Decimal, got {type(value).__name__}"
        )
    if not value.is_finite():
        raise ValueError(f"_fraction_from_decimal: value must be finite, got {value!r}")
    return Fraction(value)


def _division_to_stored_decimal(value: Fraction) -> Decimal:
    """Documented precision-50 stored Decimal for an exact Fraction.

    ``Inexact``/``Rounded`` are expected on repeating divisions,
    are inspected inside the local context, and are discarded with
    it. ``Underflow``/``Subnormal``/``Clamped`` flags, any trapped
    signal, or any non-finite result raises ``MetricComputationError``.
    """
    if not isinstance(value, Fraction):
        raise TypeError(
            f"_division_to_stored_decimal: value must be Fraction, got {type(value).__name__}"
        )
    ctx = _pinned_context()
    with localcontext(ctx) as active:
        active.clear_flags()
        try:
            result = Decimal(value.numerator) / Decimal(value.denominator)
        except Exception as exc:  # trapped Decimal signals
            raise MetricComputationError(
                f"_division_to_stored_decimal: trapped signal: {exc}"
            ) from exc
        flags = active.flags.copy()
        if flags.get(Underflow) or flags.get(Subnormal) or flags.get(Clamped):
            raise MetricComputationError(
                "_division_to_stored_decimal: Underflow/Subnormal/Clamped signal raised"
            )
        # Inexact/Rounded: permitted; inspected here, discarded with context.
        _ = (flags.get(Inexact), flags.get(Rounded))
    if not result.is_finite():
        raise MetricComputationError(
            "_division_to_stored_decimal: non-finite result"
        )
    return result


def _display_from_fraction(value: Fraction, places: int) -> Decimal:
    """Exact HALF_UP display Decimal from a Fraction (PDA-18).

    Integer-only magnitude arithmetic: scale, divmod, half-away-from-
    zero on the magnitude; sign is forced to 0 whenever the rounded
    magnitude ``q == 0`` (negative zero is impossible), otherwise the
    Fraction's sign applies. Constructs ``Decimal((sign, digits, -places))``
    directly — no scaleb/multiplication/division/quantize.

    ``places`` contract (Task 1 convention): bool or any non-int
    raises ``TypeError``; negative raises ``ValueError``; no coercion.
    """
    if isinstance(places, bool) or not isinstance(places, int):
        raise TypeError(
            f"_display_from_fraction: places must be int, got {type(places).__name__}"
        )
    if places < 0:
        raise ValueError(f"_display_from_fraction: places must be non-negative, got {places}")
    if not isinstance(value, Fraction):
        raise TypeError(
            f"_display_from_fraction: value must be Fraction, got {type(value).__name__}"
        )
    sign = 1 if value < 0 else 0
    scaled = abs(value) * (10 ** places)
    q, r = divmod(scaled.numerator, scaled.denominator)
    if 2 * r >= scaled.denominator:  # remainder >= half a unit -> round magnitude up
        q += 1
    if q == 0:
        sign = 0  # negative-zero prevention regardless of Fraction sign
        digits = (0,)
    else:
        # Arithmetic-only digit extraction: no integer-to-string
        # conversion, so magnitudes beyond Python's int-to-str
        # digit limit are handled safely.
        reversed_digits = []
        remaining = q
        while remaining:
            remaining, digit = divmod(remaining, 10)
            reversed_digits.append(digit)
        digits = tuple(reversed(reversed_digits))
    return Decimal((sign, digits, -places))
