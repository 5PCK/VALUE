"""C1 tests: metric result types, constructor invariants, R-2 cross-check.

Covers PDA-9 (presence vocabulary), PDA-11 (warning justification),
PDA-17 (basis orthogonality), R-2 (cross-check trace field), and the
corrected status/value separation (MD-VALUE §§3.8/10.3).
"""

from datetime import date
from decimal import Decimal

import pytest

from value_analyser.importer.workbook_reader import CellObservation
from value_analyser.metrics.results import (
    BASIS_UNVERIFIED,
    DIVISION_BY_ZERO,
    CrossCheckOutcome,
    InputPresence,
    InputTrace,
    MetricResult,
    MetricStatus,
    ScreenerComparisonTrace,
)
from value_analyser.importer.labels import LabelWarning
from value_analyser.recon.results import SourceDiagnostic

_PERIOD = date(2024, 3, 31)


def _valid_result(**overrides):
    kwargs = dict(
        metric_id="revenue_growth",
        label="Revenue growth",
        period_end=_PERIOD,
        period_concept="annual",
        status=MetricStatus.VALID,
        value_unrounded=Decimal("58.719443"),
        value_display=Decimal("58.72"),
    )
    kwargs.update(overrides)
    return MetricResult(**kwargs)


def _numeric_trace(**overrides):
    kwargs = dict(
        concept="Sales",
        role="current",
        period_end=_PERIOD,
        presence=InputPresence.NUMERIC,
        value=Decimal("14214.58"),
    )
    kwargs.update(overrides)
    return InputTrace(**kwargs)


def _diag():
    return SourceDiagnostic(
        reason_code="DUPLICATE_LABEL",
        source="labels",
        detail="duplicate",
        block="profit & loss",
        concept_reported="sales",
        period_end=None,
        row=17,
        reference=LabelWarning(reason_code="DUPLICATE_LABEL", detail="duplicate"),
    )


# --------------------------------------------------------------------------
# Status/value pairing (separated from status validation)
# --------------------------------------------------------------------------


def test_insufficient_data_rejects_numeric_headline():
    with pytest.raises(ValueError):
        _valid_result(status=MetricStatus.INSUFFICIENT_DATA, reasons=("MISSING_INPUT",))


def test_undefined_rejects_numeric_headline():
    with pytest.raises(ValueError):
        _valid_result(status=MetricStatus.UNDEFINED, reasons=(DIVISION_BY_ZERO,))


def test_not_meaningful_rejects_numeric_headline():
    with pytest.raises(ValueError):
        _valid_result(status=MetricStatus.NOT_MEANINGFUL, reasons=("NEGATIVE_DENOMINATOR",))


def test_valid_with_warning_accepts_negative_value():
    result = _valid_result(
        status=MetricStatus.VALID_WITH_WARNING,
        reasons=("RECONCILIATION_ROUNDING",),
        value_unrounded=Decimal("-0.395102"),
        value_display=Decimal("-0.40"),
    )
    assert result.value_display == Decimal("-0.40")


def test_valid_accepts_real_zero_value():
    result = _valid_result(
        value_unrounded=Decimal("0"), value_display=Decimal("0.0000"),
    )
    assert result.status is MetricStatus.VALID


def test_value_display_pairing_enforced():
    with pytest.raises(ValueError):
        _valid_result(value_display=None)
    with pytest.raises(ValueError):
        _valid_result(value_unrounded=None)
    with pytest.raises(ValueError):
        _valid_result(
            status=MetricStatus.INSUFFICIENT_DATA,
            reasons=("MISSING_INPUT",),
            value_unrounded=None,
            value_display=Decimal("1.00"),
        )


def test_insufficient_data_requires_primary_reason():
    with pytest.raises(ValueError):
        MetricResult(
            metric_id="roe", label="ROE", period_end=_PERIOD,
            period_concept="annual", status=MetricStatus.INSUFFICIENT_DATA,
        )


def test_undefined_requires_division_by_zero_reason():
    with pytest.raises(ValueError):
        MetricResult(
            metric_id="roe", label="ROE", period_end=_PERIOD,
            period_concept="annual", status=MetricStatus.UNDEFINED,
            reasons=("MISSING_INPUT",),
        )


def test_unknown_reason_code_rejected():
    with pytest.raises(ValueError):
        _valid_result(reasons=("INVENTED_CODE",))


def test_metric_result_period_concept_must_be_annual():
    with pytest.raises(ValueError):
        _valid_result(period_concept="quarterly")


# --------------------------------------------------------------------------
# PDA-11 warning justification; PDA-17 orthogonality
# --------------------------------------------------------------------------


