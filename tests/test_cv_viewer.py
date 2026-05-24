"""Tests for cv_viewer.docx_to_html and pdf_to_images."""
from cv_viewer import docx_to_html, pdf_to_images


def test_docx_to_html_returns_string(docx_cv_bytes):
    result = docx_to_html(docx_cv_bytes)
    assert isinstance(result, str)
    assert len(result) > 0


def test_docx_to_html_contains_headings(docx_cv_bytes):
    result = docx_to_html(docx_cv_bytes)
    assert "EXPERIENCE" in result
    assert "EDUCATION" in result
    assert "SKILLS" in result


def test_highlight_section_has_amber_background(docx_cv_bytes):
    result = docx_to_html(docx_cv_bytes, highlight_sections=["SKILLS"])
    # The amber div must appear before the SKILLS heading content
    assert "#fff3cd" in result
    skills_pos = result.index("SKILLS")
    amber_pos = result.rindex("#fff3cd", 0, skills_pos)  # amber div opens before heading
    assert amber_pos < skills_pos


def test_non_highlighted_section_has_no_amber(docx_cv_bytes):
    result = docx_to_html(docx_cv_bytes, highlight_sections=["SKILLS"])
    # EXPERIENCE and EDUCATION should not be wrapped in an amber div
    # Count amber divs — only one should exist
    assert result.count("#fff3cd") == 1


def test_no_highlights_when_none(docx_cv_bytes):
    result = docx_to_html(docx_cv_bytes)
    assert "#fff3cd" not in result


# --- PDF rendering tests ---

def test_pdf_to_images_returns_list_of_bytes(pdf_cv_bytes):
    result = pdf_to_images(pdf_cv_bytes)
    assert isinstance(result, list)
    assert len(result) > 0
    assert all(isinstance(page, bytes) for page in result)


def test_pdf_to_images_single_page(pdf_cv_bytes):
    result = pdf_to_images(pdf_cv_bytes)
    assert len(result) == 1


def test_pdf_to_images_resolution_high_enough(pdf_cv_bytes):
    import fitz
    result = pdf_to_images(pdf_cv_bytes)
    pix = fitz.Pixmap(result[0])
    assert pix.width > 400


def test_pdf_to_images_no_highlight_when_none(pdf_cv_bytes):
    result = pdf_to_images(pdf_cv_bytes)
    assert isinstance(result, list)
    assert len(result) == 1
    assert isinstance(result[0], bytes)


def test_pdf_to_images_highlight_draws_amber(pdf_cv_bytes):
    import fitz
    from cv_parser import CVDocument, CVSection
    # Section bbox placed at known coordinates in the fixture PDF
    cv_doc = CVDocument(
        file_type="pdf",
        sections=[CVSection(name="SKILLS", text="Python, SQL", bbox=(50, 120, 300, 140))],
        raw_text="",
    )
    result = pdf_to_images(pdf_cv_bytes, cv_doc=cv_doc, highlight_sections=["SKILLS"])
    pix = fitz.Pixmap(result[0])
    # Sample centre of the bbox at 2x scale
    cx = int((50 + 300) / 2 * 2)
    cy = int((120 + 140) / 2 * 2)
    offset = (cy * pix.width + cx) * pix.n
    raw = pix.samples
    r, g, b = raw[offset], raw[offset + 1], raw[offset + 2]
    # Amber blend: R clearly dominant over B
    assert r > b + 30
