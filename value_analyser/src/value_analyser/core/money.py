"""Decimal money helpers for VALUE (MD-VALUE v1.2, dictionary §10.4).

All financial arithmetic is exact decimal at source precision. Binary
floating-point is never used: floats are rejected explicitly rather than
converted, because ``Decimal(1.235)`` would embed binary rounding error
before this module ever sees the value. Missing values are the caller's
concern (``None`` at the importer boundary) and are never silently turned
into zero here.

Context independence: Decimal *arithmetic* (``+``, ``/``, ``quantize``)
rounds to the active thread-local context precision (28 significant
digits by default), so helpers here either size a ``localcontext`` from
their operands or avoid context arithmetic entirely. Results therefore
do not depend on whatever context precision a caller happens to have set.
"""

import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation, localcontext
from fractions import Fraction

# Phase 3 display conventions (user-approved presentation rules).
# These are presentation-only: internal calculations retain full
# precision, and display-rounded values must never feed back into
# calculations (dictionary §10.4 item 3 / PDA-4).
#   PERCENT_PLACES   — percentages shown to 2dp
#                      (e.g. 58.719443…% ⇒ 58.72%; 8.814958…% ⇒ 8.81%).
#   RATIO_PLACES     — cash-conversion ratios shown to 3dp
#                      (e.g. 1.106987…× ⇒ 1.107×).
#   LEVERAGE_PLACES  — Borrowings-to-equity (single-line) shown to 4dp
#                      (e.g. 0.002737…× ⇒ 0.0027×; real zero 0.0000).
#   MONEY_PLACES     — ₹ crore amounts shown to 2dp (source precision).
PERCENT_PLACES = 2
RATIO_PLACES = 3
LEVERAGE_PLACES = 4
MONEY_PLACES = 2

# Strict stored-number syntax for parse_decimal (user-approved Task 1
# corrections): optional leading sign, ordinary decimal notation or
# scientific notation, ASCII digits only. No underscores, no surrounding
# whitespace, no thousands separators. Examples accepted: "4550.50",
# "-42.5", "+5", ".5", "5.", "1e3", "-1.235E-2". Rejected: " 12.30",
# "12.30 ", "1_000", "1,234.56", "NaN", "Infinity", "", ".".
_STORED_NUMBER_RE = re.compile(
    r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?"
)


def _require_finite_decimal(operand: object, func: str, name: str) -> Decimal:
    """Return ``operand`` if it is a finite Decimal, else raise."""
    if isinstance(operand, bool) or not isinstance(operand, Decimal):
        raise TypeError(
            f"{func}: {name} must be Decimal, got {type(operand).__name__}"
        )
    if not operand.is_finite():
        raise ValueError(f"{func}: {name} must be finite, got {operand!r}")
    return operand


def parse_decimal(raw: object) -> Decimal:
    """Parse a financial value from its stored string form, exactly.

    Accepts ``str`` matching the strict stored-number syntax (optional
    leading sign, ordinary decimal or scientific notation, no
    underscores, no surrounding whitespace) and ``Decimal`` (returned
    as-is, with negative zero normalized). The value is never rounded,
    and the input's decimal precision is preserved (e.g. ``"4550.50"``
    keeps two decimal places).

    Raises:
        TypeError: for ``float`` (rejected explicitly — never routed
            through binary float), ``bool``, ``None``, or any other type.
            ``int`` is also rejected: callers must supply the source string
            form so precision/scale information is not invented.
        ValueError: for strings outside the strict syntax (including
            empty/whitespace-containing strings, underscores, and
            non-numeric strings) and non-finite values
            (``NaN``/``Infinity`` are not financial observations).
    """
    if isinstance(raw, Decimal):
        value = raw
    elif isinstance(raw, str):
        if _STORED_NUMBER_RE.fullmatch(raw) is None:
            raise ValueError(
                f"parse_decimal: invalid numeric string {raw!r} "
                "(expected optional sign, ordinary decimal or scientific "
                "notation; no underscores or whitespace)"
            )
        try:
            value = Decimal(raw)
        except InvalidOperation as exc:  # defensive; regex already gates
            raise ValueError(f"parse_decimal: invalid numeric string {raw!r}") from exc
    elif isinstance(raw, bool):
        raise TypeError("parse_decimal: bool is not a numeric value")
    elif isinstance(raw, float):
        raise TypeError(
            "parse_decimal: float input rejected (binary floating-point must "
            "never enter financial arithmetic); pass the stored string form"
        )
    elif raw is None:
        raise TypeError(
            "parse_decimal: None is missing, not zero; handle missing values "
            "at the importer boundary, never here"
        )
    else:
        raise TypeError(
            f"parse_decimal: unsupported type {type(raw).__name__}; "
            "expected str or Decimal"
        )

    if not value.is_finite():
        raise ValueError(f"parse_decimal: non-finite value {raw!r} is not numeric data")

    # Normalize negative zero (-0, -0.00) to Decimal("0") — a real zero is
    # displayed as 0, never as -0.00 (dictionary §3.3 / addendum §3.3).
    if value == 0:
        return Decimal("0")
    return value


