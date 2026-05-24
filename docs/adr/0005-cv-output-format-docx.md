# ADR-0005: CV Output Format — DOCX

## Status
Accepted

## Context
After rewriting selected CV sections, the tool must produce a downloadable file the user can send to employers or further edit. Options: plain text/markdown, DOCX, PDF.

## Decision
Output a **DOCX file** via `python-docx`.

PDF was rejected: looks polished but is not easily editable by the user after download, and programmatic PDF generation with faithful formatting is complex. Plain text loses all formatting. DOCX is the standard editable CV format — users can open it in Word or Google Docs to make final tweaks before sending.

## Consequences
- Users get a professionally formatted, immediately editable output.
- `python-docx` handles DOCX generation with reasonable formatting control.
- When input is PDF, the output DOCX cannot be a direct format conversion — it will use the in-place replacement strategy (ADR-0007) for DOCX inputs, and a clean fallback template for PDF inputs where original formatting cannot be reconstructed.
