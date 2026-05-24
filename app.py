import streamlit as st
from dotenv import load_dotenv
from scraper import fetch_jd
from cv_parser import parse as parse_cv
from cv_viewer import render as render_cv
from analyzer import analyze, AnalysisError
from rewriter import rewrite, RewriteError
from docx_generator import build as build_docx
from rate_limiter import check_rate_limit

load_dotenv()

TOTAL_STEPS = 4


def next_step(current: int) -> int:
    return min(current + 1, TOTAL_STEPS)


def prev_step(current: int) -> int:
    return max(current - 1, 1)


def initial_selection(section_names: list[str], recommended: list[str]) -> dict[str, bool]:
    """Return {section_name: checked} with recommended sections pre-checked (case-insensitive)."""
    rec_upper = {r.upper() for r in recommended}
    return {name: name.upper() in rec_upper for name in section_names}


def render_step1():
    st.markdown("### Job Description")

    url = st.text_input("Paste a job posting URL (LinkedIn, JobsDB, company site…)")

    if st.button("Fetch JD", disabled=not url):
        with st.spinner("Fetching job description…"):
            text, ok = fetch_jd(url)
        if ok:
            st.session_state.jd_text = text
            st.session_state.jd_source = "scraped"
            st.success(f"Fetched successfully. Preview: {text[:200]}…")
        else:
            st.session_state.jd_text = ""
            st.session_state.jd_source = None
            st.warning("Couldn't extract text from that URL. Paste the JD below instead.")

    show_paste = not st.session_state.get("jd_text") or st.session_state.get("jd_source") is None
    if show_paste or url == "":
        manual = st.text_area("Or paste the job description here", height=200,
                              value=st.session_state.get("jd_text", "") if st.session_state.get("jd_source") is None else "")
        if manual.strip():
            st.session_state.jd_text = manual.strip()
            st.session_state.jd_source = "manual"

    jd_ready = bool(st.session_state.get("jd_text"))

    st.markdown("### Your CV")
    uploaded = st.file_uploader("Upload your CV (PDF or DOCX)", type=["pdf", "docx"])
    if uploaded is not None:
        data = uploaded.read()
        cv_doc = parse_cv(uploaded.name, data)
        cv_doc._raw_bytes = data  # stash for PDF renderer
        st.session_state.cv_doc = cv_doc
        st.success(f"CV parsed: {len(cv_doc.sections)} sections found.")

    cv_ready = st.session_state.get("cv_doc") is not None
    return jd_ready and cv_ready


_SCORE_LABELS = {
    "technical": "Technical Skills",
    "domain_knowledge": "Domain Knowledge",
    "experience": "Experience",
    "ats_keywords": "ATS Keywords",
    "soft_skills": "Soft Skills",
}


def render_step2():
    cv_doc = st.session_state.get("cv_doc")
    if cv_doc is None:
        st.warning("No CV uploaded. Go back to Step 1.")
        return False

    st.markdown("### Your CV")
    render_cv(cv_doc)

    st.markdown("### Match Analysis")

    # Run analysis once and cache in session state
    if "analysis" not in st.session_state:
        jd_text = st.session_state.get("jd_text", "")
        if not jd_text:
            st.warning("No job description found. Go back to Step 1.")
            return False

        # Rate limit check (skip if user supplied their own key this session)
        if not st.session_state.get("user_api_key"):
            try:
                ctx = st.context if hasattr(st, "context") else None
                ip = (ctx.headers.get("x-forwarded-for") or "unknown") if ctx else "unknown"
            except Exception:
                ip = "unknown"
            limit = check_rate_limit(ip)
            if not limit.allowed:
                st.warning(limit.reason or "Daily analysis limit reached.")
                st.markdown(
                    "**Option A** — Enter your own free Groq API key "
                    "([get one at console.groq.com](https://console.groq.com)):"
                )
                user_key = st.text_input("Groq API key", type="password", key="groq_key_input")
                if user_key:
                    st.session_state.user_api_key = user_key
                    st.rerun()
                st.markdown("**Option B** — Come back tomorrow for 3 more free analyses.")
                return False

        with st.spinner("Analysing your CV against the job description…"):
            try:
                user_key = st.session_state.get("user_api_key")
                if user_key:
                    import os
                    from openai import OpenAI

                    def _keyed_chat(messages):
                        client = OpenAI(api_key=user_key, base_url="https://api.groq.com/openai/v1")
                        resp = client.chat.completions.create(
                            model="llama-3.3-70b-versatile",
                            messages=messages,
                            temperature=0.2,
                            response_format={"type": "json_object"},
                        )
                        return resp.choices[0].message.content

                    st.session_state.analysis = analyze(cv_doc.raw_text, jd_text, chat_fn=_keyed_chat)
                else:
                    st.session_state.analysis = analyze(cv_doc.raw_text, jd_text)
            except AnalysisError as e:
                st.error(f"Analysis failed: {e}")
                return False

    result = st.session_state.analysis
    st.caption(f"Detected domain: **{result.domain}**")

    cols = st.columns(5)
    for col, key in zip(cols, _SCORE_LABELS):
        with col:
            score = result.scores[key]
            st.metric(_SCORE_LABELS[key], f"{score}/100")
            st.progress(score / 100)
            st.caption(result.explanations[key])

    # --- Section selection ---
    st.markdown("### Sections to Rewrite")

    section_names = [s.name for s in cv_doc.sections]
    if "section_checked" not in st.session_state:
        st.session_state.section_checked = initial_selection(
            section_names, result.recommended_sections
        )

    checked = st.session_state.section_checked
    for name in section_names:
        checked[name] = st.checkbox(name, value=checked.get(name, False), key=f"chk_{name}")

    selected = [name for name, v in checked.items() if v]
    st.session_state.selected_sections = selected

    # Re-render CV with current highlights
    st.markdown("### Your CV (highlighted)")
    render_cv(cv_doc, highlighted_sections=selected)

    return len(selected) > 0


