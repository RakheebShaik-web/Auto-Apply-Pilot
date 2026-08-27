# Spec: Plaid Pilot

## Objective

Build a modular AI-assisted job application agent for a single candidate. The system analyzes the candidate's resume, skills, projects, and approved GitHub data; discovers matching roles through permitted APIs/connectors; ranks roles against explicit criteria; generates role-specific resume and cover-letter drafts; prevents duplicate applications; records decisions and outcomes; and submits only when both the configured policy and the target platform permit automation.

The first release is a local CLI/service pilot. It must provide a complete dry-run workflow without requiring paid services or live platform credentials. Live submission is opt-in, disabled by default, and available only through explicitly supported adapters.

### Acceptance criteria

- Ingest the supplied PDF resume into a normalized candidate profile.
- Accept optional GitHub profile/repository data through an adapter.
- Normalize job postings from pluggable sources.
- Support Indeed as an initial discovery integration through its installed job-search connector; preserve the Indeed job ID, canonical application URL, source metadata, and full job description when available.
- Score jobs with explainable hard filters and weighted preferences.
- Ship a default preference dataset focused on the approved role families and Indian cities.
- Reject duplicates by canonical URL, external ID, and a normalized company/title/location fingerprint.
- Analyze each accepted job description and generate a concise, ATS-friendly, natural-sounding resume variant (and cover letter when enabled) that emphasizes the most relevant verified skills, experience, and projects without inventing or exaggerating claims.
- Persist jobs, scores, generated artifacts, application attempts, status changes, errors, and audit events.
- Support `dry_run`, `approval_required`, and `auto_submit` modes; default to `dry_run`.
- Prevent `auto_submit` unless the adapter declares submission support, credentials exist, and the policy explicitly permits the posting.
- Produce summary analytics for discovery, matching, generation, submission, and errors.
- Include unit/integration tests, sample configuration, operational documentation, and robust retry/error behavior.

## Tech Stack

- Python 3.12+
- Standard library first: `dataclasses`, `sqlite3`, `argparse`, `logging`, `hashlib`, `pathlib`
- Pydantic/settings and SQLAlchemy may be introduced only if the first implementation demonstrates a concrete need.
- SQLite for the local pilot; repository interfaces keep PostgreSQL migration possible.
- Pytest for tests.
- Markdown and JSON artifacts for tailored application materials and machine-readable logs.

## Commands

```powershell
python -m plaid_pilot --help
python -m plaid_pilot init --config config/example.toml
python -m plaid_pilot run --config config/example.toml --mode dry_run
python -m plaid_pilot analytics --config config/example.toml
python -m pytest -q
python -m compileall plaid_pilot tests
```

## Project Structure

```text
plaid_pilot/             Application package and CLI
plaid_pilot/adapters/    Resume, GitHub, job-source, LLM, and submission ports
plaid_pilot/domain/      Candidate, job, match, artifact, policy, and application models
plaid_pilot/services/    Orchestration, matching, tailoring, deduplication, and analytics
plaid_pilot/storage/     SQLite repositories and migrations
config/                  Safe example configuration and policy rules
tests/                   Unit and integration tests with fake adapters
docs/                    Architecture, setup, operations, compliance, and adapter guides
data/                    Runtime database and generated artifacts (gitignored)
tasks/                   Approved implementation plan and task checklist
```

## Code Style

Use typed, explicit domain objects; inject side-effecting adapters; keep policy decisions deterministic and testable.

```python
def may_submit(job: Job, policy: SubmissionPolicy) -> Decision:
    if policy.mode != SubmissionMode.AUTO_SUBMIT:
        return Decision.reject("automatic submission is disabled")
    if not job.source_supports_submission:
        return Decision.reject("source does not support permitted submission")
    return policy.evaluate(job)
```

- `snake_case` for functions/modules, `PascalCase` for types.
- No hidden network calls in domain or matching code.
- Structured logs must exclude secrets and unnecessary personal data.
- Generated claims must be traceable to candidate-profile evidence.

## Testing Strategy

- Unit tests: normalization, scoring, hard filters, deduplication, claim grounding, policy gates, retry classification, and analytics.
- Integration tests: end-to-end dry run using deterministic fake job, GitHub, LLM, and submission adapters plus a temporary SQLite database.
- Contract tests: every live adapter must satisfy shared discovery/submission contracts.
- Safety tests: no submission in dry-run or approval mode; no submission for unsupported sources; no duplicate application; secrets are redacted from logs.
- Initial target: all critical policy and submission paths covered; overall line coverage target of 85% after the pilot slice.

## Boundaries

### Always

