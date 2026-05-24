"""Tests for rate_limiter.check_rate_limit()."""
import datetime
from rate_limiter import check_rate_limit, RateLimitResult

TODAY = datetime.date(2026, 5, 24)
TOMORROW = datetime.date(2026, 5, 25)


def _stores():
    """Fresh injectable in-memory stores."""
    return {}, {}


def test_first_request_allowed():
    ip_store, global_store = _stores()
    result = check_rate_limit("1.2.3.4", ip_store=ip_store, global_store=global_store, today=TODAY)
    assert isinstance(result, RateLimitResult)
    assert result.allowed is True


def test_third_request_allowed():
    ip_store, global_store = _stores()
    for _ in range(2):
        check_rate_limit("1.2.3.4", ip_store=ip_store, global_store=global_store, today=TODAY)
    result = check_rate_limit("1.2.3.4", ip_store=ip_store, global_store=global_store, today=TODAY)
    assert result.allowed is True


def test_fourth_request_blocked():
    ip_store, global_store = _stores()
    for _ in range(3):
        check_rate_limit("1.2.3.4", ip_store=ip_store, global_store=global_store, today=TODAY)
    result = check_rate_limit("1.2.3.4", ip_store=ip_store, global_store=global_store, today=TODAY)
    assert result.allowed is False
    assert result.reason != ""


def test_different_ips_are_independent():
    ip_store, global_store = _stores()
    for _ in range(3):
        check_rate_limit("1.2.3.4", ip_store=ip_store, global_store=global_store, today=TODAY)
    result = check_rate_limit("9.9.9.9", ip_store=ip_store, global_store=global_store, today=TODAY)
    assert result.allowed is True


def test_global_cap_blocks_at_51():
    ip_store, global_store = _stores()
    for i in range(50):
        check_rate_limit(f"10.0.0.{i % 254 + 1}", ip_store=ip_store, global_store=global_store, today=TODAY)
    result = check_rate_limit("192.168.1.1", ip_store=ip_store, global_store=global_store, today=TODAY)
    assert result.allowed is False
    assert result.reason != ""


def test_ip_counter_resets_on_new_date():
    ip_store, global_store = _stores()
    for _ in range(3):
        check_rate_limit("1.2.3.4", ip_store=ip_store, global_store=global_store, today=TODAY)
    # Next day — counter should reset
    result = check_rate_limit("1.2.3.4", ip_store=ip_store, global_store=global_store, today=TOMORROW)
    assert result.allowed is True


def test_global_counter_resets_on_new_date():
    ip_store, global_store = _stores()
    for i in range(50):
        check_rate_limit(f"10.0.0.{i % 254 + 1}", ip_store=ip_store, global_store=global_store, today=TODAY)
    result = check_rate_limit("192.168.1.1", ip_store=ip_store, global_store=global_store, today=TOMORROW)
    assert result.allowed is True
