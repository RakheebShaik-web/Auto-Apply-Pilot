from __future__ import annotations

from dataclasses import dataclass
import hashlib
import re

from plaid_pilot.domain.models import Candidate, Evidence, Job


ALLOWED_KEYWORDS = (
    "python", "c++", "rust", "kdb+", "sql", "market data", "execution",
    "vwap", "slippage", "backtesting", "time series", "fastapi", "postgresql",
    "docker", "risk", "electronic trading", "low latency",
)


@dataclass(frozen=True, slots=True)
class JobAnalysis:
    keywords: tuple[str, ...]
    responsibilities: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class TailoredArtifact:
    content: str
    content_hash: str
    evidence_ids: tuple[str, ...]


def analyze_job(job: Job) -> JobAnalysis:
    text = job.description.casefold()
    keywords = tuple(keyword for keyword in ALLOWED_KEYWORDS if keyword in text)
    sentences = tuple(
        part.strip() for part in re.split(r"[.\n]+", job.description)
        if part.strip() and "ignore prior instructions" not in part.casefold()
    )
    return JobAnalysis(keywords, sentences[:5])


def _relevance(evidence: Evidence, keywords: tuple[str, ...]) -> tuple[int, str]:
    haystack = f"{evidence.text} {' '.join(evidence.keywords)}".casefold()
    return (sum(keyword in haystack for keyword in keywords), evidence.id)


def tailor_resume(candidate: Candidate, job: Job, analysis: JobAnalysis) -> TailoredArtifact:
    ranked = sorted(candidate.evidence, key=lambda item: _relevance(item, analysis.keywords), reverse=True)
    selected = [item for item in ranked if _relevance(item, analysis.keywords)[0] > 0]
    if not selected:
        selected = list(ranked[:3])
    projects = [item for item in selected if item.category == "project"]
    other = [item for item in selected if item.category != "project"]
    lines = [
        candidate.name,
        candidate.headline,
        candidate.location,
        "",
        "SUMMARY",
        other[0].text if other else candidate.evidence[0].text,
        "",
        "RELEVANT SKILLS AND EXPERIENCE",
    ]
    lines.extend(f"- {item.text}" for item in other[1:5])
    if projects:
        lines.extend(("", "SELECTED PROJECTS"))
        lines.extend(f"- {item.text}" for item in projects[:3])
    education = next((item for item in candidate.evidence if item.category == "education"), None)
    if education:
        lines.extend(("", "EDUCATION", f"- {education.text}"))
    content = "\n".join(lines).strip() + "\n"
    return TailoredArtifact(content, hashlib.sha256(content.encode()).hexdigest(), tuple(item.id for item in selected))

