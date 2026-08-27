from __future__ import annotations

from pathlib import Path

from plaid_pilot.domain.models import Job
from plaid_pilot.storage.repository import Repository


def make_job(url: str = "https://example.test/jobs/1") -> Job:
    return Job(
        source="indeed",
        external_id="indeed-1",
        title="Quant Developer",
        company="Acme Capital",
        location="Pune",
        description="Python execution systems",
        canonical_url=url,
    )


def test_ingestion_detects_external_id_url_and_fingerprint_duplicates(tmp_path: Path) -> None:
    repository = Repository(tmp_path / "pilot.sqlite3")
    first = repository.ingest_job(make_job())
    duplicate = repository.ingest_job(make_job("https://different.test/role"))

    assert first.is_duplicate is False
    assert duplicate.is_duplicate is True
    assert duplicate.job_id == first.job_id


def test_application_artifacts_and_events_remain_queryable(tmp_path: Path) -> None:
    repository = Repository(tmp_path / "pilot.sqlite3")
    job_id = repository.ingest_job(make_job()).job_id
    application_id = repository.create_application(job_id, "idem-1", "tailored")
    repository.save_artifact(application_id, "resume", "abc", "resume.md", "{}")
    repository.audit("artifact_saved", application_id=application_id, details={"kind": "resume"})

    history = repository.application_history(application_id)

    assert history["application"]["status"] == "tailored"
    assert history["artifacts"][0]["kind"] == "resume"
    assert history["events"][0]["event_type"] == "artifact_saved"
