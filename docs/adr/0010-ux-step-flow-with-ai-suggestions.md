# ADR-0010: UX Flow — Step-by-Step with AI-Suggested Sections

## Status
Accepted

## Context
The tool has two distinct stages (analysis and rewriting) with a decision point between them: which CV sections to rewrite. The UX must guide less experienced users while giving full control to those who know what they want. A single-page scroll was rejected as too long; tabs were rejected as non-linear.

## Decision
**Step-by-step flow with a progress bar** (Step 1 of 4):

- **Step 1 — Input**: Job URL + CV upload
- **Step 2 — Analysis**: CV viewer with highlights + 5-category match scores
- **Step 3 — Rewrite**: Section selection + side-by-side diff
- **Step 4 — Download**: Revised DOCX

At the transition from Step 2 to Step 3, the analyzer returns `recommended_sections_to_rewrite` — these are **pre-checked by default**. Users who have no strong opinion accept the suggestion and proceed. Users who disagree can uncheck/add sections before the rewrite runs.

The side-by-side diff (before left, after right) is shown in Step 3 before the DOCX is generated, so users can catch hallucinations or unwanted changes before downloading.

The 5 scoring categories are **dynamic** — the domain is auto-detected from the JD, so "Domain Knowledge Match" is scored relative to whatever industry the JD describes (finance, healthcare, tech, etc.), not hardcoded to any sector.

## Consequences
- Non-technical users (HR managers demoing the tool, junior job seekers) are guided by AI suggestions without being overwhelmed.
- Technical users retain full control.
- The side-by-side diff is the most visually compelling part of the demo — important for portfolio screen recordings.
- The dynamic domain detection makes the tool general-purpose, not finance-specific, broadening its appeal.
