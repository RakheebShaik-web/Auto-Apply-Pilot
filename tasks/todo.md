# Plaid Pilot Task Checklist

## Task 1: Establish the runnable project shell

**Description:** Create persistent Codex project rules, Python package metadata, a minimal CLI, `.gitignore`, and a pytest smoke test so every later slice has a reliable execution and verification loop.

**Acceptance criteria:**
- [ ] `python -m plaid_pilot --help` exits successfully and describes the pilot commands.
- [ ] Runtime data, secrets, generated artifacts, caches, and virtual environments are ignored.
- [ ] Project rules capture the approved commands, conventions, and safety boundaries.

**Verification:**
- [ ] Focused test: `python -m pytest tests/test_cli.py -q`
- [ ] Build check: `python -m compileall plaid_pilot tests`
- [ ] Manual check: `python -m plaid_pilot --help`

**Dependencies:** None

**Files likely touched:** `AGENTS.md`, `.gitignore`, `pyproject.toml`, `plaid_pilot/__init__.py`, `plaid_pilot/__main__.py`, `tests/test_cli.py`

**Estimated scope:** Medium (split into rules/config and CLI/test commits if needed)

## Task 2: Model and validate configuration

**Description:** Define typed candidate, job, evidence, criteria, source-capability, and submission-mode models plus strict TOML configuration loading with safe defaults.

**Acceptance criteria:**
- [ ] Missing required criteria and invalid weights/limits produce actionable errors.
- [ ] Omitted mode resolves to `dry_run`; `auto_submit` requires an explicit acknowledgement flag.
- [ ] Example configuration contains all approved role families and restricts locations to Hyderabad, Bengaluru, Chennai, Mumbai, and Pune.
- [ ] Default ranking is descending by match score and includes an evidence-based engineering/quant-team preference without embedding secrets.

**Verification:**
- [ ] Focused test: `python -m pytest tests/test_config.py tests/test_domain.py -q`
- [ ] Build check: `python -m compileall plaid_pilot tests`

**Dependencies:** Task 1

**Files likely touched:** `plaid_pilot/config.py`, `plaid_pilot/domain/models.py`, `config/example.toml`, `tests/test_config.py`, `tests/test_domain.py`

**Estimated scope:** Medium

## Task 3: Implement explainable matching

**Description:** Apply deterministic hard filters and weighted preference scoring, returning a decision with component scores and human-readable reasons.

**Acceptance criteria:**
- [ ] Disallowed locations, titles, employment types, salary, and excluded companies fail before weighted scoring.
- [ ] Qualified jobs receive a bounded score and stable breakdown.
- [ ] Missing optional job fields follow documented conservative behavior.
- [ ] Team-quality scoring uses only explicit job-posting evidence and never fabricates a team assessment.

**Verification:**
- [ ] Focused test: `python -m pytest tests/test_matching.py -q`
- [ ] Build check: `python -m compileall plaid_pilot tests`

**Dependencies:** Task 2

**Files likely touched:** `plaid_pilot/services/matching.py`, `plaid_pilot/domain/models.py`, `tests/test_matching.py`

**Estimated scope:** Small

## Task 4: Persist jobs, applications, and audit history

**Description:** Add SQLite schema/bootstrap and repositories for normalized jobs, match decisions, workflow runs, artifacts, application attempts, and audit events, including duplicate fingerprints and transactional idempotency.

**Acceptance criteria:**
- [ ] Re-ingesting the same external ID, canonical URL, or fingerprint identifies a duplicate.
- [ ] Application idempotency keys are unique and status transitions are auditable.
- [ ] Integration tests use isolated temporary databases and leave no state behind.
- [ ] Full discovery, decision, tailoring, application, outcome, and error history remains queryable.

**Verification:**
- [ ] Focused test: `python -m pytest tests/storage -q`
- [ ] Build check: `python -m compileall plaid_pilot tests`

**Dependencies:** Task 2

**Files likely touched:** `plaid_pilot/storage/schema.py`, `plaid_pilot/storage/repository.py`, `plaid_pilot/domain/models.py`, `tests/storage/test_repository.py`

**Estimated scope:** Medium

## Task 5: Define adapters and deterministic fakes

**Description:** Define contracts for resume ingestion, GitHub evidence, discovery, job-description analysis, tailoring, and submission, then add deterministic fixture/template implementations for local development and contract tests. Include an Indeed discovery boundary with submission capability disabled.

**Acceptance criteria:**
- [ ] All adapters normalize into domain objects and expose explicit capabilities.
- [ ] Fake discovery and tailoring produce stable outputs for tests.
- [ ] Fake submitter records requests but cannot perform a network action.
- [ ] Indeed-normalized jobs retain source identifiers, application URLs, full available descriptions, and declare submission unsupported.

**Verification:**
- [ ] Focused test: `python -m pytest tests/adapters -q`
- [ ] Build check: `python -m compileall plaid_pilot tests`

**Dependencies:** Task 2

**Files likely touched:** `plaid_pilot/adapters/contracts.py`, `plaid_pilot/adapters/fakes.py`, `plaid_pilot/adapters/template_tailor.py`, `tests/adapters/test_contracts.py`

**Estimated scope:** Medium

## Task 6: Run the end-to-end dry workflow

