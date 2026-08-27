from __future__ import annotations

import argparse
from collections.abc import Sequence
from dataclasses import asdict, replace
import json
from pathlib import Path

from plaid_pilot.adapters.fakes import FakeDiscovery, FakeSubmitter, sample_candidate, sample_jobs
from plaid_pilot.config import ConfigError, load_config
from plaid_pilot.domain.models import SubmissionMode
from plaid_pilot.services.analytics import analytics
from plaid_pilot.services.workflow import Workflow
from plaid_pilot.storage.repository import Repository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="plaid-pilot",
        description="Policy-gated job discovery and application workflow (dry_run by default).",
    )
    subparsers = parser.add_subparsers(dest="command")

    run_parser = subparsers.add_parser("run", help="Run discovery and tailoring")
    run_parser.add_argument("--config", default="config/example.toml")
    run_parser.add_argument(
        "--mode",
        choices=("dry_run", "approval_required", "auto_submit"),
        default="dry_run",
    )

    analytics_parser = subparsers.add_parser("analytics", help="Show workflow analytics")
    analytics_parser.add_argument("--config", default="config/example.toml")

    init_parser = subparsers.add_parser("init", help="Initialize local storage")
    init_parser.add_argument("--config", default="config/example.toml")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    try:
        config = load_config(Path(args.config))
        repository = Repository(Path(config.database_path))
        if args.command == "init":
            print(json.dumps({"database": config.database_path, "mode": config.mode.value}, sort_keys=True))
        elif args.command == "analytics":
            print(json.dumps(analytics(repository), sort_keys=True))
        elif args.command == "run":
            mode = SubmissionMode(args.mode)
            if mode is SubmissionMode.AUTO_SUBMIT and not config.acknowledge_live_submission:
                raise ConfigError("auto_submit requires acknowledge_live_submission = true")
            active_config = replace(config, mode=mode)
            result = Workflow(
                active_config,
                repository,
                FakeDiscovery(sample_jobs()),
                FakeSubmitter(),
                Path(config.artifact_dir),
            ).run(sample_candidate())
            print(json.dumps(asdict(result), sort_keys=True))
    except ConfigError as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
