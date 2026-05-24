# ADR-0003: UI Framework — Streamlit

## Status
Accepted

## Context
The tool needs a web UI so HR managers can try it live without local setup. Options considered: Streamlit, Gradio, FastAPI + HTML. The primary constraints are: zero hosting cost, beginner-friendly development, and a frictionless experience for non-technical users (HR managers).

## Decision
Use **Streamlit** with a **step-by-step flow and progress bar** (Step 1–4), hosted on **Streamlit Community Cloud** (free for public GitHub repos).

Gradio was considered as a stronger signal for AI/ML engineering roles but Streamlit wins on: faster build time, free hosting with Streamlit Community Cloud, and the step-by-step flow being more suited to a multi-stage pipeline than Gradio's single-form layout.

## Consequences
- Zero hosting cost.
- Step-by-step flow (Input → Analysis → Rewrite → Download) is clean for demo recordings.
- Streamlit is common in data/ML teams at banks and hedge funds for internal tooling — relevant to target roles.
- Does not demonstrate frontend/full-stack skills; this is an acceptable trade-off given the beginner skill level and project timeline.
- UI/UX refinements to be applied after initial build using dedicated design skills.
