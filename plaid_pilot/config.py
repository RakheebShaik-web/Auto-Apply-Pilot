from __future__ import annotations

from pathlib import Path
import tomllib
from typing import Any

from plaid_pilot.domain.models import AppConfig, Criteria, SubmissionMode


class ConfigError(ValueError):
    """Raised when configuration is unsafe or incomplete."""


def _strings(section: dict[str, Any], key: str) -> tuple[str, ...]:
    value = section.get(key)
    if not isinstance(value, list) or not value or not all(isinstance(x, str) and x.strip() for x in value):
        raise ConfigError(f"criteria.{key} must be a non-empty string list")
    return tuple(x.strip() for x in value)


def load_config(path: Path) -> AppConfig:
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ConfigError(f"cannot load configuration: {exc}") from exc

    automation = raw.get("automation", {})
    criteria_raw = raw.get("criteria", {})
    try:
        mode = SubmissionMode(automation.get("mode", "dry_run"))
    except ValueError as exc:
        raise ConfigError("automation.mode is invalid") from exc
    acknowledged = automation.get("acknowledge_live_submission", False)
    if mode is SubmissionMode.AUTO_SUBMIT and acknowledged is not True:
        raise ConfigError("auto_submit requires acknowledge_live_submission = true")

    weights = {
        "title_weight": float(criteria_raw.get("title_weight", 45)),
        "skills_weight": float(criteria_raw.get("skills_weight", 35)),
        "team_quality_weight": float(criteria_raw.get("team_quality_weight", 20)),
    }
    if any(value < 0 for value in weights.values()) or sum(weights.values()) <= 0:
        raise ConfigError("criteria weights must be non-negative with a positive total")

    criteria = Criteria(
        role_families=tuple(x.casefold() for x in _strings(criteria_raw, "role_families")),
        locations=_strings(criteria_raw, "locations"),
        minimum_score=float(criteria_raw.get("minimum_score", 55)),
        skill_keywords=tuple(x.casefold() for x in criteria_raw.get("skill_keywords", [])),
        excluded_companies=tuple(x.casefold() for x in criteria_raw.get("excluded_companies", [])),
        excluded_keywords=tuple(x.casefold() for x in criteria_raw.get("excluded_keywords", [])),
        **weights,
    )
    storage = raw.get("storage", {})
    limits = raw.get("limits", {})
    return AppConfig(
        mode=mode,
        acknowledge_live_submission=bool(acknowledged),
        database_path=str(storage.get("database_path", "data/plaid_pilot.sqlite3")),
        artifact_dir=str(storage.get("artifact_dir", "data/artifacts")),
        daily_submission_limit=int(limits.get("daily_submissions", 10)),
        criteria=criteria,
    )

