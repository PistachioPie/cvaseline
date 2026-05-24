from cv_parser import parse, CVDocument, CVSection


def test_docx_returns_cvdocument(docx_cv_bytes):
    result = parse("resume.docx", docx_cv_bytes)
    assert isinstance(result, CVDocument)


def test_docx_file_type(docx_cv_bytes):
    result = parse("resume.docx", docx_cv_bytes)
    assert result.file_type == "docx"


def test_docx_has_sections(docx_cv_bytes):
    result = parse("resume.docx", docx_cv_bytes)
    assert len(result.sections) >= 3


def test_docx_section_names(docx_cv_bytes):
    result = parse("resume.docx", docx_cv_bytes)
    names = [s.name.upper() for s in result.sections]
    assert "EXPERIENCE" in names
    assert "EDUCATION" in names
    assert "SKILLS" in names


def test_docx_sections_have_no_bbox(docx_cv_bytes):
    result = parse("resume.docx", docx_cv_bytes)
    for section in result.sections:
        assert section.bbox is None


def test_docx_raw_text_nonempty(docx_cv_bytes):
    result = parse("resume.docx", docx_cv_bytes)
    assert len(result.raw_text) > 50


def test_docx_allcaps_headings_detected(docx_allcaps_bytes):
    result = parse("resume.docx", docx_allcaps_bytes)
    names = [s.name.upper() for s in result.sections]
    assert "EXPERIENCE" in names


def test_pdf_returns_cvdocument(pdf_cv_bytes):
    result = parse("resume.pdf", pdf_cv_bytes)
    assert isinstance(result, CVDocument)


def test_pdf_file_type(pdf_cv_bytes):
    result = parse("resume.pdf", pdf_cv_bytes)
    assert result.file_type == "pdf"


def test_pdf_has_sections(pdf_cv_bytes):
    result = parse("resume.pdf", pdf_cv_bytes)
    assert len(result.sections) >= 1


def test_pdf_sections_have_bbox(pdf_cv_bytes):
    result = parse("resume.pdf", pdf_cv_bytes)
    for section in result.sections:
        assert section.bbox is not None
        assert len(section.bbox) == 4


def test_pdf_raw_text_nonempty(pdf_cv_bytes):
    result = parse("resume.pdf", pdf_cv_bytes)
    assert len(result.raw_text) > 20
