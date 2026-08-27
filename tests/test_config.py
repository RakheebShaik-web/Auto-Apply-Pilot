from __future__ import annotations

from pathlib import Path

import pytest

from plaid_pilot.config import ConfigError, load_config
from plaid_pilot.domain.models import SubmissionMode


def test_example_config_contains_approved_defaults() -> None:
    config = load_config(Path("config/example.toml"))

    assert config.mode is SubmissionMode.DRY_RUN
    assert set(config.criteria.locations) == {
        "Hyderabad",
        "Bengaluru",
        "Chennai",
        "Mumbai",
        "Pune",
    }
    assert "quant developer" in config.criteria.role_families
    assert "low-latency c++" in config.criteria.role_families
    assert config.criteria.team_quality_weight > 0


def test_auto_submit_requires_explicit_acknowledgement(tmp_path: Path) -> None:
    path = tmp_path / "unsafe.toml"
    path.write_text(
        '[automation]\nmode = "auto_submit"\nacknowledge_live_submission = false\n'
        '[criteria]\nrole_families = ["quant developer"]\nlocations = ["Pune"]\n',
        encoding="utf-8",
    )

    with pytest.raises(ConfigError, match="acknowledge_live_submission"):
        load_config(path)

