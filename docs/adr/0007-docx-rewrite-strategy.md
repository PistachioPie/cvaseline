# ADR-0007: DOCX Rewrite Strategy — In-Place Replacement with Clean Fallback

## Status
Accepted

## Context
When the LLM rewrites selected CV sections, the new text must be written back into a DOCX file while preserving the original formatting (fonts, sizes, bold, spacing, styles). A naive full-document rewrite would lose all formatting; rebuilding formatting from scratch is fragile and complex.

## Decision
**Primary strategy**: In-place text replacement using `python-docx`. Match rewritten section text to the original paragraphs by heading/proximity, then replace `.text` on matched `Run` objects while preserving `.bold`, `.font.name`, `.font.size`, and other run-level properties.

**Fallback**: If matching confidence is low (e.g. the original DOCX uses complex layouts — tables, text boxes, multi-column), output a clean well-formatted DOCX using a standard template with the new content. Display a UI warning: *"Complex formatting detected — content has been preserved in a standardised layout."*

The rewriter LLM is instructed to rewrite only the selected sections and preserve the candidate's voice and factual accuracy. It must not invent experience.

## Consequences
- Most standard CVs (linear paragraph structure) will have formatting fully preserved.
- Complex CVs gracefully degrade to a clean template rather than breaking silently.
- The fallback is transparent to the user via the UI warning.
- Run-level property preservation covers ~95% of real-world CV formatting needs.