def test_metric_result_empty_reasons_requires_label_or_disclosure():
    with pytest.raises(ValueError):
        _valid_result(status=MetricStatus.VALID_WITH_WARNING, reasons=())
    # A warning label alone satisfies PDA-11.
    _valid_result(
        status=MetricStatus.VALID_WITH_WARNING, reasons=(),
        warning_labels=("negative input shown",),
    )
    # A disclosure alone satisfies PDA-11.
    _valid_result(
        status=MetricStatus.VALID_WITH_WARNING, reasons=(),
        disclosures=("partially verified cell",),
    )


def test_basis_unverified_alone_cannot_satisfy_pda11():
    with pytest.raises(ValueError):
        _valid_result(
            status=MetricStatus.VALID_WITH_WARNING,
            reasons=(BASIS_UNVERIFIED,),
            basis_verification_status="UNVERIFIED",
        )


def test_basis_fields_never_change_status():
    base = _valid_result()
    disputed = _valid_result(
        statement_basis="UNKNOWN",
        basis_verification_status="DISPUTED",
        reasons=(BASIS_UNVERIFIED,),
    )
    assert disputed.status is base.status is MetricStatus.VALID
    assert disputed.value_unrounded == base.value_unrounded
    assert disputed.value_display == base.value_display


def test_metric_result_basis_status_closed_set():
    with pytest.raises(ValueError):
        _valid_result(basis_verification_status="UNKNOWN")  # UNKNOWN is a basis, not a status
    with pytest.raises(ValueError):
        _valid_result(basis_verification_status="VERIFIED_BASIS")


# --------------------------------------------------------------------------
# R-2 cross-check: separate field, never presence, never status-driving
# --------------------------------------------------------------------------


def test_cross_check_unavailable_preserves_numeric_presence_and_value():
    trace = _numeric_trace(
        cross_check=CrossCheckOutcome.UNAVAILABLE,
        cross_check_detail="usable block, no Task 3 row, no ambiguity warning",
    )
    assert trace.presence is InputPresence.NUMERIC
    assert trace.value == Decimal("14214.58")


def test_cross_check_does_not_enter_presence_enum():
    assert "CROSS_CHECK_UNAVAILABLE" not in InputPresence.__members__
    assert CrossCheckOutcome.UNAVAILABLE.value == "UNAVAILABLE"


def test_cross_check_variants_agree_on_invariant_core_fields():
    agreed = _numeric_trace(cross_check=CrossCheckOutcome.AGREED)
    unavailable = _numeric_trace(
        cross_check=CrossCheckOutcome.UNAVAILABLE,
        cross_check_detail="no Task 3 row; reader classification stands",
    )

    def core(t):
        return (
            t.concept, t.role, t.period_end, t.presence, t.value,
            t.observation, t.diagnostics, t.derived_from,
        )

    assert core(agreed) == core(unavailable)


def test_cross_check_variants_are_not_dataclass_equal():
    agreed = _numeric_trace(cross_check=CrossCheckOutcome.AGREED)
    unavailable = _numeric_trace(
        cross_check=CrossCheckOutcome.UNAVAILABLE,
        cross_check_detail="diagnostic only",
    )
    assert agreed != unavailable  # full-dataclass equality is NOT asserted


def test_unavailable_rejects_ambiguous_presence():
    with pytest.raises(ValueError):
        InputTrace(
            concept="Sales", role="current", period_end=_PERIOD,
            presence=InputPresence.AMBIGUOUS, value=None,
            diagnostics=(_diag(),),
            cross_check=CrossCheckOutcome.UNAVAILABLE,
            cross_check_detail="should not combine",
        )


def test_ambiguous_evidence_requires_diagnostic_reference():
    with pytest.raises(ValueError):
        _numeric_trace(cross_check=CrossCheckOutcome.AMBIGUOUS_EVIDENCE)


def test_agreed_and_not_applicable_require_empty_detail():
    with pytest.raises(ValueError):
        _numeric_trace(
            cross_check=CrossCheckOutcome.AGREED, cross_check_detail="nope",
        )
    with pytest.raises(ValueError):
        _numeric_trace(cross_check_detail="nope")  # default NOT_APPLICABLE


def test_type_error_trace_is_never_blank():
    obs = CellObservation(
        period_end=_PERIOD, period_concept="annual", concept="Sales",
        source_sheet="Data Sheet", source_row=17, source_column=2,
        source_coordinate="B17", source_label_raw="Sales",
        source_label_normalized="sales", block="profit & loss",
        value=None, raw_source_value="n/a", source_formula=None,
        raw_cell_type="text", reason_code="NON_NUMERIC_VALUE",
    )
    trace = InputTrace(
        concept="Sales", role="current", period_end=_PERIOD,
        presence=InputPresence.TYPE_ERROR, value=None, observation=obs,
    )
    assert trace.presence is InputPresence.TYPE_ERROR
    assert trace.observation is obs
    # A TYPE_ERROR trace with no evidence reference is rejected.
    with pytest.raises(ValueError):
        InputTrace(
            concept="Sales", role="current", period_end=_PERIOD,
            presence=InputPresence.TYPE_ERROR, value=None,
        )