**Description:** Orchestrate candidate ingestion, discovery, normalization, deduplication, matching, artifact requests, and audit persistence from the CLI in dry-run mode.

**Acceptance criteria:**
- [ ] A fixture run processes all jobs and records accepted/rejected/duplicate outcomes.
- [ ] Dry-run performs zero submission calls.
- [ ] Re-running the same fixture set creates no duplicate application candidates.

**Verification:**
- [ ] Focused test: `python -m pytest tests/test_workflow.py -q`
- [ ] Manual check: `python -m plaid_pilot run --config config/example.toml --mode dry_run`

**Dependencies:** Tasks 3, 4, 5

**Files likely touched:** `plaid_pilot/services/workflow.py`, `plaid_pilot/__main__.py`, `tests/test_workflow.py`, `tests/fixtures/jobs.json`

**Estimated scope:** Medium

## Task 7: Generate and validate grounded artifacts

**Description:** Analyze each accepted job description, map its responsibilities and ATS terms to candidate evidence, then build a concise and natural evidence-linked resume (and optional cover letter), validate every generated claim, and persist immutable artifacts with the application record.

**Acceptance criteria:**
- [ ] Unsupported claims fail closed and produce an audit error rather than an artifact.
- [ ] Successful artifacts identify job, job-description hash, template/provider, evidence IDs, content hash, and application-record ID.
- [ ] Output filenames are deterministic and safe.
- [ ] Tailored resumes use ATS-readable headings and plain formatting, avoid generic AI phrasing and keyword stuffing, and emphasize only verified relevant skills/projects.
- [ ] Two materially different job descriptions produce meaningfully retargeted resume variants while shared factual claims remain consistent.

**Verification:**
- [ ] Focused test: `python -m pytest tests/test_tailoring.py -q`
- [ ] Manual check: inspect fixture artifacts under the configured data directory.

**Dependencies:** Tasks 4, 5, 6

**Files likely touched:** `plaid_pilot/services/tailoring.py`, `plaid_pilot/domain/models.py`, `plaid_pilot/storage/repository.py`, `tests/test_tailoring.py`, `tests/fixtures/job_descriptions.json`

**Estimated scope:** Medium

## Task 8: Gate and execute controlled submissions

**Description:** Implement approval and auto-submit decisions, per-source capability checks, rate limits, retry classification, and transactional exactly-once behavior against the fake submitter.

**Acceptance criteria:**
- [ ] Dry-run and approval-required modes never invoke submission.
- [ ] Auto-submit rejects unsupported sources, missing acknowledgement, failed criteria, limits, and duplicates.
- [ ] A qualified fake posting submits exactly once; transient failures retry within bounds and permanent failures do not.

**Verification:**
- [ ] Focused test: `python -m pytest tests/test_submission.py -q`
- [ ] Full suite: `python -m pytest -q`

**Dependencies:** Tasks 4, 6, 7

**Files likely touched:** `plaid_pilot/services/submission.py`, `plaid_pilot/services/workflow.py`, `plaid_pilot/config.py`, `tests/test_submission.py`

**Estimated scope:** Medium

## Task 9: Add analytics and safe diagnostics

**Description:** Aggregate funnel, score, source, status, retry, and error metrics; expose CLI summaries and JSON export; redact sensitive values from structured diagnostics.

**Acceptance criteria:**
- [ ] Analytics totals reconcile with persisted workflow and application records.
- [ ] JSON output is deterministic and suitable for dashboards.
- [ ] Known secret and personal-data fields are redacted from logs/errors.
- [ ] Reports include role/location/source distributions, duplicates, score components, application statuses, retries, failures, and outcomes.

**Verification:**
- [ ] Focused test: `python -m pytest tests/test_analytics.py tests/test_redaction.py -q`
- [ ] Manual check: `python -m plaid_pilot analytics --config config/example.toml`

**Dependencies:** Tasks 4, 6, 8

**Files likely touched:** `plaid_pilot/services/analytics.py`, `plaid_pilot/logging.py`, `plaid_pilot/__main__.py`, `tests/test_analytics.py`, `tests/test_redaction.py`

**Estimated scope:** Medium

## Task 10: Complete documentation and demo verification

**Description:** Document setup, configuration, architecture, compliance boundaries, failure recovery, adapter development, and the reproducible local demo; reconcile all docs with actual commands.

**Acceptance criteria:**
- [ ] A new operator can initialize and run the dry-run demo from the README.
- [ ] Compliance docs clearly distinguish discovery, link-out/manual, and permitted submission capabilities.
- [ ] Recovery docs explain retries, dead-letter states, backups, and idempotent reruns.

**Verification:**
- [ ] Full suite: `python -m pytest -q`
- [ ] Build check: `python -m compileall plaid_pilot tests`
- [ ] Execute every documented demo command from a clean temporary data directory.

**Dependencies:** Tasks 1-9

**Files likely touched:** `README.md`, `docs/architecture.md`, `docs/compliance.md`, `docs/operations.md`, `docs/adapters.md`

**Estimated scope:** Medium

## Tasks 11-14: Live integrations (separately approved)

Task 12 begins with the already approved Indeed discovery connector. Submission remains disabled for Indeed because the installed connector exposes search but not application submission. Other external adapters require concrete credentials/provider choices, source-specific capability review, contract tests, and explicit authorization before implementation or activation.
