# ADR-0004: CV Input Formats — PDF and DOCX

## Status
Accepted

## Context
Users need to upload their CV for analysis and rewriting. The two dominant CV formats are PDF (most common for sending to employers) and DOCX (editable source). Supporting only one format would exclude a significant portion of users.

## Decision
Accept **both PDF and DOCX** as CV upload formats.

- PDF parsing: **PyMuPDF** (`fitz`) — extracts text with bounding box coordinates per line, and renders pages as high-resolution images.
- DOCX parsing: **`mammoth`** (for HTML rendering) + **`python-docx`** (for structured content extraction and output writing).

## Consequences
- Covers all common CV formats with no user friction.
- PyMuPDF enables the coordinate-based highlight overlay on PDF renders (required by ADR-0006).
- Two parsing libraries are needed (PyMuPDF + mammoth/python-docx) but each serves a distinct purpose with no overlap.
- Complex PDF layouts (multi-column, tables, text boxes) may reduce coordinate accuracy for highlights — acceptable limitation documented in UI.
