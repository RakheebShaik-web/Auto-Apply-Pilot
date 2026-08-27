from __future__ import annotations

from typing import Protocol

from plaid_pilot.domain.models import Job


class DiscoveryAdapter(Protocol):
    source: str

    def discover(self) -> list[Job]: ...


class SubmissionAdapter(Protocol):
    supports_submission: bool

    def submit(self, job: Job, resume_path: str) -> str: ...


def normalize_indeed_job(payload: dict[str, object]) -> Job:
    """Normalize connector output. Connector payload is untrusted data."""
    required = ("id", "title", "company", "location", "description", "url")
    missing = [key for key in required if not isinstance(payload.get(key), str) or not str(payload[key]).strip()]
    if missing:
        raise ValueError(f"Indeed job missing fields: {', '.join(missing)}")
    return Job(
        source="indeed",
        external_id=str(payload["id"]),
        title=str(payload["title"]),
        company=str(payload["company"]),
        location=str(payload["location"]),
        description=str(payload["description"]),
        canonical_url=str(payload["url"]),
        metadata={"connector": "indeed"},
        source_supports_submission=False,
    )

