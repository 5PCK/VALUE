"""Gate D tests: ExtractionSnapshot binding, immutability, validation (PDA-13).

Covers the approved Gate D.1.2 blueprint test plan: snapshot generation
and workbook hashing, deep immutability, per-extraction capability
binding (including same-visible-identity swap rejection and
dataclasses.replace rejection), observation-to-snapshot consistency,
the closed MetricInputError contract, structural-validation error
separation, canonical registry parity, and real-workbook regression.

Binding rejections expect MetricInputError with code
"PROVENANCE_MISMATCH" unless otherwise stated.
"""

import hashlib
from dataclasses import FrozenInstanceError, replace
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from value_analyser.importer import labels as labels_module
from value_analyser.importer import workbook_reader as reader_module
from value_analyser.importer.snapshot import (
    BlockBoundarySnapshot,
    ExtractionSnapshot,
    LabelRowSnapshot,
    MetricInputError,
    validate_snapshot_provenance,
    _mint_snapshot,
    _new_capability,
)
from value_analyser.importer.workbook_reader import (
    ANNUAL,
    CellObservation,
    WorkbookExtraction,
    extract_annual_workbook,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
REAL_WORKBOOK = REPO_ROOT / "uploads" / "Natl. Aluminium.xlsx"

P = date(2024, 3, 31)
P2 = date(2023, 3, 31)
HASH = "0" * 64


def _obs(concept="Sales", row=5, column=2, period=P, block="profit & loss",
         raw="Sales", sheet="Data Sheet", value=Decimal("100")):
    return CellObservation(
        period_end=period, period_concept=ANNUAL, concept=concept,
        source_sheet=sheet, source_row=row, source_column=column,
        source_coordinate=f"B{row}", source_label_raw=raw,
        source_label_normalized=raw.casefold(), block=block, value=value,
        raw_source_value="100" if value is not None else None,
        source_formula=None, raw_cell_type="numeric", reason_code=None,
    )


def _boundaries():
    return (BlockBoundarySnapshot(
        heading_normalized="profit & loss", heading_row=1, rows=(5,),
        report_date_row=2, period_by_column=((2, P),)),)


def _labels():
    return (
        LabelRowSnapshot(row=1, raw_label="PROFIT & LOSS",
                         normalized_label="profit & loss", heading_styled=True),
        LabelRowSnapshot(row=2, raw_label="Report Date",
                         normalized_label="report date", heading_styled=False),
        LabelRowSnapshot(row=5, raw_label="Sales",
                         normalized_label="sales", heading_styled=False),
    )


def _pair(*, periods=(P,), observations=(), cap=None, sha=HASH,
          sheet="Data Sheet", boundaries=None, label_rows=None):
    """Mint a capability-bound snapshot+extraction pair (test helper)."""
    cap = _new_capability() if cap is None else cap
    snap = _mint_snapshot(
        workbook_sha256=sha, sheet_name=sheet, periods=tuple(periods),
        period_to_column=tuple((2, p) if len(periods) == 1 else (i + 2, p)
                               for i, p in enumerate(periods)),
        block_boundaries=_boundaries() if boundaries is None else boundaries,
        label_rows=_labels() if label_rows is None else label_rows,
        capability=cap,
    )
    ext = WorkbookExtraction(
        workbook_path="x", workbook_sha256=sha, sheet_name=sheet,
        periods=tuple(periods), observations=tuple(observations), warnings=(),
        blocks=(), snapshot=snap, _capability=cap,
    )
    return ext, snap, cap


def _assert_pm(excinfo, needle=None):
    assert isinstance(excinfo.value, MetricInputError)
    assert excinfo.value.code == "PROVENANCE_MISMATCH"
    if needle is not None:
        assert needle in excinfo.value.detail


# --- 1. A reader-produced / properly minted extraction accepts its snapshot ---


def test_minted_pair_accepted_and_validator_returns_bound_snapshot():
    ext, snap, _ = _pair(observations=[_obs()])
    assert ext.snapshot is snap
    assert validate_snapshot_provenance(ext, expected_workbook_sha256=HASH) is snap


def test_validator_rejects_wrong_expected_hash():
    ext, _, _ = _pair(observations=[_obs()])
    with pytest.raises(MetricInputError) as ei:
        validate_snapshot_provenance(ext, expected_workbook_sha256="f" * 64)
    _assert_pm(ei, "dataset identity")


# --- 2. Hand-constructed snapshot without capability is rejected ---


def test_hand_constructed_snapshot_without_capability_rejected():
    snap = ExtractionSnapshot(
        workbook_sha256=HASH, sheet_name="Data Sheet", periods=(P,),
        period_to_column=((2, P),), block_boundaries=_boundaries(),
        label_rows=_labels(),
    )  # _capability defaults to None
    cap = _new_capability()
    with pytest.raises(MetricInputError) as ei:
        WorkbookExtraction(
            workbook_path="x", workbook_sha256=HASH, sheet_name="Data Sheet",
            periods=(P,), observations=(), warnings=(), blocks=(),
            snapshot=snap, _capability=cap,
        )
    _assert_pm(ei, "capability")


def test_extraction_without_capability_rejected():
    _, snap, _ = _pair()
    with pytest.raises(MetricInputError) as ei:
        WorkbookExtraction(
            workbook_path="x", workbook_sha256=HASH, sheet_name="Data Sheet",
            periods=(P,), observations=(), warnings=(), blocks=(), snapshot=snap,
        )  # _capability defaults to None
    _assert_pm(ei, "no binding capability")


# --- 3. Same-visible-identity swap is rejected (D.1.2 regression guard) ---


def test_same_visible_identity_snapshot_swap_rejected():
    ext_a, snap_a, cap_a = _pair(observations=[_obs()])
    ext_b, snap_b, _cap_b = _pair(observations=[_obs()])  # identical visible fields
    assert snap_a.workbook_sha256 == snap_b.workbook_sha256 == ext_a.workbook_sha256
    assert snap_a.periods == snap_b.periods and snap_a.sheet_name == snap_b.sheet_name
    assert snap_a.block_boundaries == snap_b.block_boundaries
    assert snap_a.label_rows == snap_b.label_rows
    with pytest.raises(MetricInputError) as ei:
        WorkbookExtraction(
            workbook_path="x", workbook_sha256=HASH, sheet_name="Data Sheet",
            periods=(P,), observations=(), warnings=(), blocks=(),
            snapshot=snap_b, _capability=cap_a,
        )
    _assert_pm(ei, "capability")
    # and symmetrically, B cannot take A's snapshot
    with pytest.raises(MetricInputError):
        replace(ext_b, snapshot=snap_a)


# --- 4. dataclasses.replace() cannot launder a foreign snapshot ---


def test_replace_with_foreign_snapshot_rejected():
    ext_a, _, _ = _pair(observations=[_obs()])
    _ext_b, snap_b, _ = _pair(observations=[_obs()])
    with pytest.raises(MetricInputError) as ei:
        replace(ext_a, snapshot=snap_b)
    _assert_pm(ei, "capability")


# --- 5. Matching visible fields, different capability -> rejected ---


def test_snapshot_with_different_capability_rejected():
    ext_a, _, cap_a = _pair(observations=[_obs()])
    foreign = _mint_snapshot(
        workbook_sha256=HASH, sheet_name="Data Sheet", periods=(P,),
        period_to_column=((2, P),), block_boundaries=_boundaries(),
        label_rows=_labels(), capability=_new_capability(),
    )
    with pytest.raises(MetricInputError) as ei:
        replace(ext_a, snapshot=foreign)
    _assert_pm(ei, "capability")
    assert cap_a is not foreign._capability


# --- 6. Matching capability, mismatched hash/sheet/periods -> rejected ---


def test_matching_capability_mismatched_hash_rejected():
    cap = _new_capability()
    snap = _mint_snapshot(
        workbook_sha256="f" * 64, sheet_name="Data Sheet", periods=(P,),
        period_to_column=((2, P),), block_boundaries=(), label_rows=(),
        capability=cap,
    )
    with pytest.raises(MetricInputError) as ei:
        WorkbookExtraction(
            workbook_path="x", workbook_sha256=HASH, sheet_name="Data Sheet",
            periods=(P,), observations=(), warnings=(), blocks=(),
            snapshot=snap, _capability=cap,
        )
    _assert_pm(ei, "workbook hash")


def test_matching_capability_mismatched_sheet_rejected():
    cap = _new_capability()
    snap = _mint_snapshot(
        workbook_sha256=HASH, sheet_name="Other Sheet", periods=(P,),
        period_to_column=((2, P),), block_boundaries=(), label_rows=(),
        capability=cap,
    )
    with pytest.raises(MetricInputError) as ei:
        WorkbookExtraction(
            workbook_path="x", workbook_sha256=HASH, sheet_name="Data Sheet",
            periods=(P,), observations=(), warnings=(), blocks=(),
            snapshot=snap, _capability=cap,
        )
    _assert_pm(ei, "sheet")


def test_matching_capability_mismatched_periods_rejected():
    cap = _new_capability()
    snap = _mint_snapshot(
        workbook_sha256=HASH, sheet_name="Data Sheet", periods=(P2,),
        period_to_column=((2, P2),), block_boundaries=(), label_rows=(),
        capability=cap,
    )
    with pytest.raises(MetricInputError) as ei:
        WorkbookExtraction(
            workbook_path="x", workbook_sha256=HASH, sheet_name="Data Sheet",
            periods=(P,), observations=(), warnings=(), blocks=(),
            snapshot=snap, _capability=cap,
        )
    _assert_pm(ei, "periods")


# --- 7. Observation <-> snapshot inconsistencies -> PROVENANCE_MISMATCH ---


@pytest.mark.parametrize("bad_obs,needle", [
    (_obs(row=99), "not in snapshot block boundaries"),
    (_obs(raw="Wrong Label"), "does not match snapshot label row"),
    (_obs(column=9), "maps to"),
    (_obs(sheet="Other Sheet"), "source_sheet"),
    (_obs(block="balance sheet"), "not in snapshot block boundaries"),
])
def test_observation_inconsistencies_rejected(bad_obs, needle):
    with pytest.raises(MetricInputError) as ei:
        _pair(observations=[bad_obs])
    _assert_pm(ei, needle)


def test_consistent_observation_accepted():
    ext, snap, _ = _pair(observations=[_obs(), _obs(period=P)])
    assert ext.snapshot is snap


# --- 8. Deep immutability (independent of binding) ---


def test_deep_immutability():
    ext, snap, _ = _pair(observations=[_obs()])
    with pytest.raises(FrozenInstanceError):
        ext.periods = ()
    with pytest.raises(FrozenInstanceError):
        ext.snapshot = snap
    with pytest.raises(FrozenInstanceError):
        snap.periods = ()
    with pytest.raises(FrozenInstanceError):
        snap.workbook_sha256 = "f" * 64
    with pytest.raises(FrozenInstanceError):
        snap.block_boundaries[0].heading_row = 99
    with pytest.raises(FrozenInstanceError):
        snap.label_rows[0].raw_label = "tampered"
    with pytest.raises(TypeError):
        snap.periods[0] = P2
    with pytest.raises(TypeError):
        snap.label_rows[0] = snap.label_rows[1]


def test_no_mutable_collections_reachable_in_snapshot():
    _, snap, _ = _pair(observations=[_obs()])

    def audit(value):
        assert not isinstance(value, (dict, list, set, bytearray)), type(value)
        if isinstance(value, tuple):
            for item in value:
                audit(item)

    for value in (snap.periods, snap.period_to_column, snap.block_boundaries,
                  snap.label_rows, snap.block_boundaries[0].rows,
                  snap.block_boundaries[0].period_by_column):
        audit(value)


# --- 9. Closed error contract ---


def test_metric_input_error_rejects_unsupported_code():
    with pytest.raises(ValueError):
        MetricInputError("SOME_OTHER_CODE", "detail")


def test_metric_input_error_rejects_non_str_detail():
    with pytest.raises(TypeError):
        MetricInputError("PROVENANCE_MISMATCH", 123)  # type: ignore[arg-type]


def test_metric_input_error_shape():
    err = MetricInputError("PROVENANCE_MISMATCH", "check failed")
    assert isinstance(err, ValueError)
    assert err.code == "PROVENANCE_MISMATCH" and err.detail == "check failed"
    assert str(err) == "PROVENANCE_MISMATCH: check failed"


# --- 10. Structural validation: plain TypeError/ValueError, NOT MetricInputError ---


def test_structural_validation_errors_are_not_provenance_errors():
    # duplicate label rows
    with pytest.raises(ValueError) as ei:
        ExtractionSnapshot(
            workbook_sha256=HASH, sheet_name="Data Sheet", periods=(P,),
            period_to_column=((2, P),), block_boundaries=(),
            label_rows=_labels() + (_labels()[-1],),
        )
    assert not isinstance(ei.value, MetricInputError)
    # bool used as int row
    with pytest.raises(TypeError):
        LabelRowSnapshot(row=True, raw_label="x", normalized_label="x",  # type: ignore[arg-type]
                         heading_styled=False)
    # bool used as int column in a boundary
    with pytest.raises(TypeError):
        BlockBoundarySnapshot(
            heading_normalized="quarters", heading_row=1, rows=(),
            report_date_row=None, period_by_column=((True, P),),  # type: ignore[arg-type]
        )
    # uppercase / short hash
    with pytest.raises(ValueError):
        ExtractionSnapshot(
            workbook_sha256="F" * 64, sheet_name="Data Sheet", periods=(P,),
            period_to_column=((2, P),), block_boundaries=(), label_rows=(),
        )
    # period_to_column sequence != periods
    with pytest.raises(ValueError):
        ExtractionSnapshot(
            workbook_sha256=HASH, sheet_name="Data Sheet", periods=(P,),
            period_to_column=((2, P2),), block_boundaries=(), label_rows=(),
        )
    # nested boundary with invalid rows type
    with pytest.raises(TypeError):
        BlockBoundarySnapshot(
            heading_normalized="quarters", heading_row=1, rows=[1, 2],  # type: ignore[arg-type]
            report_date_row=None, period_by_column=(),
        )


# --- 11. Capability invisibility in public surface ---


def test_capability_absent_from_repr_and_equality():
    ext_a, snap_a, _ = _pair()
    ext_b, snap_b, _ = _pair()
    assert "_capability" not in repr(snap_a)
    assert "_capability" not in repr(ext_a)
    assert snap_a == snap_b  # equality is over content, not capability
    # Two independently minted pairs have different capability objects but
    # identical compared content, so they must be equal and have identical
    # reprs. This fails if _capability leaks into equality or repr (as a
    # compared field it would compare by identity; in repr the distinct
    # capability objects' addresses would make the reprs differ).
    assert ext_a == ext_b
    assert repr(ext_a) == repr(ext_b) and repr(snap_a) == repr(snap_b)


def test_capability_helpers_not_exported():
    import value_analyser.importer.snapshot as snap_mod

    assert "_mint_snapshot" not in snap_mod.__all__
    assert "_new_capability" not in snap_mod.__all__


# --- 12. Canonical registry: single source of truth, read-only ---


def test_registry_single_source_of_truth():
    assert reader_module.CANONICAL_CONCEPTS is labels_module.CANONICAL_CONCEPTS
    assert len(labels_module.CANONICAL_CONCEPTS) == 35
    assert labels_module.CANONICAL_CONCEPTS["sales"] == "Sales"
    assert reader_module.canonical_concept("sales", "Sales") == "Sales"
    assert labels_module.canonical_concept("sales", "Sales") == "Sales"


def test_registry_public_view_is_read_only():
    with pytest.raises(TypeError):
        labels_module.CANONICAL_CONCEPTS["sales"] = "Tampered"  # type: ignore[index]


# --- 13. Real-workbook snapshot regression ---


@pytest.mark.skipif(not REAL_WORKBOOK.exists(), reason="reference workbook not present")
def test_real_workbook_snapshot_regression():
    ext = extract_annual_workbook(REAL_WORKBOOK)
    snap = ext.snapshot
    assert snap.workbook_sha256 == (
        "2691ce5ccc4c7d0885a388c78c6d9e623dda8cf96760512933c7b748ea538922"
    )
    assert snap.workbook_sha256 == hashlib.sha256(
        REAL_WORKBOOK.read_bytes()).hexdigest()
    assert snap.workbook_sha256 == ext.workbook_sha256
    assert snap.sheet_name == "Data Sheet" == ext.sheet_name
    assert snap.periods == ext.periods == tuple(
        date(y, 3, 31) for y in range(2017, 2027))
    assert snap.period_to_column == tuple(
        (col, date(y, 3, 31)) for col, y in zip(range(2, 12), range(2017, 2027)))
    boundaries = {b.heading_normalized: b for b in snap.block_boundaries}
    assert {"profit & loss", "balance sheet", "cash flow:", "quarters"} <= set(boundaries)
    assert boundaries["quarters"].report_date_row is None
    assert boundaries["quarters"].period_by_column == ()
    for heading in ("profit & loss", "balance sheet", "cash flow:"):
        assert boundaries[heading].period_by_column == snap.period_to_column
        assert boundaries[heading].report_date_row is not None
    labels = {lr.row: lr for lr in snap.label_rows}
    bs = boundaries["balance sheet"]
    face_rows = [r for r in bs.rows
                 if labels[r].normalized_label == "face value"]
    assert len(face_rows) == 1  # Face value inside BALANCE SHEET boundaries
    for o in ext.observations:
        assert o.block in boundaries
        assert o.source_row in boundaries[o.block].rows
        assert labels[o.source_row].raw_label == o.source_label_raw
        assert dict(snap.period_to_column)[o.source_column] == o.period_end
    assert validate_snapshot_provenance(
        ext, expected_workbook_sha256=snap.workbook_sha256) is snap
    # two independent reads of the same file cannot swap snapshots
    ext2 = extract_annual_workbook(REAL_WORKBOOK)
    assert ext2.snapshot.workbook_sha256 == snap.workbook_sha256
    with pytest.raises(MetricInputError):
        replace(ext, snapshot=ext2.snapshot)