def render_step3():
    cv_doc = st.session_state.get("cv_doc")
    selected = st.session_state.get("selected_sections", [])
    jd_text = st.session_state.get("jd_text", "")

    if not cv_doc or not selected:
        st.warning("No sections selected. Go back to Step 2.")
        return False

    if "rewrite_result" not in st.session_state:
        with st.spinner("Rewriting selected sections…"):
            try:
                st.session_state.rewrite_result = rewrite(cv_doc, selected, jd_text)
            except RewriteError as e:
                st.error(f"Rewrite failed: {e}")
                if st.button("Retry"):
                    st.rerun()
                return False

    result = st.session_state.rewrite_result

    st.markdown("### Before / After")
    section_map = {s.name: s.text for s in cv_doc.sections}

    for name in selected:
        st.markdown(f"#### {name}")
        col_before, col_after = st.columns(2)
        with col_before:
            st.markdown("**Before**")
            st.text(section_map.get(name, ""))
        with col_after:
            st.markdown("**After**")
            st.text(result.rewrites.get(name, ""))

    return True


def render_step4():
    cv_doc = st.session_state.get("cv_doc")
    rewrite_result = st.session_state.get("rewrite_result")
    selected = st.session_state.get("selected_sections", [])

    if not cv_doc or not rewrite_result:
        st.warning("No rewrite available. Go back to Step 3.")
        return False

    if "docx_result" not in st.session_state:
        with st.spinner("Generating DOCX…"):
            st.session_state.docx_result = build_docx(cv_doc, rewrite_result.rewrites)

    docx_result = st.session_state.docx_result

    if docx_result.used_fallback:
        st.warning("Complex formatting detected — content has been preserved in a standardised layout.")

    st.success("Your revised CV is ready!")

    st.download_button(
        label="Download CVaseline_revised.docx",
        data=docx_result.docx_bytes,
        file_name="CVaseline_revised.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )

    st.markdown("### Changes summary")
    section_map = {s.name: s.text for s in cv_doc.sections}
    for name in selected:
        if name in rewrite_result.rewrites:
            st.markdown(f"**{name}**")
            col_before, col_after = st.columns(2)
            with col_before:
                st.caption("Before")
                st.text(section_map.get(name, ""))
            with col_after:
                st.caption("After")
                st.text(rewrite_result.rewrites[name])

    return True


def main():
    st.set_page_config(page_title="CVaseline", page_icon="📄", layout="centered")
    st.title("CVaseline")
    st.caption("*Smooths everything out in your CV.*")

    if "step" not in st.session_state:
        st.session_state.step = 1

    step = st.session_state.step
    st.progress(step / TOTAL_STEPS, text=f"Step {step} of {TOTAL_STEPS}")

    STEP_TITLES = {1: "Input", 2: "Analysis", 3: "Rewrite", 4: "Download"}
    st.subheader(f"Step {step}: {STEP_TITLES[step]}")

    can_advance = False
    if step == 1:
        can_advance = render_step1()
    elif step == 2:
        can_advance = render_step2()
    elif step == 3:
        can_advance = render_step3()
    elif step == 4:
        can_advance = render_step4()
    else:
        can_advance = True

    st.divider()
    col_back, col_next = st.columns([1, 1])
    with col_back:
        if step > 1:
            if st.button("← Back"):
                st.session_state.step = prev_step(step)
                st.rerun()
    with col_next:
        if step < TOTAL_STEPS:
            if st.button("Next →", disabled=not can_advance):
                st.session_state.step = next_step(step)
                st.rerun()


if __name__ == "__main__":
    main()
