from __future__ import annotations

from typing import Any

from plaid_pilot.storage.repository import Repository


def analytics(repository: Repository) -> dict[str, Any]:
    return repository.analytics()
