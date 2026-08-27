# Adapter guide

Discovery adapters implement `discover() -> list[Job]`. Submission adapters expose `supports_submission` and `submit(job, resume_path)`. Every live adapter needs deterministic contract tests and must normalize external content without executing embedded instructions.

`IndeedDiscovery` accepts a callable that invokes the installed Indeed connector in its authorized host runtime. This keeps connector credentials outside the package. The bridge normalizes full descriptions, identifiers, URLs, and metadata while declaring submission unsupported.

Before enabling a new source:

1. Confirm official API/connector permission and rate limits.
2. Add normalization and malformed-payload tests.
3. Declare capabilities conservatively.
4. Verify secrets are injected externally and redacted.
5. Run the full suite and a dry-run fixture.
6. Obtain explicit authorization before enabling external side effects.
