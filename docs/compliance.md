# Compliance boundaries

Plaid Pilot uses official APIs or installed connectors only. It does not bypass CAPTCHA, anti-bot measures, authentication, access controls, rate limits, or platform restrictions.

Source capability is explicit:

- Indeed: installed search connector supports discovery and application links; submission is unsupported.
- Fixture adapter: local testing only; no network access.
- Fake submitter: proves gates and idempotency; never contacts a platform.

Unsupported postings remain link-out/manual records. Adding a submission adapter requires source-specific policy review, official capability, contract tests, explicit credentials, and user authorization.

Tailored content may reorder, select, and faithfully paraphrase verified candidate evidence. It may not fabricate metrics, employment, education, proficiency, seniority, authorization, or answers.

