# ADR-0001: LLM Provider Strategy

## Status
Accepted

## Context
CVaseline needs an LLM to power both the CV analysis (scoring) and section rewriting. The choice of provider affects cost, privacy posture, and the portfolio signal the project sends to prospective employers — many of whom are in financial services where data cannot leave the network.

## Decision
Use **Groq API** (serving open-source models: Llama 3.3 70B / Mistral) for the hosted demo, and document **Ollama** as the local/private deployment alternative.

The README will explicitly state: *"Supports local deployment via Ollama for private/air-gapped environments, and Groq API for the hosted demo."*

## Consequences
- Zero LLM API cost on the hosted demo (Groq free tier).
- Demonstrates understanding of both cloud and on-premise open-source LLM deployment — a valued signal for financial services roles.
- Groq's free tier daily limits act as a natural usage cap.
- Model quality is slightly below GPT-4 class but sufficient for CV analysis tasks.
- Switching between Groq and Ollama requires only a base URL / model name change (both are OpenAI-compatible APIs).
