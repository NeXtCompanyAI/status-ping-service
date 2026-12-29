"""Tests for the ping_status health check function."""

import pytest

from status_ping import ping_status


@pytest.mark.parametrize(
    "service_name",
    ["payments", "auth", "search-api", "Payments API", "service_1", ""],
)
def test_ping_status_returns_exact_result(service_name):
    assert ping_status(service_name) == {"service": service_name, "status": "ok"}


def test_ping_status_returns_exactly_two_keys_in_order():
    result = ping_status("payments")

    assert list(result) == ["service", "status"]
    assert len(result) == 2


def test_ping_status_echoes_service_name_unchanged():
    assert ping_status("Payments API")["service"] == "Payments API"


def test_ping_status_status_is_always_ok():
    assert ping_status("payments")["status"] == "ok"
    assert ping_status("unknown-service")["status"] == "ok"


def test_ping_status_returns_a_fresh_dict_per_call():
    first = ping_status("payments")
    second = ping_status("payments")

    assert first == second
    assert first is not second
