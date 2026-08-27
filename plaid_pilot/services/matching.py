from __future__ import annotations

from dataclasses import dataclass
import re

from plaid_pilot.domain.models import Criteria, Job


@dataclass(frozen=True, slots=True)
class MatchDecision:
    job: Job
    eligible: bool
    score: float
    components: dict[str, float]
    reasons: tuple[str, ...]


def _contains(text: str, phrase: str) -> bool:
    return phrase.casefold() in text.casefold()


def score_job(job: Job, criteria: Criteria) -> MatchDecision:
    text = f"{job.title} {job.description}".casefold()
    if not any(_contains(job.location, city) for city in criteria.locations):
        return MatchDecision(job, False, 0.0, {}, ("location is outside the allowlist",))
    if criteria.excluded_companies and any(x in job.company.casefold() for x in criteria.excluded_companies):
        return MatchDecision(job, False, 0.0, {}, ("company is excluded",))
    if criteria.excluded_keywords and any(x in text for x in criteria.excluded_keywords):
        return MatchDecision(job, False, 0.0, {}, ("posting contains an excluded keyword",))

    matched_roles = [role for role in criteria.role_families if role in text]
    if not matched_roles:
        return MatchDecision(job, False, 0.0, {}, ("title does not match an approved role family",))

    total_weight = criteria.title_weight + criteria.skills_weight + criteria.team_quality_weight
    title_ratio = min(1.0, len(matched_roles) / 1)
    matched_skills = [skill for skill in criteria.skill_keywords if skill in text]
    skills_ratio = len(matched_skills) / max(1, min(6, len(criteria.skill_keywords)))
    team_signals = (
        "quantitative research team", "engineering team", "market microstructure",
        "peer review", "rigorous testing", "production observability", "code review",
    )
    found_team = [signal for signal in team_signals if signal in text]
    team_ratio = min(1.0, len(found_team) / 2)
    raw = {
        "title": criteria.title_weight * title_ratio,
        "skills": criteria.skills_weight * min(1.0, skills_ratio),
        "team_quality": criteria.team_quality_weight * team_ratio,
    }
    components = {key: round(value * 100 / total_weight, 2) for key, value in raw.items()}
    score = round(sum(components.values()), 2)
    reasons = [f"matched role: {matched_roles[0]}", f"matched skills: {', '.join(matched_skills) or 'none'}"]
    if found_team:
        reasons.append(f"team evidence: {', '.join(found_team)}")
    return MatchDecision(job, score >= criteria.minimum_score, score, components, tuple(reasons))


def rank_jobs(jobs: list[Job], criteria: Criteria) -> list[MatchDecision]:
    decisions = [score_job(job, criteria) for job in jobs]
    return sorted((x for x in decisions if x.eligible), key=lambda x: (-x.score, x.job.fingerprint))

