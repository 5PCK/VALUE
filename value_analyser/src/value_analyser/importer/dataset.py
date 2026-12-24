"""Dataset model and import assertions for VALUE (Phase 3a, Task 4).

Implements the frozen Task 4 Final Specification: immutable dataset
versions with closed assertion enums, the §3.6 basis-downgrade rule,
exact identity construction (§6(a)), and the single pre-registered
NALCO assertion (basis per D-1/Addendum §3.6; unit per D-7/§3.7).

Scope is deliberately narrow: this module holds values and validates
them. It performs no I/O, no SQLite persistence (later storage task),
no import orchestration, no workbook extraction, and no metric or
reconciliation calculation. Dataset IDs are opaque strings supplied
by callers; none are generated here.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

__all__ = [
    "BASIS_ASSERTION_DOWNGRADED",
    "PRE_REGISTERED_PROVENANCE",
    "AssertedUnit",
    "BasisVerificationStatus",
    "DatasetAssertions",
    "DatasetStatus",
    "DatasetValidationError",
    "DatasetVersion",
    "StatementBasis",
    "pre_registered_assertion",
]

BASIS_ASSERTION_DOWNGRADED = "BASIS_ASSERTION_DOWNGRADED"
PRE_REGISTERED_PROVENANCE = "PRE_REGISTERED:D-7+ADDENDUM-3.7"

_FROZEN_DICTIONARY_VERSION = "MD-VALUE v1.2"
_CONFIRMED_UNIT = "INR_CRORE"
_SHA256_RE = re.compile(r"[0-9a-f]{64}")

_NALCO_WORKBOOK_SHA256 = (
    "2691ce5ccc4c7d0885a388c78f6d9e623dda8cf96760512933c7b748ea538922"
)
_NALCO_EVIDENCE_REFERENCE = "docs/research/D1_STATEMENT_BASIS_INVESTIGATION.md"
_NALCO_EVIDENCE_SCOPE = "FY2017–FY2026 annual"


class StatementBasis(Enum):
    STANDALONE = "STANDALONE"
    CONSOLIDATED = "CONSOLIDATED"
    UNKNOWN = "UNKNOWN"


class BasisVerificationStatus(Enum):
    VERIFIED = "VERIFIED"
    UNVERIFIED = "UNVERIFIED"
    DISPUTED = "DISPUTED"


class DatasetStatus(Enum):
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


class AssertedUnit:
    """Permitted asserted-unit values (unit is a plain str or None).

    The only supported non-None value is ``INR_CRORE``, valid only as
    an explicit operator-confirmed assertion. ``None`` is the
    unconfirmed state (U2) — no invented enum token exists.
    """

    INR_CRORE = _CONFIRMED_UNIT


class DatasetValidationError(ValueError):
    """Invalid dataset assertion/record. Carries a stable ``code``."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}" if detail else code)


def _require_sha256(field_name: str, value: object) -> str:
    if not isinstance(value, str) or _SHA256_RE.fullmatch(value) is None:
        raise DatasetValidationError(
            f"INVALID_{field_name.upper()}",
            f"{field_name} must be exactly 64 lowercase hexadecimal "
            f"characters, got {value!r}",
        )
    return value


def _require_non_empty_str(field_name: str, value: object) -> str:
    if not isinstance(value, str) or value == "":
        raise DatasetValidationError(
            "EMPTY_REQUIRED_FIELD", f"{field_name} must be a non-empty string"
        )
    return value


