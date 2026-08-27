from __future__ import annotations

from plaid_pilot.domain.models import SubmissionMode
from plaid_pilot.services.submission import (
    PermanentSubmissionError,
    SubmissionPolicy,
    TransientSubmissionError,
    execute_with_retry,
    may_submit,
)


def test_submission_fails_closed_unless_all_gates_pass() -> None:
    assert not may_submit(SubmissionPolicy(SubmissionMode.DRY_RUN, True, True, True, False, 0, 10)).allowed
    assert not may_submit(SubmissionPolicy(SubmissionMode.AUTO_SUBMIT, True, False, True, False, 0, 10)).allowed
    assert not may_submit(SubmissionPolicy(SubmissionMode.AUTO_SUBMIT, True, True, True, True, 0, 10)).allowed
    assert may_submit(SubmissionPolicy(SubmissionMode.AUTO_SUBMIT, True, True, True, False, 0, 10)).allowed


def test_retry_only_retries_transient_failures() -> None:
    attempts = 0

    def transient_then_success() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise TransientSubmissionError("rate limited")
        return "receipt"

    assert execute_with_retry(transient_then_success, max_attempts=3) == "receipt"
    assert attempts == 3

    permanent_attempts = 0

    def permanent() -> str:
        nonlocal permanent_attempts
        permanent_attempts += 1
        raise PermanentSubmissionError("invalid application")

    try:
        execute_with_retry(permanent, max_attempts=3)
    except PermanentSubmissionError:
        pass
    assert permanent_attempts == 1
