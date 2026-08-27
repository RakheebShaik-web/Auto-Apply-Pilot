from __future__ import annotations

from plaid_pilot.domain.models import Criteria, Job
from plaid_pilot.services.matching import rank_jobs, score_job


CRITERIA = Criteria(
    role_families=("quant developer", "backend software engineer"),
    locations=("Hyderabad", "Bengaluru"),
    skill_keywords=("python", "c++", "market data", "kdb+"),
    minimum_score=40,
)


def job(**changes: object) -> Job:
    values = dict(
        source="indeed",
        external_id="1",
        title="Quant Developer",
        company="Strong Capital",
        location="Bengaluru, Karnataka",
        description="Python and C++ market data systems. Join our quantitative research team with rigorous testing and production observability.",
        canonical_url="https://example.test/1",
    )
    values.update(changes)
    return Job(**values)  # type: ignore[arg-type]


def test_disallowed_location_fails_before_scoring() -> None:
    decision = score_job(job(location="Delhi"), CRITERIA)

    assert not decision.eligible
    assert decision.score == 0
    assert "location" in decision.reasons[0]


def test_team_quality_requires_explicit_evidence() -> None:
    strong = score_job(job(), CRITERIA)
    vague = score_job(job(description="Python developer needed."), CRITERIA)

    assert strong.components["team_quality"] > vague.components["team_quality"]
    assert any("team" in reason for reason in strong.reasons)


def test_rank_jobs_sorts_eligible_jobs_by_descending_score() -> None:
    ranked = rank_jobs(
        [job(external_id="2", description="Python role."), job(external_id="1")],
        CRITERIA,
    )

    assert [item.job.external_id for item in ranked] == ["1", "2"]
