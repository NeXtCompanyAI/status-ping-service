"""Acceptance tests for the status ping utility.

They check the product end to end against its acceptance criteria: the
library result, the command line output and exit code, and the behaviour of
the ``scripts/test`` runner. No test performs an external network call.
"""

import ast
import json
import shutil
import subprocess
import sys
from pathlib import Path

from status_ping import ping_status

REPO_ROOT = Path(__file__).resolve().parents[1]
TEST_RUNNER = REPO_ROOT / "scripts" / "test"

# Modules that would let the product or a test reach the network.
NETWORK_MODULES = {
    "asyncio",
    "ftplib",
    "http",
    "httpx",
    "requests",
    "smtplib",
    "socket",
    "ssl",
    "telnetlib",
    "urllib",
    "urllib3",
}


def run_cli(*args):
    """Run ``python3 -m status_ping`` in a subprocess from the repository root."""
    return subprocess.run(
        [sys.executable, "-m", "status_ping", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )


def test_ping_status_returns_exactly_the_service_and_an_ok_status():
    assert ping_status("payments") == {"service": "payments", "status": "ok"}


def test_ping_status_echoes_the_service_name_unchanged():
    assert ping_status("Payments API") == {"service": "Payments API", "status": "ok"}


def test_cli_prints_the_json_output_and_exits_zero():
    result = run_cli("payments")

    assert result.returncode == 0
    assert result.stdout == '{"service": "payments", "status": "ok"}\n'
    assert json.loads(result.stdout) == {"service": "payments", "status": "ok"}


def test_cli_prints_the_json_output_for_any_service_name():
    result = run_cli("billing-api")

    assert result.returncode == 0
    assert json.loads(result.stdout) == {"service": "billing-api", "status": "ok"}


def test_scripts_test_exists_and_runs_the_pytest_suite():
    assert TEST_RUNNER.is_file()
    assert "pytest" in TEST_RUNNER.read_text(encoding="utf-8")


def test_scripts_test_exits_non_zero_when_a_test_fails(tmp_path):
    project = tmp_path / "project"
    shutil.copytree(REPO_ROOT / "status_ping", project / "status_ping")
    shutil.copytree(REPO_ROOT / "scripts", project / "scripts")
    (project / "tests").mkdir()
    for name in ("test_ping_status.py", "test_cli.py"):
        shutil.copy2(REPO_ROOT / "tests" / name, project / "tests" / name)
    (project / "tests" / "test_always_fails.py").write_text(
        "def test_always_fails():\n    assert False\n", encoding="utf-8"
    )

    result = subprocess.run(
        ["bash", "scripts/test"],
        cwd=project,
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0


def test_no_product_or_test_module_imports_a_network_module():
    offenders = []
    for directory in ("status_ping", "tests"):
        for path in sorted((REPO_ROOT / directory).rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    modules = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    modules = [node.module or ""]
                else:
                    continue
                for module in modules:
                    if module.split(".")[0] in NETWORK_MODULES:
                        offenders.append(f"{path.relative_to(REPO_ROOT)}: {module}")

    assert offenders == []
