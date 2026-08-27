from __future__ import annotations

from plaid_pilot.logging import redact


def test_redaction_removes_secrets_and_personal_contact_values() -> None:
    value = redact({"token": "secret", "email": "person@example.com", "safe": "visible"})

    assert value == {"token": "[REDACTED]", "email": "[REDACTED]", "safe": "visible"}
