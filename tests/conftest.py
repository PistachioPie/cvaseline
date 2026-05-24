import io
import pytest


@pytest.fixture
def docx_cv_bytes():
    """Minimal DOCX with Heading 1 sections and body paragraphs."""
    from docx import Document
    doc = Document()
    sections = [
        ("EXPERIENCE", ["Software Engineer at Acme Corp 2020-2024", "Led backend team of 5 engineers"]),
        ("EDUCATION", ["BSc Computer Science, University of Hong Kong, 2020"]),
        ("SKILLS", ["Python, SQL, Docker, Kubernetes"]),
    ]
    for heading, paras in sections:
        doc.add_heading(heading, level=1)
        for p in paras:
            doc.add_paragraph(p)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


@pytest.fixture
def docx_allcaps_bytes():
    """DOCX that uses ALL-CAPS plain paragraphs as headings (no Heading style)."""
    from docx import Document
    doc = Document()
    for heading, body in [
        ("EXPERIENCE", "Worked at various companies."),
        ("EDUCATION", "Studied hard."),
        ("SKILLS", "Many skills."),
    ]:
        doc.add_paragraph(heading)
        doc.add_paragraph(body)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


@pytest.fixture
def pdf_cv_bytes():
    """Minimal PDF with section headings at larger font size."""
    import fitz
    doc = fitz.open()
    page = doc.new_page()
    y = 50
    for heading, body in [
        ("EXPERIENCE", "Software Engineer at Acme Corp."),
        ("EDUCATION", "BSc Computer Science."),
        ("SKILLS", "Python, SQL, Docker."),
    ]:
        page.insert_text((50, y), heading, fontsize=14, color=(0, 0, 0))
        y += 20
        page.insert_text((50, y), body, fontsize=11, color=(0, 0, 0))
        y += 30
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
