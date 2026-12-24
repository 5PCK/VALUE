"""V5 share-capital identity (Task 5)."""

from fractions import Fraction

from value_analyser.importer.workbook_reader import WorkbookExtraction

from .engine import CHECKS, Slot, build_inputs, evaluate, numeric_fraction, validate_extraction
from .results import DiagnosticIndex, ReconciliationResult

_SLOTS = (
    Slot("No. of Equity Shares", "shares", 1),
    Slot("Face value", "face_value", 1),
    Slot("Equity Share Capital", "share_capital_crore", -1),
)


def run_v5(extraction: WorkbookExtraction, period_end, diagnostics: DiagnosticIndex | None = None) -> ReconciliationResult:
    validate_extraction(extraction, period_end)
    spec = CHECKS["V5"]
    inputs = build_inputs(_SLOTS, extraction, period_end, diagnostics)
    diff = None
    if all(i.status.name == "PRESENT_NUMERIC" for i in inputs):
        shares = numeric_fraction(inputs[0])
        face = numeric_fraction(inputs[1])
        capital = numeric_fraction(inputs[2])
        diff = shares * face - capital * (10 ** 7)
    return evaluate(spec, period_end, inputs, diff)
