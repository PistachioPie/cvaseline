"""Tests for docx_generator.build()."""
import io
import pytest
from docx import Document
from cv_parser import CVDocument, CVSection
from docx_generator import build, GeneratorResult


def _docx_cv(bold_heading=True):
    """DOCX CVDocument with raw_bytes attached, heading optionally bold."""
    doc = Document()
    h = doc.add_heading("SKILLS", level=1)
    if bold_heading:
        for run in h.runs:
            run.bold = True
    doc.add_paragraph("Python, SQL, Docker.")
    doc.add_heading("EXPERIENCE", level=1)
    doc.add_paragraph("Software Engineer at Acme Corp.")
    buf = io.BytesIO()
    doc.save(buf)
    raw = buf.getvalue()

    cv = CVDocument(
        file_type="docx",
        sections=[
            CVSection(name="SKILLS", text="Python, SQL, Docker.", bbox=None),
            CVSection(name="EXPERIENCE", text="Software Engineer at Acme Corp.", bbox=None),
        ],
        raw_text="",
    )
    cv._raw_bytes = raw
    return cv


def _pdf_cv():
    cv = CVDocument(
        file_type="pdf",
        sections=[CVSection(name="SKILLS", text="Python, SQL.", bbox=None)],
        raw_text="",
    )
    return cv


def test_build_returns_generator_result():
    cv = _docx_cv()
    result = build(cv, {"SKILLS": "Python, Rust, Go."})
    assert isinstance(result, GeneratorResult)


def test_build_output_is_valid_docx():
    cv = _docx_cv()
    result = build(cv, {"SKILLS": "Python, Rust, Go."})
    doc = Document(io.BytesIO(result.docx_bytes))
    assert doc is not None


def test_build_rewritten_text_present():
    cv = _docx_cv()
    result = build(cv, {"SKILLS": "Python, Rust, Go."})
    doc = Document(io.BytesIO(result.docx_bytes))
    full_text = "\n".join(p.text for p in doc.paragraphs)
    assert "Python, Rust, Go." in full_text


def test_build_inplace_does_not_use_fallback():
    cv = _docx_cv()
    result = build(cv, {"SKILLS": "Python, Rust, Go."})
    assert result.used_fallback is False


def test_build_pdf_input_uses_fallback():
    cv = _pdf_cv()
    result = build(cv, {"SKILLS": "Python, Rust, Go."})
    assert result.used_fallback is True


def test_build_fallback_contains_rewritten_text():
    cv = _pdf_cv()
    result = build(cv, {"SKILLS": "Python, Rust, Go."})
    doc = Document(io.BytesIO(result.docx_bytes))
    full_text = "\n".join(p.text for p in doc.paragraphs)
    assert "Python, Rust, Go." in full_text


def test_build_unmatched_sections_trigger_fallback():
    """When none of the rewrite sections exist in the DOCX, fall back."""
    cv = _docx_cv()
    result = build(cv, {"NONEXISTENT_SECTION": "Some rewritten text."})
    assert result.used_fallback is True


def test_build_fallback_preserves_unrewritten_sections():
    """Fallback DOCX includes original text for sections not in section_rewrites."""
    cv = _pdf_cv()
    result = build(cv, {})
    doc = Document(io.BytesIO(result.docx_bytes))
    full_text = "\n".join(p.text for p in doc.paragraphs)
    assert "Python, SQL." in full_text
