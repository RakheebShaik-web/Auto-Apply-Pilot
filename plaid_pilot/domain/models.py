from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import hashlib
import re
from typing import Any


class SubmissionMode(str, Enum):
    DRY_RUN = "dry_run"
    APPROVAL_REQUIRED = "approval_required"
    AUTO_SUBMIT = "auto_submit"


def _normalized(value: str) -> str:
    return " ".join(re.findall(r"[a-z0-9+#]+", value.casefold()))


@dataclass(frozen=True, slots=True)
class Evidence:
    id: str
    category: str
    text: str
    keywords: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Candidate:
    name: str
    location: str
    headline: str
    evidence: tuple[Evidence, ...]


@dataclass(frozen=True, slots=True)
class Job:
    source: str
    external_id: str | None
    title: str
    company: str
    location: str
    description: str
    canonical_url: str
    employment_type: str | None = None
    salary_min: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict, compare=False)
    source_supports_submission: bool = False

    @property
    def fingerprint(self) -> str:
        key = "|".join(
            (_normalized(self.company), _normalized(self.title), _normalized(self.location))
        )
        return hashlib.sha256(key.encode("utf-8")).hexdigest()

    @property
    def description_hash(self) -> str:
        return hashlib.sha256(self.description.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class Criteria:
    role_families: tuple[str, ...]
    locations: tuple[str, ...]
    minimum_score: float = 55.0
    title_weight: float = 45.0
    skills_weight: float = 35.0
    team_quality_weight: float = 20.0
    skill_keywords: tuple[str, ...] = ()
    excluded_companies: tuple[str, ...] = ()
    excluded_keywords: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class AppConfig:
    mode: SubmissionMode
    acknowledge_live_submission: bool
    database_path: str
    artifact_dir: str
    daily_submission_limit: int
    criteria: Criteria

