"""Focused tests for the dataset model and import assertions (Task 4).

Covers the frozen Task 4 test matrix: A1-A9 (Addendum-required),
U1-U11 (decisions), B1-B12 (defensive), W1-W5 (downgrade-warning
integrity), plus the Python 3.11 import/construction test. Synthetic
values only; the NALCO SHA-256 is used as a literal (workbook unread).
"""

from dataclasses import FrozenInstanceError
from datetime import datetime, timedelta, timezone

import pytest

from value_analyser.importer.dataset import (
    BASIS_ASSERTION_DOWNGRADED,
    PRE_REGISTERED_PROVENANCE,
    BasisVerificationStatus,
    DatasetAssertions,
    DatasetStatus,
    DatasetValidationError,
    DatasetVersion,
    StatementBasis,
    pre_registered_assertion,
)

NALCO_HASH = "2691ce5ccc4c7d0885a388c78f6d9e623dda8cf96760512933c7b748ea538922"
HASH_A = "a" * 64
HASH_B = "b" * 64
DICT_HASH = "0123456789abcdef" * 4
TS = datetime(2026, 12, 24, 10, 30, tzinfo=timezone.utc)


def make(**over):
    kw = dict(
        dataset_version_id="ds-1",
        workbook_filename="Natl. Aluminium.xlsx",
        workbook_sha256=HASH_A,
        importer_version="0.1.0",
        dictionary_version="MD-VALUE v1.2",
        dictionary_sha256=DICT_HASH,
        asserted_unit="INR_CRORE",
        statement_basis=StatementBasis.STANDALONE,
        basis_verification_status=BasisVerificationStatus.UNVERIFIED,
        evidence_scope="",
        evidence_reference="",
        assertion_provenance="",
        import_timestamp_utc=TS,
    )
    kw.update(over)
    return DatasetVersion(**kw)


# --- import / construction sanity (Python 3.11) ---------------------------------


def test_module_imports_and_dataclass_is_constructible():
    v = make()
    assert v.is_accepted
    assert v.assertion_warnings == ()


# --- A: Addendum-required --------------------------------------------------------


def test_a1_identical_identity_equal_keys():
    assert make().identity_key() == make().identity_key()


def test_a2_changed_workbook_hash_different_key():
    assert make().identity_key() != make(workbook_sha256=HASH_B).identity_key()


@pytest.mark.parametrize(
    "over",
    [
        dict(statement_basis=StatementBasis.CONSOLIDATED),
        dict(basis_verification_status=BasisVerificationStatus.DISPUTED),
        dict(evidence_scope="FY2020 annual"),
        dict(evidence_reference="doc-1"),
        dict(asserted_unit=None, status=DatasetStatus.REJECTED, rejection_reason="unit"),
    ],
)
def test_a3_changed_assertion_different_key(over):
    assert make().identity_key() != make(**over).identity_key()


def test_a4_changed_importer_version_different_key():
    assert make().identity_key() != make(importer_version="0.2.0").identity_key()


@pytest.mark.parametrize(
    "over",
    [dict(dictionary_sha256=HASH_B), dict(workbook_sha256=HASH_B)],
)
def test_a5_changed_dictionary_or_workbook_different_key(over):
    assert make().identity_key() != make(**over).identity_key()


def test_a6_filename_not_in_identity():
    assert make(workbook_filename="other name.xlsx").identity_key() == make().identity_key()


def test_a7_timestamp_not_in_identity():
    later = TS + timedelta(days=30)
    assert make(import_timestamp_utc=later).identity_key() == make().identity_key()


def test_a8_verified_without_evidence_downgraded_with_warning():
    v = make(basis_verification_status=BasisVerificationStatus.VERIFIED, evidence_reference="")
    assert v.basis_verification_status is BasisVerificationStatus.UNVERIFIED
    assert v.assertion_warnings == (BASIS_ASSERTION_DOWNGRADED,)


