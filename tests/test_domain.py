from __future__ import annotations

from plaid_pilot.domain.models import Job, SubmissionMode


def test_job_fingerprint_normalizes_company_title_and_location() -> None:
    first = Job(
        source="indeed",
        external_id=None,
        title=" Quant Developer ",
        company="Acme Capital, Inc.",
        location="Bengaluru, Karnataka",
        description="Build execution systems.",
        canonical_url="https://example.test/jobs/1?utm_source=x",
    )
    second = Job(
        source="other",
        external_id=None,
        title="quant developer",
        company="ACME CAPITAL INC",
        location="Bengaluru Karnataka",
        description="Different copy.",
        canonical_url="https://other.test/opening",
    )

    assert first.fingerprint == second.fingerprint
    assert SubmissionMode("dry_run") is SubmissionMode.DRY_RUN
