"""Parse PDF and DOCX CV uploads into structured text and section maps."""
import io
from dataclasses import dataclass, field


@dataclass
class CVSection:
    name: str
    text: str
    bbox: tuple | None  # (x0, y0, x1, y1) — PDF only, None for DOCX


@dataclass
class CVDocument:
    file_type: str          # "pdf" or "docx"
    sections: list[CVSection]
    raw_text: str


def parse(filename: str, data: bytes) -> CVDocument:
    """Return a CVDocument from the uploaded file bytes."""
    if filename.lower().endswith(".pdf"):
        return _parse_pdf(data)
    return _parse_docx(data)


def _parse_pdf(data: bytes) -> CVDocument:
    import fitz

    doc = fitz.open(stream=data, filetype="pdf")
    raw_lines: list[tuple] = []  # (page, x0, y0, x1, y1, text, size)

    for page_num, page in enumerate(doc):
        blocks = page.get_text("dict")["blocks"]
        for block in blocks:
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                spans = line.get("spans", [])
                if not spans:
                    continue
                text = " ".join(s.get("text", "") for s in spans).strip()
                if not text:
                    continue
                size = max(s.get("size", 11) for s in spans)
                bbox = line["bbox"]
                raw_lines.append((page_num, bbox[0], bbox[1], bbox[2], bbox[3], text, size))

    if not raw_lines:
        return CVDocument(file_type="pdf", sections=[], raw_text="")

    # Determine heading threshold: lines with font size above median are headings
    sizes = sorted(l[6] for l in raw_lines)
    median_size = sizes[len(sizes) // 2]
    heading_threshold = median_size * 1.1

    sections: list[CVSection] = []
    current_name = "Header"
    current_lines: list[str] = []
    current_bbox: tuple | None = None

    def flush():
        if current_lines:
            sections.append(CVSection(
                name=current_name,
                text="\n".join(current_lines),
                bbox=current_bbox,
            ))

    for _, x0, y0, x1, y1, text, size in raw_lines:
        if size >= heading_threshold and len(text.split()) <= 6:
            flush()
            current_name = text
            current_lines = []
            current_bbox = (x0, y0, x1, y1)
        else:
            current_lines.append(text)
            if current_bbox is None:
                current_bbox = (x0, y0, x1, y1)

    flush()

    raw_text = "\n".join(l[5] for l in raw_lines)
    return CVDocument(file_type="pdf", sections=sections, raw_text=raw_text)


def _parse_docx(data: bytes) -> CVDocument:
    from docx import Document
    from docx.oxml.ns import qn

    doc = Document(io.BytesIO(data))
    sections: list[CVSection] = []
    current_name = "Header"
    current_lines: list[str] = []

    def flush():
        if current_lines:
            sections.append(CVSection(
                name=current_name,
                text="\n".join(current_lines),
                bbox=None,
            ))

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        style_name = para.style.name if para.style else ""
        is_heading = "Heading" in style_name or text.isupper()
        if is_heading:
            flush()
            current_name = text
            current_lines = []
        else:
            current_lines.append(text)

    flush()

    raw_text = "\n".join(p.text.strip() for p in doc.paragraphs if p.text.strip())
    return CVDocument(file_type="docx", sections=sections, raw_text=raw_text)
