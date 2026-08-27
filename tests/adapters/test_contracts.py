from __future__ import annotations

from plaid_pilot.adapters.indeed import IndeedDiscovery


def test_indeed_discovery_normalizes_jobs_and_disables_submission() -> None:
    adapter = IndeedDiscovery(lambda: [{
        "id": "job-1", "title": "Quant Developer", "company": "Firm",
        "location": "Mumbai", "description": "Python market data",
        "url": "https://indeed.example/job-1",
    }])

    jobs = adapter.discover()

    assert jobs[0].source == "indeed"
    assert jobs[0].source_supports_submission is False
    assert adapter.supports_submission is False

