"""Decimal money helpers for VALUE (MD-VALUE v1.2, dictionary §10.4).

All financial arithmetic is exact decimal at source precision. Binary
floating-point is never used: floats are rejected explicitly rather than
converted, because ``Decimal(1.235)`` would embed binary rounding error
before this module ever sees the value. Missing values are the caller's
concern (``None`` at the importer boundary) and are never silently turned
into zero here.
"""

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

# Display precisions, taken from the dictionary §14 worked examples
# (unrounded result ⇒ display-rounded result) and §10.4 item 3:
#   PERCENT_PLACES   — growth / ROCE / ROE percentages shown to 2dp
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


def parse_decimal(raw: object) -> Decimal:
    """Parse a financial value from its stored string form, exactly.

    Accepts ``str`` (the stored representation, preserving the input's
    decimal precision — e.g. ``"4550.50"`` keeps two decimal places) and
    ``Decimal`` (returned as-is, with negative zero normalized). The value
    is never rounded.

    Raises:
        TypeError: for ``float`` (rejected explicitly — never routed
            through binary float), ``bool``, ``None``, or any other type.
            ``int`` is also rejected: callers must supply the source string
            form so precision/scale information is not invented.
        ValueError: for empty/whitespace-only strings, non-numeric
            strings, and non-finite values (``NaN``/``Infinity`` are not
            financial observations).
    """
    if isinstance(raw, Decimal):
        value = raw
    elif isinstance(raw, str):
        text = raw.strip()
        if not text:
            raise ValueError("parse_decimal: empty string is not a numeric value")
        try:
            value = Decimal(text)
        except InvalidOperation as exc:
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
    calculations. The input Decimal is not modified.

    Raises:
        TypeError: if ``value`` is not a ``Decimal`` (floats and ints are
            rejected), or if ``places`` is not an ``int`` (bool rejected).
        ValueError: if ``places`` is negative, or ``value`` is non-finite.
    """
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError(
            f"display_round: value must be Decimal, got {type(value).__name__}"
        )
    if isinstance(places, bool) or not isinstance(places, int):
        raise TypeError(
            f"display_round: places must be int, got {type(places).__name__}"
        )
    if places < 0:
        raise ValueError(f"display_round: places must be non-negative, got {places}")
    if not value.is_finite():
        raise ValueError("display_round: non-finite value cannot be display-rounded")

    quantum = Decimal(1).scaleb(-places)  # e.g. places=2 -> Decimal("0.01")
    return value.quantize(quantum, rounding=ROUND_HALF_UP)


def exact_average(a: Decimal, b: Decimal) -> Decimal:
    """Return ``(a + b) / 2`` exactly, with no rounding (PDA-4).

    Averages of two 2dp stocks can yield a third decimal (e.g. FY2022
    AvgCE = 11679.275); rounding here would corrupt downstream metrics.
    Only the final metric result is display-rounded, via ``display_round``.

    Raises:
        TypeError: if either input is not a ``Decimal`` (float, int, bool,
            str, None all rejected — parse strings with ``parse_decimal``).
        ValueError: if either input is non-finite.
    """
    for name, operand in (("a", a), ("b", b)):
        if isinstance(operand, bool) or not isinstance(operand, Decimal):
            raise TypeError(
                f"exact_average: {name} must be Decimal, got {type(operand).__name__}"
            )
        if not operand.is_finite():
            raise ValueError(f"exact_average: {name} must be finite")
    return (a + b) / Decimal("2")
