# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

## Before exploring, read these

- **`CONTEXT.md`** at the repo root
- **`docs/adr/`** — read ADRs that touch the area you're about to work in (ADR-0001 through ADR-0010 cover all major architectural decisions made at project inception)

If any of these files don't exist, **proceed silently**. Don't flag their absence; don't suggest creating them upfront. The producer skill (`/grill-with-docs`) creates them lazily when terms or decisions actually get resolved.

## File structure

Single-context repo:

```
/
├── CONTEXT.md
├── docs/
│   ├── adr/
│   │   ├── 0001-llm-provider-strategy.md
│   │   ├── 0002-jd-extraction-jina-reader.md
│   │   ├── 0003-ui-framework-streamlit.md
│   │   ├── 0004-cv-input-formats.md
│   │   ├── 0005-cv-output-format-docx.md
│   │   ├── 0006-cv-rendering-approach.md
│   │   ├── 0007-docx-rewrite-strategy.md
│   │   ├── 0008-rate-limiting.md
│   │   ├── 0009-api-key-handling.md
│   │   └── 0010-ux-step-flow-with-ai-suggestions.md
│   └── agents/
└── src/
```

## Use the glossary's vocabulary

When your output names a domain concept, use the term as defined in `CONTEXT.md`. Don't drift to synonyms the glossary explicitly avoids.

## Flag ADR conflicts

If your output contradicts an existing ADR, surface it explicitly rather than silently overriding:

> _Contradicts ADR-0007 (DOCX rewrite strategy) — but worth reopening because…_
