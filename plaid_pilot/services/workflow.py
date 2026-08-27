from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re

from plaid_pilot.adapters.contracts import DiscoveryAdapter, SubmissionAdapter
from plaid_pilot.domain.models import AppConfig, Candidate
from plaid_pilot.services.matching import score_job
from plaid_pilot.services.submission import SubmissionPolicy, may_submit
from plaid_pilot.services.tailoring import analyze_job, tailor_resume
from plaid_pilot.storage.repository import Repository


@dataclass(frozen=True, slots=True)
class WorkflowResult:
    discovered: int = 0
    eligible: int = 0
    tailored: int = 0
    duplicates: int = 0
    submitted: int = 0


class Workflow:
    def __init__(self, config: AppConfig, repository: Repository, discovery: DiscoveryAdapter,
                 submitter: SubmissionAdapter, artifact_dir: Path) -> None:
        self.config = config
        self.repository = repository
        self.discovery = discovery
        self.submitter = submitter
        self.artifact_dir = artifact_dir

    def run(self, candidate: Candidate) -> WorkflowResult:
        jobs = self.discovery.discover()
        eligible = tailored = duplicates = submitted = 0
        for job in jobs:
            ingestion = self.repository.ingest_job(job)
            if ingestion.is_duplicate:
                duplicates += 1
                self.repository.audit("duplicate_skipped", details={"fingerprint": job.fingerprint})
                continue
            decision = score_job(job, self.config.criteria)
            self.repository.audit("match_decided", details={"eligible": decision.eligible, "score": decision.score, "reasons": decision.reasons})
            if not decision.eligible:
                continue
            eligible += 1
            idempotency_key = hashlib.sha256(f"{candidate.name}|{job.fingerprint}".encode()).hexdigest()
            application_id = self.repository.create_application(ingestion.job_id, idempotency_key, "tailored")
            artifact = tailor_resume(candidate, job, analyze_job(job))
            safe_name = re.sub(r"[^a-z0-9]+", "-", f"{job.company}-{job.title}".casefold()).strip("-")
            self.artifact_dir.mkdir(parents=True, exist_ok=True)
            path = self.artifact_dir / f"{application_id:05d}-{safe_name}-resume.md"
            path.write_text(artifact.content, encoding="utf-8")
            provenance = json.dumps({"job_description_hash": job.description_hash, "evidence_ids": artifact.evidence_ids, "generator": "deterministic-template-v1"}, sort_keys=True)
            self.repository.save_artifact(application_id, "resume", artifact.content_hash, str(path), provenance)
            self.repository.audit("artifact_saved", application_id=application_id, details={"path": str(path), "content_hash": artifact.content_hash})
            tailored += 1
            gate = may_submit(SubmissionPolicy(self.config.mode, self.config.acknowledge_live_submission, job.source_supports_submission and self.submitter.supports_submission, True, False, submitted, self.config.daily_submission_limit))
            self.repository.audit("submission_decided", application_id=application_id, details={"allowed": gate.allowed, "reason": gate.reason})
            if gate.allowed:
                receipt = self.submitter.submit(job, str(path))
                self.repository.update_application(application_id, "submitted")
                self.repository.audit("submitted", application_id=application_id, details={"receipt": receipt})
                submitted += 1
        return WorkflowResult(len(jobs), eligible, tailored, duplicates, submitted)
