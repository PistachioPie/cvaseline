# CVaseline

> *"Smooths everything out in your CV."*

AI-powered CV tailoring tool. Paste a job posting URL, upload your CV, and get a scored match analysis across 5 categories — with AI-rewritten sections and a formatted DOCX to download.

<!-- Replace with actual demo GIF once recorded -->
> **Demo GIF coming soon** — run the app locally and record a screen capture with `app.py` to add here.

---

## Features

- **JD extraction** — fetches job description text from any public URL via Jina AI Reader, with manual paste fallback
- **CV parsing** — PDF (PyMuPDF) and DOCX (python-docx) upload; extracts sections with bounding boxes
- **CV viewer** — DOCX rendered as highlighted HTML; PDF rendered as high-resolution page images with amber overlay boxes
- **Match scoring** — 5-category analysis (Technical Skills, Domain Knowledge, Experience, ATS Keywords, Soft Skills) via Groq `llama-3.3-70b-versatile`
- **Section selection** — AI pre-checks recommended sections; amber highlights follow checkbox state in real time
- **Rewriting** — selected sections rewritten against the JD; model instructed never to invent experience
- **DOCX output** — in-place run-level replacement preserving bold/font, with clean-template fallback for complex layouts or PDF input
- **Rate limiting** — 3 analyses/IP/day, 50/day global; users can bypass with their own free Groq key

---

## Architecture

```mermaid
flowchart TD
    URL[Job Posting URL] --> scraper[scraper.py\nfetch_jd]
    CV[CV Upload\nPDF / DOCX] --> parser[cv_parser.py\nparse]

    scraper --> jd_text[(jd_text)]
    parser --> cv_doc[(CVDocument)]

    cv_doc --> viewer[cv_viewer.py\nrender]
    cv_doc & jd_text --> analyzer[analyzer.py\nanalyze]
    analyzer --> result[(AnalysisResult\nscores + recommendations)]

    result --> checkboxes[Section checkboxes\npre-checked from recommendations]
    checkboxes --> viewer
    checkboxes --> selected[(selected_sections)]

    selected & cv_doc & jd_text --> rewriter[rewriter.py\nrewrite]
    rewriter --> rewrites[(RewriteResult\nbefore / after pairs)]

    cv_doc & rewrites --> generator[docx_generator.py\nbuild]
    generator --> docx[(CVaseline_revised.docx)]

    rate[rate_limiter.py\ncheck_rate_limit] -.->|gate| analyzer
```

---

## Local setup

```bash
git clone https://github.com/PistachioPie/cvaseline.git
cd cvaseline
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and add your Groq API key (free at [console.groq.com](https://console.groq.com)):

```
GROQ_API_KEY=gsk_...
```

Run the app:

```bash
streamlit run app.py
```

### Run tests

```bash
python -m pytest tests/ -q
```

---

## Local LLM with Ollama

You can run entirely offline using [Ollama](https://ollama.com):

```bash
# Install Ollama, then:
ollama pull llama3.3:70b

# Add to .env:
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.3:70b
```

The app uses an OpenAI-compatible client pointed at `OLLAMA_BASE_URL` when set, so no code changes are needed.

---

## Streamlit Cloud deployment

1. Fork `PistachioPie/cvaseline` on GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app** → select your fork
3. Set **Main file path** to `app.py`
4. Under **Advanced settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "gsk_..."
   ```
5. Click **Deploy** — the app will be live at `https://<your-app>.streamlit.app`

The rate limiter (3 analyses/IP/day, 50/day global) protects your hosted Groq key automatically. Users who hit the limit are prompted to enter their own free key.

---

## Project structure

```
app.py               # Streamlit 4-step UI
scraper.py           # JD URL fetcher (Jina AI Reader)
cv_parser.py         # PDF + DOCX → CVDocument / CVSection
cv_viewer.py         # HTML render (DOCX) + image render with overlays (PDF)
analyzer.py          # Groq analysis → AnalysisResult
rewriter.py          # Groq rewrite → RewriteResult
docx_generator.py    # DOCX output (in-place or fallback)
rate_limiter.py      # Per-IP + global daily rate limiting
requirements.txt
.env.example
tests/
docs/adr/            # Architecture decision records (0001–0010)
```