def test_numeric_presence_requires_value_and_vice_versa():
    with pytest.raises(ValueError):
        _numeric_trace(value=None)
    with pytest.raises(ValueError):
        _numeric_trace(presence=InputPresence.BLANK_MISSING)


# --------------------------------------------------------------------------
# PDA-10 screener comparison sub-object (trace-only)
# --------------------------------------------------------------------------


def test_screener_comparison_label_is_constant():
    sub = ScreenerComparisonTrace(status=MetricStatus.VALID,
                                  value_unrounded=Decimal("34.06"),
                                  value_display=Decimal("34.06"))
    assert sub.label == "Screener ROCE (comparison-only)"
    with pytest.raises(ValueError):
        ScreenerComparisonTrace(status=MetricStatus.VALID, label="ROCE")


def test_metric_result_rejects_non_finite_values():
    for bad in (Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")):
        with pytest.raises(ValueError):
            _valid_result(value_unrounded=bad)
        with pytest.raises(ValueError):
            _valid_result(value_display=bad)


def test_metric_result_rejects_bool_and_float_values():
    with pytest.raises(TypeError):
        _valid_result(value_unrounded=True)
    with pytest.raises(TypeError):
        _valid_result(value_display=1.5)


def test_input_trace_rejects_non_finite_value():
    with pytest.raises(ValueError):
        _numeric_trace(value=Decimal("NaN"))
    with pytest.raises(TypeError):
        _numeric_trace(value=2.5)


def test_formula_without_cached_value_requires_none_value():
    trace = InputTrace(
        concept="Sales", role="current", period_end=_PERIOD,
        presence=InputPresence.FORMULA_WITHOUT_CACHED_VALUE, value=None,
    )
    assert trace.value is None
    with pytest.raises(ValueError):
        _numeric_trace(
            presence=InputPresence.FORMULA_WITHOUT_CACHED_VALUE,
            value=Decimal("1"),
        )


def test_ambiguous_and_duplicate_presence_require_evidence():
    with pytest.raises(ValueError):
        InputTrace(
            concept="Sales", role="current", period_end=_PERIOD,
            presence=InputPresence.DUPLICATE, value=None,
        )
    # A diagnostic reference alone satisfies the retention requirement.
    trace = InputTrace(
        concept="Sales", role="current", period_end=_PERIOD,
        presence=InputPresence.AMBIGUOUS, value=None,
        diagnostics=(_diag(),),
    )
    assert trace.presence is InputPresence.AMBIGUOUS
    assert trace.diagnostics == (_diag(),) or len(trace.diagnostics) == 1


def test_input_trace_rejects_empty_concept_and_role():
    with pytest.raises(TypeError):
        _numeric_trace(concept="")
    with pytest.raises(TypeError):
        _numeric_trace(role="")


def test_result_collections_are_snapshotted_as_tuples():
    reasons_list = ["RECONCILIATION_ROUNDING"]
    result = _valid_result(
        status=MetricStatus.VALID_WITH_WARNING,
        reasons=reasons_list,
        value_unrounded=Decimal("-0.395102"),
        value_display=Decimal("-0.40"),
    )
    assert result.reasons == ("RECONCILIATION_ROUNDING",)
    reasons_list.append("MISSING_INPUT")  # mutating the source must not leak in
    assert result.reasons == ("RECONCILIATION_ROUNDING",)

    inputs_list = [_numeric_trace()]
    result2 = _valid_result(inputs=inputs_list)
    inputs_list.clear()
    assert len(result2.inputs) == 1


def test_trace_collections_reject_strings():
    with pytest.raises(TypeError):
        _numeric_trace(diagnostics="not-a-diagnostic")
    with pytest.raises(TypeError):
        _numeric_trace(derived_from="nope")


def test_screener_undefined_rejects_numeric_values():
    with pytest.raises(ValueError):
        ScreenerComparisonTrace(
            status=MetricStatus.UNDEFINED,
            reasons=(DIVISION_BY_ZERO,),
            value_unrounded=Decimal("1"),
            value_display=Decimal("1"),
        )


def test_screener_comparison_retained_on_insufficient_application_result():
    sub = ScreenerComparisonTrace(
        status=MetricStatus.INSUFFICIENT_DATA,
        reasons=("MISSING_OPENING_BALANCE",),
    )
    result = MetricResult(
        metric_id="roce", label="ROCE (alternative capital-employed basis)",
        period_end=_PERIOD, period_concept="annual",
        status=MetricStatus.INSUFFICIENT_DATA,
        reasons=("MISSING_OPENING_BALANCE",),
        screener_comparison=sub,
    )
    assert result.screener_comparison is sub
    assert result.value_unrounded is None
