from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from plaid_pilot.__main__ import main


def test_module_help_describes_safe_workflow() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "plaid_pilot", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "run" in result.stdout
    assert "analytics" in result.stdout
    assert "dry_run" in result.stdout


def test_cli_run_and_analytics_execute_fixture_workflow(tmp_path: Path, capsys: object) -> None:
    config = tmp_path / "pilot.toml"
    config.write_text(
        '[automation]\nmode="dry_run"\n'
        '[storage]\ndatabase_path="' + (tmp_path / "pilot.sqlite3").as_posix() + '"\n'
        'artifact_dir="' + (tmp_path / "artifacts").as_posix() + '"\n'
        '[criteria]\nrole_families=["quant developer","backend software engineer"]\n'
        'locations=["Hyderabad","Bengaluru"]\nskill_keywords=["python","market data","fastapi"]\n'
        'minimum_score=30\n',
        encoding="utf-8",
    )

    assert main(["init", "--config", str(config)]) == 0
    assert main(["run", "--config", str(config), "--mode", "dry_run"]) == 0
    assert main(["analytics", "--config", str(config)]) == 0

    output = capsys.readouterr().out  # type: ignore[attr-defined]
    assert '"tailored": 2' in output
    assert '"applications": 2' in output
