"""Command line interface: ``python3 -m status_ping <service_name>``.

Prints the JSON encoding of :func:`status_ping.ping_status` to stdout and
exits with code 0. A missing service name is a usage error and exits with
code 2.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Optional, Sequence

from status_ping import ping_status


def build_parser() -> argparse.ArgumentParser:
    """Return the argument parser for the command line interface."""
    parser = argparse.ArgumentParser(
        prog="python3 -m status_ping",
        description="Print the status of a service as JSON.",
    )
    parser.add_argument("service_name", help="name of the service to ping")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run the command line interface and return the process exit code."""
    args = build_parser().parse_args(argv)
    print(json.dumps(ping_status(args.service_name)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
