"""Fetch job description text from a URL via Jina AI Reader, with manual-paste fallback."""
import requests

JINA_PREFIX = "https://r.jina.ai/"
MIN_LENGTH = 100
TIMEOUT = 15


def fetch_jd(url: str) -> tuple[str, bool]:
    """Return (text, success). success=False when caller should show manual paste."""
    try:
        resp = requests.get(JINA_PREFIX + url, timeout=TIMEOUT, headers={"Accept": "text/plain"})
        resp.raise_for_status()
        text = resp.text.strip()
        if len(text) >= MIN_LENGTH:
            return text, True
        return "", False
    except Exception:
        return "", False
