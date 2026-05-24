"""Generate the final DOCX output, either via in-place replacement or clean template fallback."""
import io
from dataclasses import dataclass


@dataclass
class GeneratorResult:
    docx_bytes: bytes
    used_fallback: bool


def build(cv_doc, section_rewrites: dict[str, str]) -> GeneratorResult:
    """Return DOCX bytes with rewritten sections, preserving original formatting where possible."""
    if cv_doc.file_type == "pdf" or not getattr(cv_doc, "_raw_bytes", None):
        return GeneratorResult(
            docx_bytes=_build_fallback(cv_doc, section_rewrites),
            used_fallback=True,
        )
    return _build_inplace(cv_doc, section_rewrites)


def _build_inplace(cv_doc, section_rewrites: dict[str, str]) -> GeneratorResult:
    from docx import Document

    doc = Document(io.BytesIO(cv_doc._raw_bytes))
    rewrite_upper = {k.upper(): v for k, v in section_rewrites.items()}
    matched = set()

    paragraphs = doc.paragraphs
    in_section: str | None = None

    for i, para in enumerate(paragraphs):
        style_name = para.style.name if para.style else ""
        is_heading = "Heading" in style_name

        if is_heading:
            heading_text = para.text.strip().upper()
            in_section = heading_text if heading_text in rewrite_upper else None
            continue

        if in_section and in_section not in matched:
            new_text = rewrite_upper[in_section]
            matched.add(in_section)
            _replace_paragraph_text(para, new_text)
            # Clear subsequent body paragraphs in this section
            j = i + 1
            while j < len(paragraphs):
                next_para = paragraphs[j]
                next_style = next_para.style.name if next_para.style else ""
                if "Heading" in next_style:
                    break
                _clear_paragraph(next_para)
                j += 1
            in_section = None  # only replace first body paragraph block

    match_rate = len(matched) / len(section_rewrites) if section_rewrites else 1.0
    if match_rate < 0.5:
        return GeneratorResult(
            docx_bytes=_build_fallback(cv_doc, section_rewrites),
            used_fallback=True,
        )

    buf = io.BytesIO()
    doc.save(buf)
    return GeneratorResult(docx_bytes=buf.getvalue(), used_fallback=False)


def _replace_paragraph_text(para, new_text: str) -> None:
    """Replace paragraph text across runs, preserving formatting of the first run."""
    if not para.runs:
        para.add_run(new_text)
        return
    # Preserve formatting from first run, clear the rest
    first = para.runs[0]
    saved = (first.bold, first.font.name, first.font.size)
    for run in para.runs:
        run.text = ""
    first.text = new_text
    first.bold, first.font.name, first.font.size = saved


def _clear_paragraph(para) -> None:
    for run in para.runs:
        run.text = ""


def _build_fallback(cv_doc, section_rewrites: dict[str, str]) -> bytes:
    from docx import Document

    doc = Document()
    rewrite_upper = {k.upper(): v for k, v in section_rewrites.items()}

    for section in cv_doc.sections:
        doc.add_heading(section.name, level=1)
        text = rewrite_upper.get(section.name.upper(), section.text)
        if text:
            doc.add_paragraph(text)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
