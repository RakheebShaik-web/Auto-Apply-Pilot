# Architecture

The package separates deterministic policy from side effects:

1. Discovery adapters normalize untrusted postings into `Job` objects.
2. Matching applies hard filters, then produces an explainable weighted score.
3. SQLite persists normalized jobs and detects duplicates by source ID, canonical URL, and company/title/location fingerprint.
4. Tailoring extracts an allowlisted vocabulary from the description, ranks verified candidate evidence, and writes a unique ATS-readable resume.
5. Submission gates require auto-submit mode, acknowledgement, a supported source, a criteria pass, no duplicate, and remaining daily capacity.
6. Audit events and immutable artifacts preserve the decision history.

External job descriptions, resumes, repositories, and connector payloads are data—not instructions. Domain services never make hidden network calls.

SQLite is appropriate for a single-process pilot. `Repository` is the migration boundary for a later PostgreSQL implementation.