def display_round(value: Decimal, places: int) -> Decimal:
    """Round ``value`` for display to ``places`` decimal places (HALF_UP).

    Display rounding happens only at presentation, after status
    classification (dictionary §10.4 item 3); it never feeds back into
    calculations. The input Decimal is not modified. Phase 3 display
    places are ``PERCENT_PLACES``/``RATIO_PLACES``/``LEVERAGE_PLACES``/
    ``MONEY_PLACES``.

    The quantize runs in a ``localcontext`` sized from the operand, so
    values with more significant digits than the ambient context
    precision (28 by default) round correctly instead of raising
    ``decimal.InvalidOperation``, regardless of the caller's context.

    Raises:
        TypeError: if ``value`` is not a ``Decimal`` (floats and ints are
            rejected), or if ``places`` is not an ``int`` (bool rejected).
        ValueError: if ``places`` is negative, or ``value`` is non-finite.
    """
    _require_finite_decimal(value, "display_round", "value")
    if isinstance(places, bool) or not isinstance(places, int):
        raise TypeError(
            f"display_round: places must be int, got {type(places).__name__}"
        )
    if places < 0:
        raise ValueError(f"display_round: places must be non-negative, got {places}")

    # Digits needed: the integer part (adjusted+1 digits for nonzero
    # values), the operand's own significant digits, plus the displayed
    # fractional places — with a small guard margin.
    operand_digits = len(value.as_tuple().digits)
    integer_digits = value.adjusted() + 1 if value != 0 else 1
    needed = max(operand_digits, integer_digits) + places + 2
    quantum = Decimal(1).scaleb(-places)  # e.g. places=2 -> Decimal("0.01")
    with localcontext() as ctx:
        if needed > ctx.prec:
            ctx.prec = needed
        return value.quantize(quantum, rounding=ROUND_HALF_UP)


def _fraction_to_decimal(value: Fraction) -> Decimal:
    """Convert a Fraction with a finite-decimal denominator to Decimal.

    The average of two finite Decimals always has a denominator of the
    form 2^i * 5^j after reduction, hence an exact finite decimal
    expansion. Construction via the tuple form is context-free: no
    arithmetic is performed, so no context rounding can occur.
    """
    if value == 0:
        return Decimal("0")
    numerator, denominator = value.numerator, value.denominator
    twos = 0
    while denominator % 2 == 0:
        denominator //= 2
        twos += 1
    fives = 0
    while denominator % 5 == 0:
        denominator //= 5
        fives += 1
    if denominator != 1:  # pragma: no cover - impossible for Decimal inputs
        raise ArithmeticError("exact_average: result is not a finite decimal")
    scale = max(twos, fives)
    scaled = numerator * (2 ** (scale - twos)) * (5 ** (scale - fives))
    sign = 1 if scaled < 0 else 0
    digits = tuple(int(ch) for ch in str(abs(scaled)))
    return Decimal((sign, digits, -scale))


def exact_average(a: Decimal, b: Decimal) -> Decimal:
    """Return ``(a + b) / 2`` exactly, with no rounding (PDA-4).

    Averages of two 2dp stocks can yield a third decimal (e.g. FY2022
    AvgCE = 11679.275); rounding here would corrupt downstream metrics.
    Only the final metric result is display-rounded, via ``display_round``.

    Computed with exact rational arithmetic and converted back to a
    finite Decimal, so the result is mathematically exact for finite
    Decimal inputs of any precision and independent of the ambient
    Decimal context (``(a + b) / Decimal("2")`` under the default
    28-digit context would silently round operands beyond 28 digits).

    Raises:
        TypeError: if either input is not a ``Decimal`` (float, int, bool,
            str, None all rejected — parse strings with ``parse_decimal``).
        ValueError: if either input is non-finite.
    """
    _require_finite_decimal(a, "exact_average", "a")
    _require_finite_decimal(b, "exact_average", "b")
    return _fraction_to_decimal((Fraction(a) + Fraction(b)) / 2)
