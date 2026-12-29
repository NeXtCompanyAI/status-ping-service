"""Status ping utility: report the status of a named service.

The package exposes a single public function, :func:`ping_status`, which
returns JSON-ready data and performs no I/O and no network call.
"""

from __future__ import annotations

__all__ = ["ping_status"]


def ping_status(service_name: str) -> dict:
    """Return the status of ``service_name``.

    The result is exactly ``{'service': service_name, 'status': 'ok'}``:
    the service name is echoed unchanged and the status is always ``'ok'``.
    """
    return {"service": service_name, "status": "ok"}