@dataclass(frozen=True)
class DatasetAssertions:
    """Operator-supplied assertion bundle (basis fields + unit + provenance)."""

    statement_basis: StatementBasis
    basis_verification_status: BasisVerificationStatus
    evidence_scope: str
    evidence_reference: str
    asserted_unit: str | None  # None = unconfirmed (U2); else "INR_CRORE"
    assertion_provenance: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.statement_basis, StatementBasis):
            raise DatasetValidationError(
                "INVALID_STATEMENT_BASIS",
                f"statement_basis must be a StatementBasis, got {self.statement_basis!r}",
            )
        if not isinstance(self.basis_verification_status, BasisVerificationStatus):
            raise DatasetValidationError(
                "INVALID_BASIS_VERIFICATION_STATUS",
                "basis_verification_status must be a BasisVerificationStatus, "
                f"got {self.basis_verification_status!r}",
            )
        for name in ("evidence_scope", "evidence_reference", "assertion_provenance"):
            if not isinstance(getattr(self, name), str):
                raise DatasetValidationError(
                    "INVALID_TYPE", f"{name} must be a string"
                )
        if self.asserted_unit is not None and (
            not isinstance(self.asserted_unit, str)
            or self.asserted_unit != _CONFIRMED_UNIT
        ):
            raise DatasetValidationError(
                "INVALID_UNIT",
                f"asserted_unit must be None (unconfirmed) or "
                f"{_CONFIRMED_UNIT!r}, got {self.asserted_unit!r}",
            )


