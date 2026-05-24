"""Score CV–JD match across 5 dynamic categories and recommend sections to rewrite."""
import json
from dataclasses import dataclass


SCORE_KEYS = ("technical", "domain_knowledge", "experience", "ats_keywords", "soft_skills")

SYSTEM_PROMPT = """You are an expert CV analyst. Given a job description and a CV, score the match across five categories and recommend which CV sections to rewrite.

Respond with ONLY valid JSON in exactly this schema — no markdown, no extra text:
{
  "domain": "<detected industry/domain of the JD>",
  "scores": {
    "technical": <0-100>,
    "domain_knowledge": <0-100>,
    "experience": <0-100>,
    "ats_keywords": <0-100>,
    "soft_skills": <0-100>
  },
  "explanations": {
    "technical": "<one sentence>",
    "domain_knowledge": "<one sentence>",
    "experience": "<one sentence>",
    "ats_keywords": "<one sentence>",
    "soft_skills": "<one sentence>"
  },
  "recommended_sections_to_rewrite": ["<section name>", ...]
}"""


@dataclass
class AnalysisResult:
    domain: str
    scores: dict[str, int]
    explanations: dict[str, str]
    recommended_sections: list[str]


class AnalysisError(Exception):
    pass


def analyze(cv_text: str, jd_text: str, chat_fn=None) -> AnalysisResult:
    """Score the CV against the JD. chat_fn(messages) -> str; uses Groq by default."""
    if chat_fn is None:
        chat_fn = _groq_chat

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Job Description:\n{jd_text}\n\nCV:\n{cv_text}"},
    ]

    raw = chat_fn(messages)

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise AnalysisError(f"LLM returned invalid JSON: {e}") from e

    try:
        scores = {k: int(data["scores"][k]) for k in SCORE_KEYS}
        explanations = {k: str(data["explanations"][k]) for k in SCORE_KEYS}
        return AnalysisResult(
            domain=str(data["domain"]),
            scores=scores,
            explanations=explanations,
            recommended_sections=list(data["recommended_sections_to_rewrite"]),
        )
    except (KeyError, TypeError, ValueError) as e:
        raise AnalysisError(f"Unexpected response structure: {e}") from e


def _groq_chat(messages: list[dict]) -> str:
    import os
    try:
        import streamlit as st
        api_key = st.secrets.get("GROQ_API_KEY") or os.environ.get("GROQ_API_KEY")
    except Exception:
        api_key = os.environ.get("GROQ_API_KEY")

    if not api_key:
        raise AnalysisError(
            "No GROQ_API_KEY found. Add it to .env (local) or Streamlit Secrets (hosted)."
        )

    from openai import OpenAI
    client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    return response.choices[0].message.content
