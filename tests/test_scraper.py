from unittest.mock import MagicMock, patch
from scraper import fetch_jd

LONG_TEXT = "x" * 200


def _mock_response(text: str, status: int = 200):
    resp = MagicMock()
    resp.status_code = status
    resp.text = text
    resp.raise_for_status = MagicMock()
    if status >= 400:
        resp.raise_for_status.side_effect = Exception("HTTP error")
    return resp


def test_success_returns_text_and_true():
    with patch("scraper.requests.get", return_value=_mock_response(LONG_TEXT)):
        text, ok = fetch_jd("https://example.com/job")
    assert ok is True
    assert text == LONG_TEXT


def test_jina_prefix_is_prepended():
    captured = {}

    def fake_get(url, **kwargs):
        captured["url"] = url
        return _mock_response(LONG_TEXT)

    with patch("scraper.requests.get", side_effect=fake_get):
        fetch_jd("https://example.com/job")

    assert captured["url"] == "https://r.jina.ai/https://example.com/job"


def test_short_response_returns_false():
    with patch("scraper.requests.get", return_value=_mock_response("short")):
        text, ok = fetch_jd("https://example.com/job")
    assert ok is False
    assert text == ""


def test_non_200_returns_false():
    with patch("scraper.requests.get", return_value=_mock_response("", status=403)):
        text, ok = fetch_jd("https://example.com/job")
    assert ok is False


def test_timeout_returns_false():
    import requests

    with patch("scraper.requests.get", side_effect=requests.exceptions.Timeout):
        text, ok = fetch_jd("https://example.com/job")
    assert ok is False
    assert text == ""