- Default to dry-run and require explicit configuration for external side effects.
- Honor robots, rate limits, API terms, platform policies, and user-defined constraints.
- Use official APIs/connectors where available.
- Record the policy reason for every accept, reject, skip, and submission attempt.
- Ground tailored content in resume/GitHub evidence and validate required fields.
- Avoid generic AI phrasing, keyword stuffing, fabricated metrics, hidden text, and unsupported seniority; preserve clear ATS-readable headings and plain formatting.
- Encrypt or delegate storage of credentials; never log tokens, passwords, or session cookies.

### Ask first

- Enabling live submission or changing approval mode.
- Adding paid services, browser automation, CAPTCHA handling, or a new external dependency.
- Sending email, messaging recruiters, or modifying a live platform profile.
- Changing persistence schema after real application data exists.

### Never

- Bypass CAPTCHA, anti-bot controls, access controls, or platform restrictions.
- Fabricate qualifications, employment, education, metrics, or answers.
- Submit to a source that does not explicitly support the configured integration method.
- Apply outside hard criteria or reapply to a duplicate posting.
- Commit secrets or sensitive generated application data.

## Automation Policy

Configuration must define:

- Allowed titles, locations, remote policy, employment types, experience levels, salary floor, visa/work-authorization rules, and excluded companies/keywords.
- Weighted preferences and minimum match score.
- Daily/weekly submission limits and cooldown rules.
- Required evidence for generated claims.
- Per-source capability and compliance settings.
- Global mode: `dry_run`, `approval_required`, or `auto_submit`.

### Default preference dataset

- Allowed role families: Quant Research, Quant Developer, Algorithmic Trading, Quant Trader, HFT Software Engineer, Trading Systems Engineer, Low-Latency C++, Backend Software Engineer using Python/C++/Rust, and Market Data Engineering.
- Allowed locations (hard limit): Hyderabad, Bengaluru, Chennai, Mumbai, and Pune, India.
- Ranking: sort eligible postings by descending match score.
- Team preference: award an explainable scoring bonus for evidence of a strong engineering or quantitative team, such as named research/engineering ownership, market microstructure or execution work, technically specific responsibilities, peer-reviewed or production research practices, and mature testing/observability practices. Missing evidence receives no bonus; the system must not invent team quality.
- Tailoring: create a role-specific resume variant for every accepted posting, grounded exclusively in candidate evidence.
- Job-description analysis: extract role responsibilities, required/preferred skills, seniority signals, domain vocabulary, and ATS keywords; map each selected resume statement to candidate evidence before generation.
- Writing quality: each resume must be concise, natural, specific to the posting, and materially distinct from generic templates while remaining truthful. Reordering, selective emphasis, and faithful paraphrasing are allowed; invented facts and exaggerated proficiency are not.
- Artifact linkage: save every tailored resume version immutably with its application record, job-description hash, generation provenance, evidence map, content hash, and timestamp.
- History: deduplicate before tailoring or submission and retain the complete discovery, decision, artifact, application, status, and error history.
- Analytics: report funnel totals, duplicates, scores and score components, role/location/source distributions, application status, retries, failures, and outcomes.

`auto_submit` is an execution mode, not a promise that every site can be automated. Unsupported or disallowed postings are queued with a direct link and an audit reason.

## Success Criteria

- A deterministic demo run ingests a candidate, discovers fixture jobs, ranks them, creates grounded artifacts, skips duplicates, and records a complete audit trail.
- Re-running the same workflow creates no duplicate applications.
- A policy-qualified fake source submits exactly once in `auto_submit`; all other modes submit zero times.
- Failures are classified, retried only when safe, and visible in analytics.
- A new source or submission provider can be added without changing domain logic.
- Setup, configuration, compliance boundaries, recovery, and extension points are documented.

## Assumptions Requiring Approval

1. The first milestone is a local Python CLI/service rather than a web UI.
2. The supplied resume is the initial candidate source of truth.
3. The approved role families and Hyderabad, Bengaluru, Chennai, Mumbai, and Pune are the default hard criteria; remote-only postings are not included unless their listed/eligible location resolves to one of these cities or the configuration is later changed.
4. SQLite is acceptable for the pilot; PostgreSQL is a later deployment option.
5. AI generation begins with a deterministic local template adapter; a hosted model adapter is added only after provider choice and credentials are supplied.
6. Indeed is a supported discovery/link-out integration through the installed connector. Its currently exposed capabilities do not include application submission. LinkedIn remains discovery/link-out only unless an installed connector explicitly exposes compliant job discovery or submission capability.
7. Live submission remains disabled until the user reviews generated artifacts and explicitly enables it.

## Open Questions

- Which GitHub username or repositories may the agent analyze?
- What hard filters should supplement the approved titles/locations: salary, experience, employment type, sponsorship, and company/keyword exclusions?
- Which approved job-source APIs or connectors will be used beyond fixture/demo data?
- Which AI provider should generate tailored materials in production?
- Should the eventual operator interface remain CLI-only or add a local dashboard?
