# Plaid Pilot

Plaid Pilot is a local-first, policy-gated job discovery and application workflow. It ranks approved roles, analyzes each job description, creates a truthful ATS-readable resume variant, prevents duplicates, and stores application history and analytics.

The safe default is `dry_run`. The current Indeed connector supports discovery/link-out only; it does not expose application submission. Plaid Pilot never bypasses CAPTCHA or platform controls.

## Quick start

Requires Python 3.11 or newer.

```powershell
python -m pytest -q
python -m plaid_pilot init --config config/example.toml
python -m plaid_pilot run --config config/example.toml --mode dry_run
python -m plaid_pilot analytics --config config/example.toml
```

The demo uses deterministic local jobs and Rakheeb's verified resume evidence. Generated resumes and the SQLite database are written under `data/` and ignored by Git.

## Defaults

- Roles: quant research/development/trading, algorithmic trading, HFT and trading systems engineering, low-latency C++, Python/C++/Rust backend engineering, and market data engineering.
- Locations: Hyderabad, Bengaluru, Chennai, Mumbai, and Pune only.
- Eligible jobs are ranked by descending match score.
- Team-quality points require explicit evidence in the posting.
- Every resume is generated from verified evidence, hashed, and linked to its application record.

Edit [config/example.toml](config/example.toml) to change criteria. `auto_submit` additionally requires `acknowledge_live_submission = true`, but a source still cannot submit unless its approved adapter declares that capability.

## Architecture and operations

- [Architecture](docs/architecture.md)
- [Compliance](docs/compliance.md)
- [Operations](docs/operations.md)
- [Adapter development](docs/adapters.md)
- [Specification](SPEC.md)
- [Implementation plan](tasks/plan.md)

