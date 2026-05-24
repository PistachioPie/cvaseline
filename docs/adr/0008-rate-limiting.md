# ADR-0008: Rate Limiting — IP-Based Per-User + Global Daily Cap

## Status
Accepted

## Context
The hosted demo uses the owner's Groq API key (stored in Streamlit Secrets). Without rate limiting, any user could refresh the page and consume unlimited API quota, potentially exhausting the free tier or incurring costs. Session-based limiting was rejected because Streamlit sessions reset on page refresh, making it trivially bypassable.

## Decision
Two-layer rate limiting using `st.cache_resource` (persists across all sessions in the same running app instance):

1. **Per-IP limit**: 3 analyses per IP address per day. IP extracted from Streamlit request context.
2. **Global daily cap**: 50 analyses per day across all users combined.

Both counters reset at midnight (checked by comparing stored date against `datetime.date.today()`).

Groq's own free-tier daily token limit acts as a hard backstop beneath both layers.

**After limit is hit**: Display message — *"You've used your 3 free analyses today."* — with two options: (A) enter your own Groq API key (free at console.groq.com), or (B) return tomorrow.

## Consequences
- IP-based limiting is not foolproof (VPNs, shared office IPs) but is appropriate for a portfolio demo audience.
- No database or external persistence required — `st.cache_resource` is sufficient.
- Users who want unlimited access can use their own free Groq key — this also demonstrates API key security awareness in the codebase (`.env.example` pattern).
- Groq free tier is the ultimate safety net; worst case is the app returns an API error for the day, not unbounded cost.
