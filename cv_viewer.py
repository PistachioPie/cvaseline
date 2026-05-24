"""Render CVs in Streamlit: mammoth HTML for DOCX, PyMuPDF image overlays for PDF."""
import io
import re


def docx_to_html(docx_bytes: bytes, highlight_sections: list[str] | None = None) -> str:
    """Convert DOCX bytes to an HTML string, optionally highlighting named sections."""
    import mammoth

    result = mammoth.convert_to_html(io.BytesIO(docx_bytes))
    html = result.value

    if highlight_sections:
        html = _inject_highlights(html, {s.upper() for s in highlight_sections})

    return _wrap_document(html)


def _inject_highlights(html: str, highlight_set: set[str]) -> str:
    """Wrap section content in amber divs for each heading matching highlight_set."""
    # Split on heading tags — odd indices are headings, even indices are between-heading content
    parts = re.split(r'(<h[1-6][^>]*>.*?</h[1-6]>)', html, flags=re.DOTALL)
    out = []
    i = 0
    while i < len(parts):
        part = parts[i]
        m = re.match(r'<h([1-6])[^>]*>(.*?)</h\1>', part, re.DOTALL)
        if m:
            heading_text = re.sub(r'<[^>]+>', '', m.group(2)).strip().upper()
            if heading_text in highlight_set:
                out.append('<div style="background-color:#fff3cd;padding:4px 8px;">')
                out.append(part)
                i += 1
                # Collect body content until the next heading tag
                while i < len(parts):
                    if re.match(r'<h[1-6][^>]*>.*?</h[1-6]>', parts[i], re.DOTALL):
                        break
                    out.append(parts[i])
                    i += 1
                out.append('</div>')
                continue
        out.append(part)
        i += 1
    return ''.join(out)


def _wrap_document(body_html: str) -> str:
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {{ font-family: Arial, sans-serif; font-size: 14px; line-height: 1.5; margin: 16px; }}
  h1, h2, h3 {{ margin-top: 1em; margin-bottom: 0.25em; }}
  p {{ margin: 0.25em 0; }}
  ul {{ margin: 0.25em 0 0.25em 1.5em; }}
</style>
</head>
<body>{body_html}</body>
</html>"""


def pdf_to_images(pdf_bytes: bytes, cv_doc=None, highlight_sections: list[str] | None = None) -> list[bytes]:
    """Render each PDF page to PNG bytes at 2x resolution, with optional amber overlays."""
    import fitz

    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    matrix = fitz.Matrix(2.0, 2.0)
    results = []

    highlight_set = {s.upper() for s in highlight_sections} if highlight_sections else set()

    for page in doc:
        if highlight_set and cv_doc is not None:
            for section in cv_doc.sections:
                if section.name.upper() in highlight_set and section.bbox is not None:
                    x0, y0, x1, y1 = section.bbox
                    rect = fitz.Rect(x0, y0, x1, y1)
                    shape = page.new_shape()
                    shape.draw_rect(rect)
                    shape.finish(fill=(1.0, 0.749, 0.0), fill_opacity=0.4, color=None)
                    shape.commit()

        pix = page.get_pixmap(matrix=matrix)
        results.append(pix.tobytes("png"))

    return results


def render(cv, highlighted_sections: list[str] | None = None):
    """Render the CV with highlights in the Streamlit UI."""
    import streamlit as st

    if cv.file_type == "docx":
        docx_bytes = getattr(cv, '_raw_bytes', None)
        if docx_bytes is None:
            st.warning("CV bytes not available for rendering.")
            return
        html = docx_to_html(docx_bytes, highlighted_sections)
        st.components.v1.html(html, height=600, scrolling=True)
    else:
        pdf_bytes = getattr(cv, '_raw_bytes', None)
        if pdf_bytes is None:
            st.warning("CV bytes not available for rendering.")
            return
        images = pdf_to_images(pdf_bytes, cv, highlighted_sections)
        for img_bytes in images:
            st.image(img_bytes, use_container_width=True)
