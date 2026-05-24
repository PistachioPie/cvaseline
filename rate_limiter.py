"""IP-based per-user (3/day) and global (50/day) rate limiting via st.cache_resource."""
import datetime
from dataclasses import dataclass

IP_LIMIT = 3
GLOBAL_LIMIT = 50


@dataclass
class RateLimitResult:
    allowed: bool
    reason: str


def check_rate_limit(
    ip: str,
    ip_store: dict | None = None,
    global_store: dict | None = None,
    today: datetime.date | None = None,
) -> RateLimitResult:
    """Check both rate limits and increment counters if allowed.

    ip_store / global_store are injectable for tests; production uses st.cache_resource dicts.
    """
    if ip_store is None or global_store is None:
        ip_store, global_store = _get_stores()
    if today is None:
        today = datetime.date.today()

    # Reset global counter if it's a new day
    if global_store.get("date") != today:
        global_store["date"] = today
        global_store["count"] = 0

    if global_store["count"] >= GLOBAL_LIMIT:
        return RateLimitResult(allowed=False, reason="global_limit")

    # Reset per-IP counter if it's a new day
    entry = ip_store.get(ip)
    if entry is None or entry["date"] != today:
        ip_store[ip] = {"date": today, "count": 0}

    if ip_store[ip]["count"] >= IP_LIMIT:
        return RateLimitResult(
            allowed=False,
            reason=f"You've used your {IP_LIMIT} free analyses today.",
        )

    ip_store[ip]["count"] += 1
    global_store["count"] += 1
    return RateLimitResult(allowed=True, reason="")


def _get_stores():
    """Return the app-wide cache_resource stores (only called in production)."""
    import streamlit as st

    @st.cache_resource
    def _ip_store():
        return {}

    @st.cache_resource
    def _global_store():
        return {}

    return _ip_store(), _global_store()
