"""Rewrite selected CV sections via LLM, returning structured before/after pairs."""
import json
from dataclasses import dataclass


SYSTEM_PROMPT = """You are an expert CV editor. Rewrite only the CV sections provided to better match the job description.

Rules:
- Preserve the candidate's voice and factual accuracy at all times
- Never invent, fabricate, or exaggerate experience, skills, or qualifications
- Keep rewritten text concise and achievement-focused
- Return ONLY valid JSON in exactly this schema — no markdown, no extra text:
{
  "rewrites": {
    "<section_name>": "<rewritten text>"
  }
}"""


@dataclass
class RewriteResult:
    rewrites: dict[str, str]


class RewriteError(Exception):
    pass


def rewrite(cv_doc, selected_sections: list[str], jd_text: str, chat_fn=None) -> RewriteResult:
    """Rewrite selected CV sections against the JD. chat_fn(messages) -> str; uses Groq by default."""
    if chat_fn is None:
        chat_fn = _groq_chat

    section_texts = {
        s.name: s.text
        for s in cv_doc.sections
        if s.name in selected_sections
    }

    sections_block = "\n\n".join(
        f"[{name}]\n{text}" for name, text in section_texts.items()
    )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": (
            f"Job Description:\n{jd_text}\n\n"
            f"CV sections to rewrite:\n{sections_block}"
        )},
    ]

    raw = chat_fn(messages)

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise RewriteError(f"LLM returned invalid JSON: {e}") from e

    try:
        rewrites = {k: str(v) for k, v in data["rewrites"].items()}
    except (KeyError, TypeError) as e:
        raise RewriteError(f"Unexpected response structure: {e}") from e

    return RewriteResult(rewrites=rewrites)


def _groq_chat(messages: list[dict]) -> str:
    import os
    try:
        import streamlit as st
        api_key = st.secrets.get("GROQ_API_KEY") or os.environ.get("GROQ_API_KEY")
    except Exception:
        api_key = os.environ.get("GROQ_API_KEY")

    if not api_key:
        raise RewriteError(
            "No GROQ_API_KEY found. Add it to .env (local) or Streamlit Secrets (hosted)."
        )

    from openai import OpenAI
    client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0.3,
        response_format={"type": "json_object"},
    )
    return response.choices[0].message.content