def test_a9_pre_registered_nalco_assertion_exact():
    bundle = pre_registered_assertion(NALCO_HASH)
    assert bundle is not None
    assert bundle.statement_basis is StatementBasis.STANDALONE
    assert bundle.basis_verification_status is BasisVerificationStatus.VERIFIED
    assert bundle.evidence_scope == "FY2017–FY2026 annual"
    assert bundle.evidence_reference == "docs/research/D1_STATEMENT_BASIS_INVESTIGATION.md"
    assert bundle.asserted_unit == "INR_CRORE"
    assert bundle.assertion_provenance == "PRE_REGISTERED:D-7+ADDENDUM-3.7"
    assert PRE_REGISTERED_PROVENANCE == "PRE_REGISTERED:D-7+ADDENDUM-3.7"
    # No other workbook inherits it.
    assert pre_registered_assertion(HASH_A) is None
    assert pre_registered_assertion(NALCO_HASH.upper()) is None
    assert pre_registered_assertion("") is None


# --- U decisions ------------------------------------------------------------------


def test_u1_later_verification_new_version_old_unchanged():
    v1 = make(basis_verification_status=BasisVerificationStatus.UNVERIFIED)
    v2 = make(
        dataset_version_id="ds-2",
        basis_verification_status=BasisVerificationStatus.VERIFIED,
        evidence_reference="docs/research/D1_STATEMENT_BASIS_INVESTIGATION.md",
        evidence_scope="FY2017–FY2026 annual",
        supersedes_dataset_version_id=v1.dataset_version_id,
    )
    assert v1.identity_key() != v2.identity_key()
    assert v1.basis_verification_status is BasisVerificationStatus.UNVERIFIED
    assert v2.supersedes_dataset_version_id == "ds-1"
    assert v2.is_accepted


def test_u2_unconfirmed_unit_never_accepted():
    with pytest.raises(DatasetValidationError):
        make(asserted_unit=None, status=DatasetStatus.ACCEPTED)
    rejected = make(
        asserted_unit=None, status=DatasetStatus.REJECTED,
        rejection_reason="unit not confirmed by operator",
    )
    assert rejected.status is DatasetStatus.REJECTED and not rejected.is_accepted
    with pytest.raises(DatasetValidationError):
        make(asserted_unit="INR_LAKH")
    with pytest.raises(DatasetValidationError):
        make(asserted_unit="inr_crore")


def test_u3_timestamp_must_be_zero_offset_utc():
    with pytest.raises(DatasetValidationError):
        make(import_timestamp_utc=datetime(2026, 1, 1, 10, 0))  # naive
    with pytest.raises(DatasetValidationError):
        make(import_timestamp_utc=datetime(
            2026, 1, 1, 10, 0, tzinfo=timezone(timedelta(hours=5, minutes=30))))
    assert make(import_timestamp_utc=datetime(
        2026, 1, 1, 10, 0, tzinfo=timezone.utc)).import_timestamp_utc.hour == 10


def test_u4_opaque_ids_accepted_verbatim():
    assert make(dataset_version_id="anything-at-all_123").dataset_version_id == "anything-at-all_123"
    with pytest.raises(DatasetValidationError):
        make(dataset_version_id="")


def test_u5_whitespace_only_evidence_downgrades_but_preserved():
    v = make(basis_verification_status=BasisVerificationStatus.VERIFIED,
             evidence_reference="   ")
    assert v.basis_verification_status is BasisVerificationStatus.UNVERIFIED
    assert v.evidence_reference == "   "  # verbatim, unmodified
    assert v.assertion_warnings == (BASIS_ASSERTION_DOWNGRADED,)


@pytest.mark.parametrize("bad", ["A" * 64, "a" * 63, "a" * 65, "g" * 64, "", 123, None])
def test_u5b_hash_format_strict_lowercase_64(bad):
    with pytest.raises(DatasetValidationError):
        make(workbook_sha256=bad)
    with pytest.raises(DatasetValidationError):
        make(dictionary_sha256=bad)


