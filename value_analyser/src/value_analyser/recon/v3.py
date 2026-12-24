"""V3a/V3b/V3c balance-sheet identities + aggregate (Task 5)."""
from value_analyser.importer.workbook_reader import ANNUAL, WorkbookExtraction
from .engine import CHECKS, Slot, build_inputs, evaluate, signed_diff, validate_extraction
from .results import V3Aggregate, _worst, ReconciliationResult

_SLOTS_A = (Slot("Equity Share Capital", "equity_share_capital", 1), Slot("Reserves", "reserves", 1),
            Slot("Borrowings", "borrowings", 1), Slot("Other Liabilities", "other_liabilities", 1),
            Slot("Total (liabilities side)", "total_liabilities_side", -1))
_SLOTS_B = (Slot("Net Block", "net_block", 1), Slot("Capital Work in Progress", "capital_work_in_progress", 1),
            Slot("Investments", "investments", 1), Slot("Other Assets", "other_assets", 1),
            Slot("Total (assets side)", "total_assets_side", -1))
_SLOTS_C = (Slot("Total (liabilities side)", "total_liabilities_side", 1), Slot("Total (assets side)", "total_assets_side", -1))


def run_v3a(extraction: WorkbookExtraction, period_end, diagnostics=None) -> ReconciliationResult:
    validate_extraction(extraction, period_end)
    inputs = build_inputs(_SLOTS_A, extraction, period_end, diagnostics)
    return evaluate(CHECKS["V3a"], period_end, inputs, signed_diff(inputs))


def run_v3b(extraction: WorkbookExtraction, period_end, diagnostics=None) -> ReconciliationResult:
    validate_extraction(extraction, period_end)
    inputs = build_inputs(_SLOTS_B, extraction, period_end, diagnostics)
    return evaluate(CHECKS["V3b"], period_end, inputs, signed_diff(inputs))


def run_v3c(extraction: WorkbookExtraction, period_end, diagnostics=None) -> ReconciliationResult:
    validate_extraction(extraction, period_end)
    inputs = build_inputs(_SLOTS_C, extraction, period_end, diagnostics)
    return evaluate(CHECKS["V3c"], period_end, inputs, signed_diff(inputs))


def run_v3(extraction: WorkbookExtraction, period_end, diagnostics=None) -> V3Aggregate:
    validate_extraction(extraction, period_end)
    comps = (run_v3a(extraction, period_end, diagnostics),
             run_v3b(extraction, period_end, diagnostics),
             run_v3c(extraction, period_end, diagnostics))
    return V3Aggregate(period_end=period_end, period_concept=ANNUAL,
                       outcome=_worst(tuple(c.outcome for c in comps)), components=comps)