@dataclass(frozen=True, kw_only=True)
class DatasetVersion:
    """One immutable dataset version (Addendum §6 `datasets` row, in memory).

    Validation (V1–V11 of the Task 4 specification) runs at
    construction. The sole permitted transformation is the §3.6
    downgrade: VERIFIED with empty/whitespace-only evidence is stored
    as UNVERIFIED with the model-generated
    ``BASIS_ASSERTION_DOWNGRADED`` warning; the original evidence
    reference string is preserved verbatim.
    """

    dataset_version_id: str
    workbook_filename: str
    workbook_sha256: str
    importer_version: str
    dictionary_version: str
    dictionary_sha256: str
    asserted_unit: str | None
    statement_basis: StatementBasis
    basis_verification_status: BasisVerificationStatus
    evidence_scope: str = ""
    evidence_reference: str = ""
    assertion_provenance: str = ""
    assertion_warnings: tuple[str, ...] = field(default=(), init=False, repr=False)
    import_timestamp_utc: datetime
    status: DatasetStatus = DatasetStatus.ACCEPTED
    rejection_reason: str | None = None
    supersedes_dataset_version_id: str | None = None

    def __post_init__(self) -> None:
        # V1 — closed enums.
        if not isinstance(self.statement_basis, StatementBasis):
            raise DatasetValidationError(
                "INVALID_STATEMENT_BASIS",
                f"statement_basis must be a StatementBasis, got {self.statement_basis!r}",
            )
        if not isinstance(self.basis_verification_status, BasisVerificationStatus):
            raise DatasetValidationError(
                "INVALID_BASIS_VERIFICATION_STATUS",
                "basis_verification_status must be a BasisVerificationStatus, "
                f"got {self.basis_verification_status!r}",
            )
        if not isinstance(self.status, DatasetStatus):
            raise DatasetValidationError(
                "INVALID_DATASET_STATUS",
                f"status must be a DatasetStatus, got {self.status!r}",
            )
        # V2 — hashes: exactly 64 lowercase hex, no normalization (U5b).
        _require_sha256("workbook_sha256", self.workbook_sha256)
        _require_sha256("dictionary_sha256", self.dictionary_sha256)
        # V3 — frozen dictionary version.
        if (
            type(self.dictionary_version) is not str
            or self.dictionary_version != _FROZEN_DICTIONARY_VERSION
        ):
            raise DatasetValidationError(
                "UNSUPPORTED_DICTIONARY_VERSION",
                f"dictionary_version must be {_FROZEN_DICTIONARY_VERSION!r}, "
                f"got {self.dictionary_version!r}",
            )
        # V4 — required non-empty strings; text fields must be str.
        _require_non_empty_str("dataset_version_id", self.dataset_version_id)
        _require_non_empty_str("importer_version", self.importer_version)
        _require_non_empty_str("workbook_filename", self.workbook_filename)
        for name in ("evidence_scope", "evidence_reference", "assertion_provenance"):
            if not isinstance(getattr(self, name), str):
                raise DatasetValidationError(
                    "INVALID_TYPE", f"{name} must be a string"
                )
        if self.supersedes_dataset_version_id is not None:
            _require_non_empty_str(
                "supersedes_dataset_version_id", self.supersedes_dataset_version_id
            )
        # V5 — timestamp: aware and exactly zero UTC offset (U3).
        ts = self.import_timestamp_utc
        if not isinstance(ts, datetime) or ts.tzinfo is None or ts.utcoffset() != timedelta(0):
            raise DatasetValidationError(
                "INVALID_TIMESTAMP",
                "import_timestamp_utc must be a timezone-aware datetime with "
                f"zero UTC offset, got {ts!r}",
            )
        # V7 — unit: None (unconfirmed) or INR_CRORE only; None never ACCEPTED (U2).
        if self.asserted_unit is not None and (
            not isinstance(self.asserted_unit, str)
            or self.asserted_unit != _CONFIRMED_UNIT
        ):
            raise DatasetValidationError(
                "INVALID_UNIT",
                f"asserted_unit must be None (unconfirmed) or "
                f"{_CONFIRMED_UNIT!r}, got {self.asserted_unit!r}",
            )
        # V9 — status/reason mutual exclusion (before V7's ACCEPTED check so a
        # REJECTED record's reason requirement is reported precisely).
        if self.status is DatasetStatus.ACCEPTED:
            if self.rejection_reason is not None:
                raise DatasetValidationError(
                    "REASON_ON_ACCEPTED",
                    "rejection_reason must be None for an ACCEPTED dataset",
                )
        else:
            if not isinstance(self.rejection_reason, str) or self.rejection_reason == "":
                raise DatasetValidationError(
                    "MISSING_REJECTION_REASON",
                    "rejection_reason must be a non-empty string for a REJECTED dataset",
                )
        if self.asserted_unit is None and self.status is DatasetStatus.ACCEPTED:
            raise DatasetValidationError(
                "UNIT_NOT_CONFIRMED_FOR_ACCEPTED",
                "an unconfirmed unit (asserted_unit=None) cannot be an "
                "ACCEPTED dataset; record it as a REJECTED attempt",
            )
        # V6 — §3.6 downgrade (U5): VERIFIED + empty/whitespace-only evidence.
        # The warning is model-generated only (init=False); the original
        # evidence string is preserved verbatim.
        if (
            self.basis_verification_status is BasisVerificationStatus.VERIFIED
            and self.evidence_reference.strip() == ""
        ):
            object.__setattr__(
                self, "basis_verification_status", BasisVerificationStatus.UNVERIFIED
            )
            object.__setattr__(
                self, "assertion_warnings", (BASIS_ASSERTION_DOWNGRADED,)
            )

    def identity_key(self) -> tuple:
        """Exact §6(a) identity tuple (Task 4 freeze §4). No normalization."""
        return (
            self.workbook_sha256,
            self.statement_basis.value,
            self.basis_verification_status.value,  # post-downgrade value
            self.evidence_scope,
            self.evidence_reference,  # verbatim
            self.asserted_unit,
            self.dictionary_version,
            self.dictionary_sha256,
            self.importer_version,
        )

    @property
    def is_accepted(self) -> bool:
        return self.status is DatasetStatus.ACCEPTED


def pre_registered_assertion(workbook_sha256: str) -> DatasetAssertions | None:
    """The single approved pre-registered assertion, exact-hash keyed.

    Basis bundle per D-1 / Addendum §3.6; working unit ``INR_CRORE``
    per D-7 / §3.7 for this exact workbook only. Returns ``None`` for
    any other hash — assertions are never inferred for other files.
    """
    if type(workbook_sha256) is not str or workbook_sha256 != _NALCO_WORKBOOK_SHA256:
        return None
    return DatasetAssertions(
        statement_basis=StatementBasis.STANDALONE,
        basis_verification_status=BasisVerificationStatus.VERIFIED,
        evidence_scope=_NALCO_EVIDENCE_SCOPE,
        evidence_reference=_NALCO_EVIDENCE_REFERENCE,
        asserted_unit=_CONFIRMED_UNIT,
        assertion_provenance=PRE_REGISTERED_PROVENANCE,
    )
