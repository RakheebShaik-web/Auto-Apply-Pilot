# Implementation Plan: Plaid Pilot

## Overview

Build the pilot as a sequence of independently testable vertical slices. The first milestone is a deterministic local workflow that reads a normalized candidate profile, discovers fixture jobs, filters and scores them, tailors truthful application materials, prevents duplicates, applies policy gates, records an audit trail, and reports analytics. External AI, GitHub, job-source, and submission integrations remain adapters behind safe defaults.

## Architecture Decisions

- Use Python 3.12 and the standard library for the first slice to minimize installation and operational risk.
- Use immutable typed domain models and protocol-style adapter boundaries so external services cannot leak into policy logic.
- Use SQLite through a repository abstraction; transactions make workflow state and audit events durable together.
- Store candidate/job evidence separately from generated prose so every generated claim can be traced and validated.
- Model the workflow as explicit stages with idempotency keys instead of a long implicit script.
- Treat discovery payloads, resume text, GitHub content, and job descriptions as untrusted data, never executable instructions.
- Use Indeed as the first supported discovery boundary; store normalized posting content and source links, but keep submission capability false because the installed connector does not expose submission.
- Default to `dry_run`; live submission requires an adapter capability, explicit policy mode, criteria match, rate-limit allowance, and idempotency check.
- Use deterministic fake/template adapters for complete local tests. Live adapters are later, isolated increments.
- Seed the example configuration with the approved role families and five-city hard location allowlist; rank eligible postings by score and award team-quality points only from explicit posting evidence.

## Dependency Graph

```text
Project rules and package skeleton
    -> domain models and configuration
        -> matching and policy decisions
        -> persistence and audit log
            -> deterministic adapters
                -> orchestration workflow
                    -> tailoring and grounding
                    -> submission gate and idempotency
                        -> analytics and operations docs
                            -> optional live adapters
```

## Task List

### Phase 1: Foundations

- [x] Task 1: Establish project rules, package skeleton, CLI smoke path, and test harness.
- [x] Task 2: Add validated configuration and core domain models.

### Checkpoint: Foundations

- [x] The CLI shows help, configuration rejects unsafe values, tests pass, and compilation succeeds.

### Phase 2: Decisions and persistence

- [x] Task 3: Implement explainable matching, hard filters, and weighted scoring.
- [x] Task 4: Implement SQLite persistence, fingerprints, deduplication, and structured audit events.

### Checkpoint: Decision core

- [x] Matching is deterministic and explainable; repeated job ingestion is idempotent; persistence integration tests pass.

### Phase 3: End-to-end dry run

- [x] Task 5: Add deterministic resume, GitHub, discovery, tailoring, and submission adapter contracts/fakes.
- [x] Task 6: Implement the orchestrator and CLI dry-run path end to end.
- [x] Task 7: Add truthful tailoring with evidence-grounding validation and artifact storage.

### Checkpoint: Pilot workflow

- [x] One command executes fixture discovery through artifact generation with zero external submissions and a complete audit trail.

### Phase 4: Controlled execution and observability

- [x] Task 8: Add approval/auto-submit policy gates, limits, retry classification, and exactly-once submission behavior.
- [x] Task 9: Add analytics summaries, export commands, redaction, and operational diagnostics.
- [x] Task 10: Complete user, architecture, compliance, recovery, and adapter documentation.

### Checkpoint: Production-ready local pilot

- [x] Full tests and compilation pass; critical safety paths are covered; the demo is reproducible; documentation matches behavior.

### Phase 5: Explicitly authorized integrations

- [ ] Task 11: Add a read-only GitHub adapter after username/repositories are supplied.
- [ ] Task 12: Add approved job-source discovery adapters.
- [ ] Task 13: Add a hosted AI adapter after provider/credential selection.
- [ ] Task 14: Add source-specific submission adapters only where official capabilities and platform rules permit them.

### Checkpoint: Live readiness

- [ ] Each adapter passes shared contract tests and a manual compliance review before enabling external side effects.

## Vertical-Slice Strategy

1. **Runnable shell:** package, CLI, config validation, and tests establish the feedback loop.
2. **Decision core:** fixture candidate/job inputs produce explainable scores and durable dedupe records.
3. **Dry-run agent:** the whole workflow produces tailored artifacts and analytics without submission calls; fixture discovery is deterministic and Indeed discovery is isolated behind its adapter.
4. **Controlled submission:** fake supported sources prove gating, limits, retry rules, and exactly-once behavior.
5. **Live adapters:** introduce one external boundary at a time with contract tests and explicit user authorization.

## Verification Commands

```powershell
python -m pytest -q
python -m compileall plaid_pilot tests
python -m plaid_pilot --help
python -m plaid_pilot run --config config/example.toml --mode dry_run
python -m plaid_pilot analytics --config config/example.toml
```

## Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Platform automation violates terms or triggers anti-bot controls | High | Official adapters only; capability flags; compliance checklist; unsupported sources become link-out/manual queues. |
| Fabricated or overstated application content | High | Evidence IDs on candidate facts; grounding validator; fail closed on unsupported claims. |
| Duplicate applications | High | Multiple fingerprints, unique constraints, idempotency keys, and transactional status updates. |
| Accidental live side effects during development | High | Dry-run default, fake adapters, explicit mode gate, capability checks, and safety tests. |
| Sensitive data leakage | High | Local-first storage, `.gitignore`, structured redaction, minimum-data logs, no secret persistence. |
| Job-source schema drift or transient errors | Medium | Adapter normalization, contract tests, bounded retries with jitter, dead-letter audit status. |
| Ranking bias or poor explainability | Medium | User-defined hard filters and weights, stored score breakdown, no opaque auto-rejection rules. |
| SQLite concurrency limitations | Low for pilot | Single-process writer and repository boundary; document PostgreSQL migration path. |

## Parallelization

No parallel agent work is planned. The domain contracts and persistence schema are shared dependencies, and the approved workflow favors small sequential slices. Once contracts are stable, independent live adapters could be implemented separately if the user explicitly requests delegation.

## Decisions Deferred Until Needed

- GitHub username/repository allowlist.
- Exact scoring weights plus any salary, experience, employment-type, sponsorship, remote, or exclusion rules beyond the approved title/location defaults.
- Hosted AI provider and credential strategy.
- Indeed connector invocation/runtime boundary and rate limits; any additional approved job-source APIs/connectors.
- Whether to add a local web dashboard after the CLI pilot.
