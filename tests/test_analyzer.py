"""Tests for analyzer.analyze()."""
import pytest
from analyzer import analyze, AnalysisResult, AnalysisError

FIXTURE_RESPONSE = """{
  "domain": "Financial Technology",
  "scores": {
    "technical": 82,
    "domain_knowledge": 70,
    "experience": 75,
    "ats_keywords": 65,
    "soft_skills": 88
  },
  "explanations": {
    "technical": "Strong Python and SQL skills match the JD.",
    "domain_knowledge": "Some fintech exposure but limited payments experience.",
    "experience": "4 years backend experience, JD asks for 3+.",
    "ats_keywords": "Missing 'KYC', 'AML', 'regulatory compliance' keywords.",
    "soft_skills": "Leadership and communication well demonstrated."
  },
  "recommended_sections_to_rewrite": ["EXPERIENCE", "SKILLS"]
}"""


def _fake_chat(messages):
    return FIXTURE_RESPONSE


def test_analyze_returns_analysis_result():
    result = analyze("cv text", "jd text", chat_fn=_fake_chat)
    assert isinstance(result, AnalysisResult)


def test_analyze_domain_extracted():
    result = analyze("cv text", "jd text", chat_fn=_fake_chat)
    assert result.domain == "Financial Technology"


def test_analyze_scores_correct():
    result = analyze("cv text", "jd text", chat_fn=_fake_chat)
    assert result.scores["technical"] == 82
    assert result.scores["soft_skills"] == 88
    assert all(0 <= v <= 100 for v in result.scores.values())


def test_analyze_explanations_present():
    result = analyze("cv text", "jd text", chat_fn=_fake_chat)
    assert "Python" in result.explanations["technical"]
    assert len(result.explanations) == 5


def test_analyze_recommended_sections():
    result = analyze("cv text", "jd text", chat_fn=_fake_chat)
    assert result.recommended_sections == ["EXPERIENCE", "SKILLS"]


def test_analyze_malformed_json_raises_analysis_error():
    def bad_chat(messages):
        return "not json at all"

    with pytest.raises(AnalysisError):
        analyze("cv text", "jd text", chat_fn=bad_chat)


def test_analyze_missing_scores_key_raises_analysis_error():
    def missing_key_chat(messages):
        return '{"domain": "Tech", "explanations": {}, "recommended_sections_to_rewrite": []}'

    with pytest.raises(AnalysisError):
        analyze("cv text", "jd text", chat_fn=missing_key_chat)
