"""Tests for rewriter.rewrite()."""
import pytest
from cv_parser import CVDocument, CVSection
from rewriter import rewrite, RewriteResult, RewriteError

FIXTURE_RESPONSE = """{
  "rewrites": {
    "EXPERIENCE": "Led a team of 5 engineers delivering high-throughput payment systems.",
    "SKILLS": "Python, SQL, Docker, Kubernetes, AWS, KYC/AML compliance tooling."
  }
}"""


def _fake_chat(messages):
    return FIXTURE_RESPONSE


def _cv_doc():
    return CVDocument(
        file_type="docx",
        sections=[
            CVSection(name="EXPERIENCE", text="Software Engineer at Acme Corp.", bbox=None),
            CVSection(name="SKILLS", text="Python, SQL, Docker.", bbox=None),
            CVSection(name="EDUCATION", text="BSc Computer Science.", bbox=None),
        ],
        raw_text="",
    )


def test_rewrite_returns_rewrite_result():
    result = rewrite(_cv_doc(), ["EXPERIENCE", "SKILLS"], "some JD", chat_fn=_fake_chat)
    assert isinstance(result, RewriteResult)


def test_rewrite_contains_selected_sections():
    result = rewrite(_cv_doc(), ["EXPERIENCE", "SKILLS"], "some JD", chat_fn=_fake_chat)
    assert "EXPERIENCE" in result.rewrites
    assert "SKILLS" in result.rewrites


def test_rewrite_text_is_nonempty():
    result = rewrite(_cv_doc(), ["EXPERIENCE", "SKILLS"], "some JD", chat_fn=_fake_chat)
    assert len(result.rewrites["EXPERIENCE"]) > 0
    assert len(result.rewrites["SKILLS"]) > 0


def test_rewrite_unselected_section_not_in_result():
    result = rewrite(_cv_doc(), ["SKILLS"], "some JD", chat_fn=_fake_chat)
    assert "EDUCATION" not in result.rewrites


def test_rewrite_malformed_json_raises_rewrite_error():
    def bad_chat(messages):
        return "not json"

    with pytest.raises(RewriteError):
        rewrite(_cv_doc(), ["SKILLS"], "some JD", chat_fn=bad_chat)


def test_rewrite_missing_rewrites_key_raises_rewrite_error():
    def bad_structure(messages):
        return '{"sections": {}}'

    with pytest.raises(RewriteError):
        rewrite(_cv_doc(), ["SKILLS"], "some JD", chat_fn=bad_structure)


def test_rewrite_system_prompt_mentions_no_invention(monkeypatch):
    """The prompt sent to the LLM must instruct it not to invent experience."""
    captured = []

    def capture_chat(messages):
        captured.extend(messages)
        return FIXTURE_RESPONSE

    rewrite(_cv_doc(), ["SKILLS"], "some JD", chat_fn=capture_chat)
    system_content = next(m["content"] for m in captured if m["role"] == "system")
    assert "invent" in system_content.lower() or "fabricat" in system_content.lower()
