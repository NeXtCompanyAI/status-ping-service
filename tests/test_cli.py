"""Tests for the ``python3 -m status_ping`` command line interface."""

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args):
    """Run the CLI in a subprocess from the repository root."""
    return subprocess.run(
        [sys.executable, "-m", "status_ping", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )


def test_cli_prints_json_and_exits_zero():
    result = run_cli("payments")

    assert result.returncode == 0
    assert json.loads(result.stdout) == {"service": "payments", "status": "ok"}


def test_cli_stdout_is_only_the_json_document():
    result = run_cli("payments")

    assert result.stdout == '{"service": "payments", "status": "ok"}\n'
    assert result.stderr == ""


def test_cli_accepts_the_service_name_as_an_argument():
    result = run_cli("billing-api")

    assert result.returncode == 0
    assert json.loads(result.stdout)["service"] == "billing-api"


def test_cli_missing_argument_is_a_usage_error():
    result = run_cli()

    assert result.returncode == 2
    assert result.stdout == ""
    assert "usage" in result.stderr.lower()
