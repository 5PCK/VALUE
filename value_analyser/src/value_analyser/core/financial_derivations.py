"""Shared financial derivations for VALUE (MD-VALUE v1.2, dictionary §6.C).

Leaf module: imports no project modules, so both ``recon`` and
``metrics`` (and later ``core/status`` / trace export) may depend on it
without cycles. It owns exactly one frozen-spec fact: the derivation
of annual Operating Profit from its eight Data Sheet components
(dictionary §6.C, workbook formula verified Phase 2.1):

    Operating Profit = Sales - (Raw Material Cost
                                - Change in Inventory
                                + Power and Fuel
                                + Other Mfr. Exp
                                + Employee Cost
                                + Selling and admin
                                + Other Expenses)

Sign convention (this workbook format only, §6.C): ``Change in
Inventory`` enters the bracket as ``Raw Material Cost - Change in
Inventory`` — a positive stored value reduces expenses, a negative
stored value increases them. Each future workbook's component rows
must be re-established from its inspection (§12 U4); this module
implements the approved derivation, not a general mapping.

Arithmetic is exact and ambient-context independent: values are
summed as ``Fraction``\\ s built from the input ``Decimal``\\ s and
converted back by tuple-form construction, so no Decimal context
setting (precision, rounding, traps) can affect the result — the
same pattern as ``core.money.exact_average``. Missing components are
never zero-filled and never omitted: any ``None`` value makes the
whole derivation ``None`` with every missing concept named.
"""

from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction

__all__ = [
    "OPERATING_PROFIT_TERMS",
    "OperatingProfitComponent",
    "OperatingProfitDerivation",
    "derive_operating_profit",
]

# The eight canonical (concept, sign) terms, in canonical order.
# This table is the single source of truth shared by recon V1 and
# (later) the ROCE calculator; both must use it verbatim.
OPERATING_PROFIT_TERMS: tuple[tuple[str, int], ...] = (
    ("Sales", 1),
    ("Raw Material Cost", -1),
    ("Change in Inventory", 1),
    ("Power and Fuel", -1),
    ("Other Mfr. Exp", -1),
    ("Employee Cost", -1),
    ("Selling and admin", -1),
    ("Other Expenses", -1),
)


