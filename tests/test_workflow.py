from __future__ import annotations

from pathlib import Path

from plaid_pilot.adapters.fakes import FakeDiscovery, FakeSubmitter, sample_candidate, sample_jobs
from plaid_pilot.config import load_config
from plaid_pilot.services.workflow import Workflow
from plaid_pilot.storage.repository import Repository


def test_dry_run_creates_tailored_records_and_never_submits(tmp_path: Path) -> None:
    config = load_config(Path("config/example.toml"))
    repository = Repository(tmp_path / "pilot.sqlite3")
    submitter = FakeSubmitter()
    workflow = Workflow(config, repository, FakeDiscovery(sample_jobs()), submitter, tmp_path / "artifacts")

    first = workflow.run(sample_candidate())
    second = workflow.run(sample_candidate())

    assert first.tailored >= 1
    assert submitter.submissions == []
    assert second.duplicates == len(sample_jobs())
    assert repository.counts()["artifacts"] == first.tailored

