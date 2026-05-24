# ADR-0006: CV Rendering — mammoth (DOCX) + PyMuPDF Image Overlays (PDF)

## Status
Accepted

## Context
The tool needs to display the user's CV in the browser with highlighted sections indicating AI-recommended rewrites. The rendering must look as close to the original CV formatting as possible — plain text cards were considered but rejected as they lose the visual context the user needs to make decisions about which sections to edit.

## Decision
Two rendering strategies based on input format:

- **DOCX input**: Use `mammoth` to convert DOCX → HTML, preserving headings, bold, bullets, and spacing. Inject CSS highlight classes onto recommended sections. Render via `st.components.v1.html()`.
- **PDF input**: Use `PyMuPDF` to render each page as a high-resolution image (preserving 100% visual fidelity). Extract text with bounding box coordinates to identify section positions. Draw coloured overlay boxes on the image for recommended sections.

## Consequences
- DOCX rendering is near-identical to the original formatting; CSS highlights are clean and accessible.
- PDF rendering is pixel-perfect visually; overlay accuracy depends on PyMuPDF's text coordinate extraction (reliable for standard single-column CVs, less so for complex layouts).
- Complex PDF layouts (multi-column, tables) are a known limitation — a UI note will explain this.
- This approach is significantly more impressive in portfolio demos than plain text alternatives.