def _fraction_to_decimal(value: Fraction) -> Decimal:
    """Convert a finite-decimal Fraction to Decimal, context-free.

    A sum of finite Decimals has a denominator of the form
    ``2**i * 5**j`` after reduction, hence an exact finite decimal
    expansion. Tuple-form construction performs no arithmetic, so
    no context rounding can occur (same technique as
    ``core.money._fraction_to_decimal``).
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
        raise ArithmeticError("derive_operating_profit: not a finite decimal")
    scale = max(twos, fives)
    scaled = numerator * (2 ** (scale - twos)) * (5 ** (scale - fives))
    sign = 1 if scaled < 0 else 0
    digits = tuple(int(ch) for ch in str(abs(scaled)))
    return Decimal((sign, digits, -scale))


@dataclass(frozen=True, slots=True)
class OperatingProfitComponent:
    """One signed input to the Operating Profit derivation.

    ``value`` is a finite ``Decimal``, or ``None`` for a missing /
    non-numeric input (never zero-filled, never omitted). Validation
    here is structural only; canonical concept/sign/order checking
    against ``OPERATING_PROFIT_TERMS`` happens in
    :func:`derive_operating_profit`.
    """

    concept: str
    sign: int
    value: Decimal | None

    def __post_init__(self) -> None:
        if not isinstance(self.concept, str):
            raise TypeError(
                f"OperatingProfitComponent.concept must be str, got {type(self.concept).__name__}"
            )
        if isinstance(self.sign, bool) or not isinstance(self.sign, int):
            raise TypeError(
                f"OperatingProfitComponent.sign must be int, got {type(self.sign).__name__}"
            )
        if self.sign not in (1, -1):
            raise ValueError(
                f"OperatingProfitComponent.sign must be +1 or -1, got {self.sign!r}"
            )
        if self.value is not None:
            if isinstance(self.value, bool) or not isinstance(self.value, Decimal):
                raise TypeError(
                    f"OperatingProfitComponent.value must be Decimal or None, got {type(self.value).__name__}"
                )
            if not self.value.is_finite():
                raise ValueError(
                    f"OperatingProfitComponent.value must be finite, got {self.value!r}"
                )


@dataclass(frozen=True, slots=True)
class OperatingProfitDerivation:
    """Result of :func:`derive_operating_profit`.

    ``components`` preserves all eight inputs in canonical order —
    this is the §11 trace payload (derived Operating Profit retains
    its component inputs). ``value`` is the exact derived Operating
    Profit, or ``None`` iff any component was missing;
    ``missing_concepts`` then names every missing concept in
    canonical order (empty iff ``value`` is present).
    """

    value: Decimal | None
    components: tuple[OperatingProfitComponent, ...]
    missing_concepts: tuple[str, ...]

    def __post_init__(self) -> None:
        comps = self.components
        if isinstance(comps, (str, bytes)) or not isinstance(comps, (tuple, list)):
            raise TypeError(
                f"OperatingProfitDerivation.components must be a tuple/list, got {type(comps).__name__}"
            )
        comps = tuple(comps)
        for c in comps:
            if not isinstance(c, OperatingProfitComponent):
                raise TypeError(
                    f"OperatingProfitDerivation.components elements must be OperatingProfitComponent, got {type(c).__name__}"
                )
        missing = self.missing_concepts
        if isinstance(missing, (str, bytes)) or not isinstance(missing, (tuple, list)):
            raise TypeError(
                f"OperatingProfitDerivation.missing_concepts must be a tuple/list, got {type(missing).__name__}"
            )
        missing = tuple(missing)
        for m in missing:
            if not isinstance(m, str):
                raise TypeError(
                    f"OperatingProfitDerivation.missing_concepts elements must be str, got {type(m).__name__}"
                )
        if self.value is not None:
            if isinstance(self.value, bool) or not isinstance(self.value, Decimal):
                raise TypeError(
                    f"OperatingProfitDerivation.value must be Decimal or None, got {type(self.value).__name__}"
                )
            if not self.value.is_finite():
                raise ValueError(
                    f"OperatingProfitDerivation.value must be finite, got {self.value!r}"
                )
        # Constructor invariants (R-5 Correction A): exactly the eight
        # canonical components in order/sign, missing_concepts exactly
        # the canonical-ordered None-valued concepts, and value is
        # None iff missing_concepts is non-empty.
        if len(comps) != len(OPERATING_PROFIT_TERMS):
            raise ValueError(
                f"OperatingProfitDerivation.components must contain {len(OPERATING_PROFIT_TERMS)} components, got {len(comps)}"
            )
        for comp, (concept, sign) in zip(comps, OPERATING_PROFIT_TERMS):
            if comp.concept != concept:
                raise ValueError(
                    f"OperatingProfitDerivation.components: expected concept {concept!r} in canonical order, got {comp.concept!r}"
                )
            if comp.sign != sign:
                raise ValueError(
                    f"OperatingProfitDerivation.components: concept {concept!r} must have sign {sign}, got {comp.sign!r}"
                )
        expected_missing = tuple(c.concept for c in comps if c.value is None)
        if missing != expected_missing:
            raise ValueError(
                f"OperatingProfitDerivation.missing_concepts must equal {expected_missing!r}, got {missing!r}"
            )
        if (self.value is None) != bool(expected_missing):
            raise ValueError(
                "OperatingProfitDerivation.value must be None iff missing_concepts is non-empty"
            )
        # Snapshot caller-owned sequences; never retain by reference.
        object.__setattr__(self, "components", comps)
        object.__setattr__(self, "missing_concepts", missing)


def derive_operating_profit(
    components: tuple[OperatingProfitComponent, ...] | list[OperatingProfitComponent],
) -> OperatingProfitDerivation:
    """Derive annual Operating Profit from its eight components (§6.C).

    ``components`` must contain exactly the eight canonical concepts,
    each exactly once, in ``OPERATING_PROFIT_TERMS`` order with the
    canonical signs. No normalization is performed: wrong length,
    wrong order, duplicate or unknown concepts, and wrong signs are
    rejected (``ValueError``); non-component elements and invalid
    value types are rejected earlier by ``OperatingProfitComponent``
    itself (``TypeError``/``ValueError``).

    If every component value is present, returns the exact sum
    ``sum(sign * value)``. If any value is ``None``, returns
    ``value=None`` with ``missing_concepts`` naming every missing
    concept in canonical order — never a partial sum, never zero-fill.
    """
    if isinstance(components, (str, bytes)) or not isinstance(components, (tuple, list)):
        raise TypeError(
            f"derive_operating_profit: components must be a tuple/list, got {type(components).__name__}"
        )
    comps = tuple(components)  # snapshot before any other step
    if len(comps) != len(OPERATING_PROFIT_TERMS):
        raise ValueError(
            f"derive_operating_profit: expected {len(OPERATING_PROFIT_TERMS)} components, got {len(comps)}"
        )
    for comp, (concept, sign) in zip(comps, OPERATING_PROFIT_TERMS):
        if not isinstance(comp, OperatingProfitComponent):
            raise TypeError(
                f"derive_operating_profit: elements must be OperatingProfitComponent, got {type(comp).__name__}"
            )
        if comp.concept != concept:
            raise ValueError(
                f"derive_operating_profit: expected concept {concept!r} in canonical order, got {comp.concept!r}"
            )
        if comp.sign != sign:
            raise ValueError(
                f"derive_operating_profit: concept {concept!r} must have sign {sign}, got {comp.sign!r}"
            )
    missing = tuple(c.concept for c in comps if c.value is None)
    if missing:
        return OperatingProfitDerivation(None, comps, missing)
    total = sum((Fraction(c.value) * c.sign for c in comps), Fraction(0))
    return OperatingProfitDerivation(_fraction_to_decimal(total), comps, ())
