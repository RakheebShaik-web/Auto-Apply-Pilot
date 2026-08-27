from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Callable
from typing import TypeVar

from plaid_pilot.domain.models import SubmissionMode

T = TypeVar("T")


class TransientSubmissionError(RuntimeError):
    """A source-specific operation may be retried safely."""


class PermanentSubmissionError(RuntimeError):
    """A submission must not be retried without operator intervention."""


@dataclass(frozen=True, slots=True)
class SubmissionPolicy:
    mode: SubmissionMode
    acknowledged: bool
    source_supported: bool
    criteria_passed: bool
    duplicate: bool
    submitted_today: int
    daily_limit: int


@dataclass(frozen=True, slots=True)
class SubmissionDecision:
    allowed: bool
    reason: str


def may_submit(policy: SubmissionPolicy) -> SubmissionDecision:
    if policy.mode is not SubmissionMode.AUTO_SUBMIT:
        return SubmissionDecision(False, "automatic submission is disabled")
    if not policy.acknowledged:
        return SubmissionDecision(False, "live submission is not acknowledged")
    if not policy.source_supported:
        return SubmissionDecision(False, "source does not support permitted submission")
    if not policy.criteria_passed:
        return SubmissionDecision(False, "job failed criteria")
    if policy.duplicate:
        return SubmissionDecision(False, "duplicate application")
    if policy.submitted_today >= policy.daily_limit:
        return SubmissionDecision(False, "daily submission limit reached")
    return SubmissionDecision(True, "all submission gates passed")


def execute_with_retry(operation: Callable[[], T], *, max_attempts: int = 3) -> T:
    if max_attempts < 1:
        raise ValueError("max_attempts must be positive")
    for attempt in range(1, max_attempts + 1):
        try:
            return operation()
        except TransientSubmissionError:
            if attempt == max_attempts:
                raise
    raise AssertionError("unreachable")