def test_u6_unknown_plus_verified_permitted():
    v = make(statement_basis=StatementBasis.UNKNOWN,
             basis_verification_status=BasisVerificationStatus.VERIFIED,
             evidence_reference="some-investigation")
    assert v.basis_verification_status is BasisVerificationStatus.VERIFIED
    assert v.assertion_warnings == ()


def test_u7_rejected_records_distinct_and_never_accepted():
    r1 = make(dataset_version_id="rej-1", status=DatasetStatus.REJECTED,
              rejection_reason="structural", asserted_unit=None)
    r2 = make(dataset_version_id="rej-2", status=DatasetStatus.REJECTED,
              rejection_reason="structural", asserted_unit=None)
    assert not r1.is_accepted and not r2.is_accepted
    assert r1.dataset_version_id != r2.dataset_version_id
    # Identity may coincide; acceptance does not transfer.
    assert r1.identity_key() == r2.identity_key()
    assert make().is_accepted


def test_u8_branching_supersession_permitted():
    a = make(dataset_version_id="ds-a")
    b = make(dataset_version_id="ds-b", supersedes_dataset_version_id="ds-a",
             workbook_sha256=HASH_B)
    c = make(dataset_version_id="ds-c", supersedes_dataset_version_id="ds-a",
             importer_version="9.9.9")
    assert a.supersedes_dataset_version_id is None
    assert b.supersedes_dataset_version_id == c.supersedes_dataset_version_id == "ds-a"


def test_u10_evidence_scope_in_identity_byte_for_byte():
    base = make(evidence_scope="FY2017–FY2026 annual")
    assert base.identity_key() != make(evidence_scope="FY2017–FY2026 annual ").identity_key()
    assert base.identity_key() != make(evidence_scope="").identity_key()


def test_u11_provenance_excluded_from_identity():
    assert make(assertion_provenance="op-flag").identity_key() == make(
        assertion_provenance="config-file").identity_key()
    assert make(assertion_provenance="").identity_key() == make(
        assertion_provenance="anything").identity_key()


# --- B defensive -------------------------------------------------------------------


def test_b1_valid_construction_round_trip():
    v = make(evidence_scope="FY2017–FY2026 annual", assertion_provenance="cli",
             supersedes_dataset_version_id="prev")
    assert v.workbook_filename == "Natl. Aluminium.xlsx"
    assert v.evidence_scope == "FY2017–FY2026 annual"
    assert v.supersedes_dataset_version_id == "prev"
    assert v.import_timestamp_utc == TS


@pytest.mark.parametrize("field", ["dataset_version_id", "importer_version", "workbook_filename"])
def test_b2_empty_required_fields_rejected(field):
    with pytest.raises(DatasetValidationError):
        make(**{field: ""})


def test_b3_dictionary_version_must_be_frozen():
    with pytest.raises(DatasetValidationError):
        make(dictionary_version="MD-VALUE v1.1")
    with pytest.raises(DatasetValidationError):
        make(dictionary_version="")


@pytest.mark.parametrize(
    "field,bad",
    [
        ("statement_basis", "STANDALONE"),
        ("statement_basis", "MERGED"),
        ("basis_verification_status", "verified"),
        ("status", "ACCEPTED"),
    ],
)
def test_b4_enum_values_must_be_enum_members(field, bad):
    with pytest.raises(DatasetValidationError):
        make(**{field: bad})


def test_b5_disputed_preserved_with_and_without_evidence():
    for ev in ("", "doc-x"):
        v = make(basis_verification_status=BasisVerificationStatus.DISPUTED,
                 evidence_reference=ev)
        assert v.basis_verification_status is BasisVerificationStatus.DISPUTED
        assert v.evidence_reference == ev
        assert v.assertion_warnings == ()


def test_b6_unknown_basis_and_unverified_with_evidence_valid():
    v = make(statement_basis=StatementBasis.UNKNOWN,
             basis_verification_status=BasisVerificationStatus.UNVERIFIED,
             evidence_reference="partial")
    assert v.statement_basis is StatementBasis.UNKNOWN
    assert v.assertion_warnings == ()


