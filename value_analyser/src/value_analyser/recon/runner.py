"""Runner: per period V5,V1,V2,V3a,V3b,V3c,V3,V4 (Task 5)."""
from value_analyser.importer.workbook_reader import WorkbookExtraction
from .engine import validate_extraction
from .v1 import run_v1
from .v2 import run_v2
from .results import _make_v3_aggregate
from .v3 import run_v3a, run_v3b, run_v3c
from .v4 import run_v4
from .v5 import run_v5

Order = ("V5", "V1", "V2", "V3a", "V3b", "V3c", "V3", "V4")


def run_all_reconciliations(extraction: WorkbookExtraction, *, diagnostics=None):
    validate_extraction(extraction)
    results = []
    for period in sorted(extraction.periods):
        results.append(run_v5(extraction, period, diagnostics))
        results.append(run_v1(extraction, period, diagnostics))
        results.append(run_v2(extraction, period, diagnostics))
        v3a = run_v3a(extraction, period, diagnostics)
        v3b = run_v3b(extraction, period, diagnostics)
        v3c = run_v3c(extraction, period, diagnostics)
        results.append(v3a)
        results.append(v3b)
        results.append(v3c)
        results.append(_make_v3_aggregate(v3a, v3b, v3c))
        results.append(run_v4(extraction, period, diagnostics))
    return tuple(results)
