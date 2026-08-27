# Operations

Run `python -m pytest -q` before deployment. Initialize storage once, then run discovery/tailoring in `dry_run`. Review generated artifacts and audit history before considering any external adapter.

All runtime state defaults to `data/`, which is excluded from Git. Back up the SQLite database and artifact directory together so application records and their content hashes remain consistent.

Reruns are safe: duplicate source IDs, URLs, and normalized fingerprints are skipped. Submission idempotency keys prevent repeated application records. Transient retry execution is reserved for a future source-specific adapter; permanent and policy errors must never retry automatically.

If a run fails, retain the database, inspect audit events, correct the configuration or adapter, and rerun. Do not delete history to make a retry possible.

