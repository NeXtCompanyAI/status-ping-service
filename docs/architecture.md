# Architecture

`status-ping-service` is a minimal status ping utility: one Python function that reports the
status of a named service as JSON-ready data, and a command line interface that prints that
JSON. It makes no network calls and has no runtime dependencies beyond the Python standard
library.

## Stack

| Choice | Why |
| --- | --- |
| Python 3 (3.9 or newer), standard library only | The whole product is a dictionary lookup plus JSON serialisation. `json`, `argparse` and `sys` cover it, so there is nothing to install, pin or audit at runtime, and the utility runs anywhere a Python 3 interpreter exists. |
| No third-party runtime dependencies | Keeps the deliverable a single importable package with no dependency resolution, no lockfile and no supply-chain surface. |
| pytest (development/test dependency only) | Plain `assert` statements, small fixtures and a clear failure report; it is the test runner the project standardises on. It is never imported by the product code. |
| bash `scripts/test` runner | One entry point that runs the whole suite locally and in CI, and exits non-zero when a test fails. |
| GitHub Actions (`.github/workflows/ci.yml`, `cd.yml`) | Already in the repository: `ci` runs `bash scripts/test` on pull requests and on `main`; `cd` publishes the release. |

No web framework, database, message broker or container runtime is part of the stack: the
product exposes no network service and stores no state.

## Components

- **Health check module** (`status_ping/__init__.py`) — the public function `ping_status`.
  Pure, deterministic, no I/O.
- **CLI** (`status_ping/__main__.py`) — parses the service name argument, calls `ping_status`
  and writes the JSON result to stdout.
- **Test suite** (`tests/`) — pytest tests for the function, for the CLI and for the
  acceptance criteria of the product.
- **Test runner** (`scripts/test`) — bash script that runs the suite.

## Interfaces

The product exposes two interfaces and no HTTP/REST endpoints.

### Library API

```python
from status_ping import ping_status

ping_status("payments")
# {'service': 'payments', 'status': 'ok'}
```

- Signature: `ping_status(service_name: str) -> dict`
- Returns exactly `{'service': service_name, 'status': 'ok'}` — the same two keys, in that
  order, with `service` echoing the argument unchanged.
- `service_name` is returned as given; the function performs no validation, no I/O and no
  network call, so it always succeeds for any string input.

### Command line interface

```bash
python3 -m status_ping payments
```

- Invocation: `python3 -m status_ping <service_name>` from the repository root (or from any
  directory where the package is importable).
- Request: exactly one positional argument, the service name.
- Response: the JSON encoding of `ping_status(service_name)` on stdout, followed by a newline:

  ```json
  {"service": "payments", "status": "ok"}
  ```

- Status codes: `0` on success. A missing service name argument is a usage error and exits
  with code `2` (the standard `argparse` behaviour), with the usage message on stderr and
  nothing on stdout.
- The CLI writes nothing to stdout except the JSON document, so its output can be piped into
  `jq` or any other JSON consumer.

## Data model

The product holds no persistent state and no database. The only data structure is the result
of a ping:

| Field | Type | Description |
| --- | --- | --- |
| `service` | string | The service name passed to `ping_status`, echoed unchanged. |
| `status` | string | Always `"ok"` for a reachable service name. |

## Repository layout

```
status_ping/
  __init__.py        # public API: ping_status(service_name) -> dict
  __main__.py        # CLI entry point: python3 -m status_ping <service_name>
tests/
  test_ping_status.py  # tests for the health check function
  test_cli.py          # tests for the CLI output and exit code
  test_acceptance.py   # end-to-end acceptance tests for the library, the CLI and the runner
scripts/
  test               # bash runner: runs the pytest suite, exits non-zero on failure
docs/
  architecture.md    # this document
.github/
  workflows/ci.yml   # runs bash scripts/test on pull requests and main
  workflows/cd.yml   # release workflow
README.md
```

All tests live under `tests/`; no test code lives inside the package.

## Running locally

No installation step is needed — the package is imported from the repository root.

```bash
# library
python3 -c "from status_ping import ping_status; print(ping_status('payments'))"

# CLI
python3 -m status_ping payments
```

## Testing

```bash
bash scripts/test
```

- `scripts/test` is an executable bash script that runs `python3 -m pytest -q` from the
  repository root and exits non-zero if any test fails. Running pytest as a module puts the
  repository root on `sys.path`, so `import status_ping` works without installing the package.
- pytest is the only test dependency: `python3 -m pip install pytest`.
- The suite covers both behaviours required of the product:
  - `ping_status(service_name)` returns exactly `{'service': service_name, 'status': 'ok'}`
    for several service names.
  - The CLI prints the JSON output of `ping_status` to stdout and exits with code `0`.
- `tests/test_acceptance.py` checks the acceptance criteria end to end: the exact
  `ping_status` result, the CLI JSON output and exit code `0`, that `scripts/test` runs the
  pytest suite and exits non-zero when a test fails, and that no product or test module
  imports a network module.
- No test performs an external network call: the product makes none, and the CLI tests run the
  module in a subprocess with `sys.executable` and assert on stdout and the exit code. Tests
  need no network and no external services.
- CI runs the same script: `.github/workflows/ci.yml` executes `bash scripts/test` on every
  pull request and on `main`.

## Shipping

The product does not ship as a container, so there is no `Dockerfile` and no image to build or
publish. It is delivered as source from the repository: the `status_ping` package and its CLI
are the deliverable, and a release tag is the published version. The container steps in
`ci.yml` and `cd.yml` are conditional on a `Dockerfile` existing and are therefore skipped.
