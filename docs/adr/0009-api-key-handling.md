# ADR-0009: API Key Handling — Streamlit Secrets for Hosted, .env for Local

## Status
Accepted

## Context
The Groq API key must be available to the running app without being committed to the public GitHub repository. Two deployment contexts exist: the hosted Streamlit Community Cloud demo, and local/self-hosted runs.

## Decision
- **Hosted demo**: Groq API key stored in **Streamlit Secrets** (`st.secrets["GROQ_API_KEY"]`). Never committed to the repo. Protected by the rate limiting in ADR-0008.
- **Local / self-hosted**: Key loaded from a **`.env` file** via `python-dotenv`. A `.env.example` file is committed to the repo showing the required variable name (`GROQ_API_KEY=your_key_here`). The `.env` file itself is in `.gitignore`.

The app checks `st.secrets` first, then falls back to `os.environ` (populated by `.env`), so the same code path works in both deployment contexts.

## Consequences
- API key is never exposed in the public repository.
- `.env.example` in the README demonstrates API key security awareness — a real engineering concern that financial services interviewers notice.
- The dual-source lookup (`st.secrets` → `os.environ`) is a clean, standard pattern with no added complexity.
