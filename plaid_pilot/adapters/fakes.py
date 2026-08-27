from __future__ import annotations

from dataclasses import dataclass, field

from plaid_pilot.domain.models import Candidate, Evidence, Job


@dataclass(slots=True)
class FakeDiscovery:
    jobs: list[Job]
    source: str = "fixture"

    def discover(self) -> list[Job]:
        return list(self.jobs)


@dataclass(slots=True)
class FakeSubmitter:
    supports_submission: bool = True
    submissions: list[tuple[str, str]] = field(default_factory=list)

    def submit(self, job: Job, resume_path: str) -> str:
        self.submissions.append((job.canonical_url, resume_path))
        return f"fake-{len(self.submissions)}"


def sample_candidate() -> Candidate:
    return Candidate(
        name="Rakheeb Shaik",
        location="Hyderabad, India",
        headline="Quantitative Analyst & Algorithmic Trader | Electronic Execution & Trading Systems",
        evidence=(
            Evidence("profile", "profile", "Quantitative analyst and algorithmic trader researching, building, deploying, and monitoring systematic US equity and ETF strategies.", ("quantitative", "algorithmic trading")),
            Evidence("skills", "skills", "Python, R, KDB+/q, SQL, Pandas, NumPy, time-series analysis, backtesting, APIs, FastAPI, PostgreSQL, Docker.", ("python", "kdb+", "sql", "fastapi", "postgresql", "docker")),
            Evidence("requitybot", "project", "Requitybot - built market-data handling, confirmed-bar signals, broker order routing, position management, ATR risk controls, slippage analysis, and performance reporting.", ("market data", "execution", "vwap", "slippage", "python", "kdb+")),
            Evidence("platform", "project", "Equity Bot Platform - architected a multi-tenant FastAPI, PostgreSQL and React trading management system with dashboards, Docker setup, seed data, and documentation.", ("backend", "fastapi", "postgresql", "docker", "react")),
            Evidence("experience", "experience", "Algorithmic Trader at Shah Equity since July 2025, executing and analyzing intraday and swing US equity and ETF strategies in a live P&L environment.", ("algorithmic trading", "risk", "equities")),
            Evidence("education", "education", "B.Tech in Computer Science Engineering with AI/ML specialization, NRI University, 2025.", ("computer science", "ai", "ml")),
        ),
    )


def sample_jobs() -> list[Job]:
    return [
        Job("fixture", "quant-1", "Quant Developer", "Vertex Markets", "Bengaluru", "Build Python market data and execution analytics with a quantitative research team, rigorous testing, and production observability.", "https://example.test/jobs/quant-1"),
        Job("fixture", "backend-1", "Backend Software Engineer", "Delta Systems", "Hyderabad", "Build Python FastAPI PostgreSQL backend services for electronic trading with an engineering team and code review.", "https://example.test/jobs/backend-1"),
        Job("fixture", "outside-1", "Quant Developer", "Outside Firm", "Delhi", "Python research role.", "https://example.test/jobs/outside-1"),
    ]

