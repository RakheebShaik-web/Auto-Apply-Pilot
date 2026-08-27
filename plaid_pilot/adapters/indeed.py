from __future__ import annotations

from collections.abc import Callable

from plaid_pilot.adapters.contracts import normalize_indeed_job
from plaid_pilot.domain.models import Job


class IndeedDiscovery:
    """Bridge for the installed Indeed connector.

    The caller supplies the connector invocation because MCP credentials and runtime
    remain outside this package. The installed connector supports search, not submit.
    """

    source = "indeed"
    supports_submission = False

    def __init__(self, search: Callable[[], list[dict[str, object]]]) -> None:
        self._search = search

    def discover(self) -> list[Job]:
        return [normalize_indeed_job(payload) for payload in self._search()]

