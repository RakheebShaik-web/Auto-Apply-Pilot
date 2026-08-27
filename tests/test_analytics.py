from __future__ import annotations

from pathlib import Path

from plaid_pilot.services.analytics import analytics
from plaid_pilot.storage.repository import Repository


def test_analytics_returns_reconcilable_counts(tmp_path: Path) -> None:
    report = analytics(Repository(tmp_path / "pilot.sqlite3"))

    assert report["counts"] == {"jobs": 0, "applications": 0, "artifacts": 0, "audit_events": 0}
    assert report["by_source"] == {}
    assert report["by_location"] == {}
    assert report["by_status"] == {}