def test_b7_status_reason_mutual_exclusion():
    with pytest.raises(DatasetValidationError):
        make(status=DatasetStatus.REJECTED)  # no reason
    with pytest.raises(DatasetValidationError):
        make(status=DatasetStatus.REJECTED, rejection_reason="")
    with pytest.raises(DatasetValidationError):
        make(status=DatasetStatus.ACCEPTED, rejection_reason="why?")


def test_b8_frozen_instance():
    v = make()
    with pytest.raises(FrozenInstanceError):
        v.workbook_sha256 = HASH_B


def test_b9_id_status_supersedes_do_not_affect_key():
    base = make()
    assert base.identity_key() == make(dataset_version_id="other").identity_key()
    assert base.identity_key() == make(
        supersedes_dataset_version_id="prev").identity_key()
    rejected = make(status=DatasetStatus.REJECTED, rejection_reason="x",
                    asserted_unit=None)
    # Status/reason themselves excluded; unit=None differs by design (U2).
    assert rejected.identity_key() != base.identity_key()  # differs only via unit


def test_b10_verified_with_evidence_no_warning():
    v = make(basis_verification_status=BasisVerificationStatus.VERIFIED,
             evidence_reference="doc-42")
    assert v.basis_verification_status is BasisVerificationStatus.VERIFIED
    assert v.assertion_warnings == ()


def test_b11_evidence_compared_byte_for_byte():
    assert make(evidence_reference="doc.pdf").identity_key() != make(
        evidence_reference="doc.pdf ").identity_key()


def test_b12_clean_construction_no_warnings():
    assert make().assertion_warnings == ()


# --- W warning integrity ------------------------------------------------------------


def test_w1_warnings_field_is_init_disabled():
    with pytest.raises(TypeError):
        make(assertion_warnings=(BASIS_ASSERTION_DOWNGRADED,))


def test_w2_downgrade_on_empty_evidence():
    v = make(basis_verification_status=BasisVerificationStatus.VERIFIED,
             evidence_reference="")
    assert v.assertion_warnings == (BASIS_ASSERTION_DOWNGRADED,)
    assert v.basis_verification_status is BasisVerificationStatus.UNVERIFIED
    assert v.identity_key()[2] == "UNVERIFIED"
    assert v.evidence_reference == ""
    assert BASIS_ASSERTION_DOWNGRADED not in v.identity_key()


def test_w3_downgrade_whitespace_preserved_verbatim():
    v = make(basis_verification_status=BasisVerificationStatus.VERIFIED,
             evidence_reference="\t ")
    assert v.evidence_reference == "\t "
    assert v.assertion_warnings == (BASIS_ASSERTION_DOWNGRADED,)


def test_w4_verified_with_evidence_no_warning():
    v = make(basis_verification_status=BasisVerificationStatus.VERIFIED,
             evidence_reference="evidence-doc")
    assert v.assertion_warnings == ()


def test_w5_no_downgrade_no_warning_for_other_statuses():
    for status in (BasisVerificationStatus.UNVERIFIED, BasisVerificationStatus.DISPUTED):
        v = make(basis_verification_status=status, evidence_reference="")
        assert v.assertion_warnings == ()
        assert v.basis_verification_status is status


# --- assertions bundle ---------------------------------------------------------------


def test_assertions_bundle_validation():
    bundle = DatasetAssertions(
        statement_basis=StatementBasis.CONSOLIDATED,
        basis_verification_status=BasisVerificationStatus.UNVERIFIED,
        evidence_scope="", evidence_reference="",
        asserted_unit=None, assertion_provenance="flag",
    )
    assert bundle.asserted_unit is None
    with pytest.raises(DatasetValidationError):
        DatasetAssertions(
            statement_basis="CONSOLIDATED",
            basis_verification_status=BasisVerificationStatus.UNVERIFIED,
            evidence_scope="", evidence_reference="", asserted_unit=None,
        )
    with pytest.raises(DatasetValidationError):
        DatasetAssertions(
            statement_basis=StatementBasis.UNKNOWN,
            basis_verification_status=BasisVerificationStatus.UNVERIFIED,
            evidence_scope="", evidence_reference="", asserted_unit="USD",
        )


def test_identity_key_exact_tuple_shape():
    v = make(evidence_scope="S", evidence_reference="E", assertion_provenance="P")
    key = v.identity_key()
    assert key == (
        HASH_A, "STANDALONE", "UNVERIFIED", "S", "E", "INR_CRORE",
        "MD-VALUE v1.2", DICT_HASH, "0.1.0",
    )
    assert len(key) == 9
    assert "P" not in key


# --- C1-C3 independent-review corrections --------------------------------------


class _FakeUnit:
    """Non-string whose equality claims to equal "INR_CRORE"."""

    def __eq__(self, other):
        return other == "INR_CRORE"

    def __repr__(self):
        return "<FakeUnit>"


@pytest.mark.parametrize(
    "bad",
    [
        HASH_A + "\n",
        HASH_A + "\r\n",
        "A" * 64,
        "a" * 63,
        "a" * 65,
    ],
)
@pytest.mark.parametrize("field", ["workbook_sha256", "dictionary_sha256"])
def test_c1_hash_trailing_newline_and_format_strict(field, bad):
    with pytest.raises(DatasetValidationError):
        make(**{field: bad})


@pytest.mark.parametrize("field", ["workbook_sha256", "dictionary_sha256"])
def test_c1_valid_64_lowercase_hash_accepted(field):
    assert getattr(make(**{field: HASH_A}), field) == HASH_A


def test_c2_fake_unit_rejected_by_both_classes():
    fake = _FakeUnit()
    assert fake == "INR_CRORE"  # sanity: custom equality really returns True
    with pytest.raises(DatasetValidationError):
        make(asserted_unit=fake)
    with pytest.raises(DatasetValidationError):
        DatasetAssertions(
            statement_basis=StatementBasis.UNKNOWN,
            basis_verification_status=BasisVerificationStatus.UNVERIFIED,
            evidence_scope="", evidence_reference="", asserted_unit=fake,
        )


def test_c2_genuine_unit_and_none_accepted():
    assert make(asserted_unit="INR_CRORE").asserted_unit == "INR_CRORE"
    rejected = make(
        asserted_unit=None, status=DatasetStatus.REJECTED, rejection_reason="x"
    )
    assert rejected.asserted_unit is None


@pytest.mark.parametrize(
    "bad",
    [None, 123, b"2691ce5ccc4c7d0885a388c78f6d9e623dda8cf96760512933c7b748ea538922", ["x"], "", NALCO_HASH.upper(), HASH_A],
)
def test_c3_pre_registered_only_exact_hash(bad):
    assert pre_registered_assertion(bad) is None


def test_c3_pre_registered_exact_hash_returns_bundle():
    bundle = pre_registered_assertion(NALCO_HASH)
    assert bundle is not None
    assert bundle.assertion_provenance == PRE_REGISTERED_PROVENANCE


# --- C5-C6 final type-safety corrections ------------------------------------------


class _FakeDictionaryVersion:
    """Non-string whose equality claims to equal "MD-VALUE v1.2"."""

    def __eq__(self, other):
        return other == "MD-VALUE v1.2"

    def __repr__(self):
        return "<FakeDictionaryVersion>"


class _EvilStr(str):
    """str subclass whose overridden equality claims to match any hash."""

    def __eq__(self, other):
        return True

    def __hash__(self):
        return super().__hash__()


def test_c5_fake_dictionary_version_rejected():
    fake = _FakeDictionaryVersion()
    assert fake == "MD-VALUE v1.2"  # sanity: custom equality returns True
    with pytest.raises(DatasetValidationError):
        make(dictionary_version=fake)


def test_c6_str_subclass_equality_trick_returns_none():
    evil = _EvilStr("not-the-nalco-hash")
    assert evil == NALCO_HASH  # sanity: overridden equality claims a match
    assert pre_registered_assertion(evil) is None
    # Exact text in a subclass is also not an ordinary string: rejected too.
    assert pre_registered_assertion(_EvilStr(NALCO_HASH)) is None
