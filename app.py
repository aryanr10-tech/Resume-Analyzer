
import streamlit as st
import pandas as pd
import fitz
import io
import html
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from modules.job_matcher import match_resume_with_job
from modules.skill_extractor import extract_skills, extract_flat_skills
from modules.job_recommender import recommend_jobs

try:
    from modules.model_evaluation import analyze_dataset
except ImportError:
    analyze_dataset = None


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Resume Analyzer | Career Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# PREMIUM CSS
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #101B35;
    --blue: #2563EB;
    --teal: #0D9488;
    --text: #172033;
    --muted: #64748B;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 5% 5%, #DBEAFE 0, transparent 28%),
        radial-gradient(circle at 95% 10%, #CCFBF1 0, transparent 25%),
        #F5F7FC;
    color: var(--text);
}

.block-container {
    max-width: 1280px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101B35, #172C50);
    border-right: 1px solid #263B60;
}

[data-testid="stSidebar"] * {
    color: #E8EEFC !important;
}

[data-testid="stSidebar"] hr {
    border-color: #344766;
}

h1, h2, h3 {
    color: #101B35 !important;
    font-weight: 800 !important;
    letter-spacing: -0.5px;
}

p {
    line-height: 1.7;
}

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(110deg, #2563EB, #0D9488);
    color: white !important;
    border: none;
    border-radius: 12px;
    padding: 0.65rem 1.2rem;
    font-weight: 700;
    transition: all 0.25s ease;
    box-shadow: 0 5px 15px rgba(37,99,235,0.16);
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 24px rgba(37,99,235,0.25);
}

[data-testid="stMetric"],
[data-testid="stFileUploader"],
div[data-testid="stExpander"] {
    background: white;
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 15px;
    box-shadow: 0 5px 20px rgba(16,27,53,0.045);
    transition: all 0.25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 25px rgba(16,27,53,0.09);
}

[data-testid="stMetricValue"] {
    color: #2563EB !important;
    font-weight: 800;
}

.stTextInput input,
.stTextArea textarea {
    border-radius: 11px !important;
    border-color: #CBD5E1 !important;
    background: white !important;
}

.stTabs [data-baseweb="tab"] {
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    color: #2563EB !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    overflow: hidden;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

.hero-card {
    background: linear-gradient(120deg, #101B35 0%, #1D3B69 60%, #0D9488 130%);
    color: white;
    padding: 38px;
    border-radius: 22px;
    margin-bottom: 28px;
    box-shadow: 0 14px 35px rgba(16,27,53,0.16);
    animation: fadeUp 0.7s ease both;
}

.hero-card h1 {
    color: white !important;
    font-size: 2.45rem !important;
    margin-bottom: 8px;
}

.hero-card p {
    color: #DCE8FA;
    font-size: 1rem;
    margin-bottom: 0;
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.13);
    color: #D9FFF7;
    padding: 7px 14px;
    border-radius: 30px;
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 15px;
}

.section-card {
    background: white;
    padding: 23px;
    border: 1px solid #E5EAF2;
    border-radius: 17px;
    box-shadow: 0 6px 22px rgba(16,27,53,0.05);
    margin: 12px 0;
    transition: transform 0.25s ease;
}

.section-card:hover {
    transform: translateY(-4px);
}

.skill-chip {
    display: inline-block;
    padding: 7px 12px;
    margin: 4px;
    border-radius: 30px;
    background: #EAF2FF;
    color: #1D4ED8;
    font-size: 13px;
    font-weight: 600;
}

.footer {
    text-align: center;
    color: #64748B;
    padding: 25px 0 8px;
    font-size: 12px;
}

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(18px); }
    to { opacity: 1; transform: translateY(0); }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.01ms !important;
        transition-duration: 0.01ms !important;
    }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "resume_text": "",
    "resume_name": "",
    "match_result": None,
    "job_results": None,
    "quality_result": None,
    "suggestions": [],
    "analysis_done": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def read_pdf(uploaded_file):
    """Extract text from uploaded PDF."""
    try:
        pdf_bytes = uploaded_file.getvalue()
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
        text = "\n".join(page.get_text() for page in document)
        document.close()
        return text.strip()
    except Exception as e:
        st.error(f"Could not read PDF: {e}")
        return ""


def calculate_resume_quality(text):
    """Rule-based resume completeness score."""
    checks = {
        "Contact Information": any(
            word in text.lower()
            for word in ["email", "phone", "contact", "@"]
        ),
        "Skills": any(
            word in text.lower()
            for word in ["skills", "technical skills", "programming"]
        ),
        "Education": any(
            word in text.lower()
            for word in ["education", "university", "college", "degree"]
        ),
        "Projects": "project" in text.lower(),
        "Experience": any(
            word in text.lower()
            for word in ["experience", "employment", "internship"]
        ),
        "Certifications": any(
            word in text.lower()
            for word in ["certification", "certificate"]
        )
    }

    score = round(sum(checks.values()) / len(checks) * 100)
    return score, checks


def generate_suggestions(checks):
    suggestions = []

    for section, present in checks.items():
        if not present:
            suggestions.append(
                f"Consider adding a clear {section} section to your resume."
            )

    if not suggestions:
        suggestions.append(
            "Your resume contains all the basic sections checked by this tool."
        )

    return suggestions


def safe_dataframe(data):
    """Convert different data formats into a DataFrame."""
    if isinstance(data, pd.DataFrame):
        return data.copy()

    if isinstance(data, list):
        return pd.DataFrame(data)

    if isinstance(data, dict):
        try:
            return pd.DataFrame(data)
        except Exception:
            return pd.DataFrame([data])

    return pd.DataFrame()


def display_skills(skills):
    if not skills:
        st.info("No matching skills identified.")
        return

    chips = ""
    for skill in skills:
        chips += (
            '<span class="skill-chip">'
            + html.escape(str(skill))
            + '</span>'
        )

    st.markdown(chips, unsafe_allow_html=True)


def generate_pdf_report(
    resume_name,
    quality_score,
    skills,
    match_result=None,
    jobs=None
):
    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#14213D"),
        fontSize=21,
        leading=27,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#2563EB"),
        spaceBefore=14,
        spaceAfter=8
    )

    body_style = styles["BodyText"]

    story = [
        Paragraph("Resume Analyzer", title_style),
        Paragraph("Resume Analysis Report", styles["Heading2"]),
        Spacer(1, 12),
        Paragraph(
            f"<b>Resume:</b> {html.escape(str(resume_name))}",
            body_style
        ),
        Paragraph(
            f"<b>Generated:</b> {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            body_style
        ),
        Spacer(1, 12),
        Paragraph("Resume Completeness", heading_style),
        Paragraph(f"Completeness Score: {quality_score}%", body_style),
        Spacer(1, 8),
        Paragraph("Identified Skills", heading_style),
        Paragraph(
            html.escape(", ".join(skills) if skills else "No skills identified"),
            body_style
        )
    ]

    if match_result:
        story.append(Paragraph("Job Description Matching", heading_style))
        story.append(
            Paragraph(
                f"Overall Similarity: {match_result.get('match_score', 0)}%",
                body_style
            )
        )
        story.append(
            Paragraph(
                f"TF-IDF: {match_result.get('tfidf_score', 0)}%",
                body_style
            )
        )
        story.append(
            Paragraph(
                f"Semantic Similarity: {match_result.get('semantic_score', 0)}%",
                body_style
            )
        )
        story.append(
            Paragraph(
                "Matched Skills: " + html.escape(
                    ", ".join(match_result.get("matched_skills", []))
                ),
                body_style
            )
        )
        story.append(
            Paragraph(
                "Missing Skills: " + html.escape(
                    ", ".join(match_result.get("missing_skills", []))
                ),
                body_style
            )
        )

    if jobs:
        story.append(Paragraph("Job Recommendations", heading_style))

        table_data = [["Job Role", "Company", "Match Score"]]

        for job in jobs[:10]:
            table_data.append([
                str(job.get("title", "")),
                str(job.get("company", "")),
                f"{job.get('match_score', 0)}%"
            ])

        table = Table(table_data, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#14213D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DCE3EE")),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ]))
        story.append(table)

    story.append(Spacer(1, 18))
    story.append(
        Paragraph(
            "<i>Note: Completeness is rule-based. Similarity scores "
            "are not hiring probabilities or guarantees.</i>",
            styles["Italic"]
        )
    )

    document.build(story)
    buffer.seek(0)
    return buffer


def show_hero(title, subtitle, tag="AI POWERED CAREER PLATFORM"):
    st.markdown(
        f"""
        <div class="hero-card">
            <span class="hero-tag">{html.escape(tag)}</span>
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_page_heading(title, description):
    st.markdown(f"## {title}")
    st.caption(description)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown(
        """
        <div style="padding:15px 5px 25px 5px;">
            <div style="font-size:34px;">✦</div>
            <div style="font-size:21px;font-weight:800;">
                Resume Analyzer
            </div>
            <div style="font-size:11px;color:#AFC1DE;">
                RESUME INTELLIGENCE PLATFORM
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown("### NAVIGATION")

    page = st.radio(
        "Choose a section",
        [
            "Home",
            "Resume Analyzer",
            "Job Recommendations",
            "Resume Dashboard",
            "Dataset Analysis",
            "About Project"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown("### SYSTEM STATUS")
    st.success("Application Ready")

    st.markdown(
        """
        <div style="font-size:12px;color:#AFC1DE;line-height:2;">
            ✦ Resume Intelligence<br>
            ✦ Semantic Matching<br>
            ✦ Career Recommendations<br>
            ✦ PDF Reporting
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.caption("Resume Analyzer · MCA Project")


# =========================================================
# HOME PAGE
# =========================================================

if page == "Home":

    show_hero(
        "Your Career, Smarter.",
        "Analyze your resume, discover your strengths and explore job roles that match your skills."
    )

    st.markdown("## Welcome to Resume Analyzer")
    st.write(
        "An intelligent resume analysis platform designed to "
        "help candidates understand their profile and explore "
        "relevant career opportunities."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(
            '<div class="section-card"><h3>01 · Analyze</h3>'
            '<p>Extract skills and review resume completeness.</p></div>',
            unsafe_allow_html=True
        )

    with c2:
        st.markdown(
            '<div class="section-card"><h3>02 · Match</h3>'
            '<p>Compare your resume with a job description.</p></div>',
            unsafe_allow_html=True
        )

    with c3:
        st.markdown(
            '<div class="section-card"><h3>03 · Discover</h3>'
            '<p>Explore job roles based on your profile.</p></div>',
            unsafe_allow_html=True
        )

    st.markdown("## Explore the platform")

    a, b = st.columns(2)

    with a:
        st.info("**Resume Analyzer**\n\nUpload a PDF and identify your skills.")
        st.info("**Resume Dashboard**\n\nView your analysis summary.")

    with b:
        st.info("**Job Recommendations**\n\nDiscover relevant sample job roles.")
        st.info("**Dataset Analysis**\n\nExplore resume dataset insights.")

    st.markdown(
        '<div class="footer">Designed for smarter career exploration · Resume Analyzer</div>',
        unsafe_allow_html=True
    )


# =========================================================
# RESUME ANALYZER
# =========================================================

elif page == "Resume Analyzer":

    show_hero(
        "Resume Analyzer",
        "Upload your resume and discover what makes your profile stand out.",
        "01 · RESUME INTELLIGENCE"
    )

    show_page_heading(
        "Upload your resume",
        "PDF format is supported. You can also paste resume text manually."
    )

    upload_col, info_col = st.columns([1.5, 1])

    with upload_col:
        uploaded_file = st.file_uploader(
            "Choose your resume PDF",
            type=["pdf"],
            help="Upload a text-based PDF resume."
        )

    with info_col:
        st.markdown(
            """
            <div class="section-card">
                <h3>What you'll get</h3>
                <p>✓ Extracted skills</p>
                <p>✓ Resume completeness</p>
                <p>✓ Improvement suggestions</p>
                <p>✓ Job description matching</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    resume_input = ""

    if uploaded_file:
        resume_input = read_pdf(uploaded_file)
        if resume_input:
            st.success(f"Resume loaded: {uploaded_file.name}")
            st.session_state.resume_name = uploaded_file.name

    manual_text = st.text_area(
        "Or paste your resume text here",
        height=180,
        placeholder="Paste your resume content..."
    )

    if manual_text.strip():
        resume_input = manual_text.strip()
        st.session_state.resume_name = "Manual Resume"

    if st.button("✦ Analyze My Resume", use_container_width=True):

        if not resume_input.strip():
            st.warning("Please upload a PDF or paste your resume text.")
        else:
            with st.spinner("Analyzing your resume..."):

                st.session_state.resume_text = resume_input

                try:
                    skills_by_category = extract_skills(resume_input)
                    flat_skills = extract_flat_skills(resume_input)

                    quality_score, checks = calculate_resume_quality(
                        resume_input
                    )

                    suggestions = generate_suggestions(checks)

                    st.session_state.skills_by_category = skills_by_category
                    st.session_state.flat_skills = flat_skills
                    st.session_state.quality_result = (quality_score, checks)
                    st.session_state.suggestions = suggestions
                    st.session_state.analysis_done = True
                    st.session_state.match_result = None

                except Exception as e:
                    st.error(f"Analysis error: {e}")

    if st.session_state.analysis_done:

        st.markdown("---")
        st.markdown("## Your Resume Insights")

        score, checks = st.session_state.quality_result

        m1, m2, m3 = st.columns(3)

        with m1:
            st.metric("Completeness Score", f"{score}%")

        with m2:
            st.metric(
                "Skills Identified",
                len(st.session_state.flat_skills)
            )

        with m3:
            st.metric(
                "Resume Word Count",
                len(st.session_state.resume_text.split())
            )

        st.progress(score / 100)

        st.markdown("### Identified Skills")

        for category, category_skills in st.session_state.skills_by_category.items():
            if category_skills:
                with st.expander(f"✦ {category}", expanded=True):
                    display_skills(category_skills)

        st.markdown("### Resume Completeness Checklist")

        checklist_cols = st.columns(2)

        for i, (section, present) in enumerate(checks.items()):
            with checklist_cols[i % 2]:
                if present:
                    st.success(f"✓ {section}")
                else:
                    st.warning(f"○ {section} — Missing")

        st.markdown("### Improvement Suggestions")

        for suggestion in st.session_state.suggestions:
            st.write("• " + suggestion)

        st.markdown("---")
        st.markdown("## Match with a Job Description")

        job_description = st.text_area(
            "Paste the target Job Description",
            height=180,
            placeholder="Paste the job requirements here..."
        )

        if st.button("Calculate Job Match", use_container_width=True):

            if not job_description.strip():
                st.warning("Please enter a Job Description.")
            else:
                with st.spinner("Calculating text and semantic similarity..."):
                    try:
                        result = match_resume_with_job(
                            st.session_state.resume_text,
                            job_description
                        )
                        st.session_state.match_result = result

                    except Exception as e:
                        st.error(f"Matching error: {e}")

        result = st.session_state.match_result

        if result:

            st.markdown("### Matching Results")

            a, b, c, d = st.columns(4)

            a.metric("Overall Match", f"{result.get('match_score', 0)}%")
            b.metric("BoW Similarity", f"{result.get('bow_score', 0)}%")
            c.metric("TF-IDF Similarity", f"{result.get('tfidf_score', 0)}%")
            d.metric("Semantic Similarity", f"{result.get('semantic_score', 0)}%")

            st.progress(
                max(0, min(100, float(result.get("match_score", 0)))) / 100
            )

            left, right = st.columns(2)

            with left:
                st.markdown("#### Matched Skills")
                display_skills(result.get("matched_skills", []))

            with right:
                st.markdown("#### Missing Skills")
                display_skills(result.get("missing_skills", []))

            st.caption(
                "Similarity score indicates textual/semantic relevance, "
                "not the probability of getting hired."
            )

        st.markdown("---")

        report = generate_pdf_report(
            st.session_state.resume_name,
            score,
            st.session_state.flat_skills,
            st.session_state.match_result
        )

        st.download_button(
            "⬇ Download Resume Analysis Report",
            data=report,
            file_name="Resume_Analysis_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )


# =========================================================
# JOB RECOMMENDATIONS
# =========================================================

elif page == "Job Recommendations":

    show_hero(
        "Discover Your Next Role",
        "Explore job profiles that align with your skills and resume.",
        "02 · CAREER DISCOVERY"
    )

    if not st.session_state.resume_text:
        st.warning(
            "Please analyze your resume first from the Resume Analyzer page."
        )

    else:

        st.markdown("## Your Recommendations")

        if st.button("✦ Find Matching Job Roles", use_container_width=True):

            with st.spinner("Finding relevant job profiles..."):
                try:
                    st.session_state.job_results = recommend_jobs(
                        st.session_state.resume_text
                    )
                except Exception as e:
                    st.error(f"Recommendation error: {e}")

        jobs = st.session_state.job_results

        if jobs:

            for index, job in enumerate(jobs):

                title = job.get("title", "Job Role")
                company = job.get("company", "Sample Company")
                score = job.get("match_score", 0)

                with st.container(border=True):

                    left, right = st.columns([3, 1])

                    with left:
                        st.markdown(f"### {index + 1}. {title}")
                        st.caption(company)

                    with right:
                        st.metric("Match Score", f"{score}%")

                    st.progress(
                        max(0, min(100, float(score))) / 100
                    )

                    st.write(job.get("description", ""))

                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown("**Matched Skills**")
                        display_skills(job.get("matched_skills", []))

                    with col2:
                        st.markdown("**Skills to Improve**")
                        display_skills(job.get("missing_skills", []))

            st.caption(
                "These recommendations are based on predefined sample job "
                "profiles, not live job vacancies."
            )

        elif jobs is not None:
            st.info("No job recommendations available.")


# =========================================================
# RESUME DASHBOARD
# =========================================================

elif page == "Resume Dashboard":

    show_hero(
        "Your Career Dashboard",
        "A clear overview of your resume profile and analysis.",
        "03 · PERSONAL INSIGHTS"
    )

    if not st.session_state.analysis_done:

        st.info("Analyze your resume first to view your dashboard.")

    else:

        score, checks = st.session_state.quality_result
        skills = st.session_state.flat_skills

        st.markdown("## Profile Overview")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Completeness", f"{score}%")
        c2.metric("Total Skills", len(skills))
        c3.metric(
            "Word Count",
            len(st.session_state.resume_text.split())
        )
        c4.metric(
            "Sections Present",
            sum(checks.values())
        )

        st.markdown("### Resume Completeness")

        st.progress(score / 100)

        for section, present in checks.items():
            if present:
                st.success(f"✓ {section}")
            else:
                st.warning(f"Missing: {section}")

        st.markdown("### Skills Profile")

        display_skills(skills)

        if st.session_state.match_result:

            st.markdown("### Latest Job Match")

            result = st.session_state.match_result

            x, y, z = st.columns(3)

            x.metric("Overall", f"{result.get('match_score', 0)}%")
            y.metric("TF-IDF", f"{result.get('tfidf_score', 0)}%")
            z.metric("Semantic", f"{result.get('semantic_score', 0)}%")


# =========================================================
# DATASET ANALYSIS
# =========================================================

elif page == "Dataset Analysis":

    show_hero(
        "Dataset Intelligence",
        "Explore resume profiles, skill distributions and dataset insights.",
        "04 · DATA EXPLORATION"
    )

    if analyze_dataset is None:

        st.error("Dataset analysis module could not be imported.")

    else:

        if st.button("✦ Load Dataset Insights", use_container_width=True):

            with st.spinner("Analyzing resume dataset..."):
                try:
                    st.session_state.dataset_result = analyze_dataset()
                except Exception as e:
                    st.error(f"Dataset analysis error: {e}")

        dataset_result = st.session_state.get("dataset_result")

        if dataset_result:

            if not isinstance(dataset_result, dict):
                st.error("Unexpected dataset analysis format.")
            else:

                summary = dataset_result.get("summary", {})

                if isinstance(summary, pd.DataFrame):
                    summary = (
                        summary.iloc[0].to_dict()
                        if not summary.empty else {}
                    )

                if not isinstance(summary, dict):
                    summary = {}

                st.markdown("## Dataset Overview")

                m1, m2, m3 = st.columns(3)

                m1.metric(
                    "Total Resumes",
                    summary.get("total_resumes", 0)
                )

                m2.metric(
                    "Unique Skills",
                    summary.get("unique_skills", 0)
                )

                m3.metric(
                    "Complete Profiles",
                    summary.get("complete_profiles", 0)
                )

                m4, m5, m6 = st.columns(3)

                m4.metric(
                    "Average Skills",
                    summary.get("average_skills", 0)
                )

                m5.metric(
                    "Average Projects",
                    summary.get("average_projects", 0)
                )

                m6.metric(
                    "Average Certifications",
                    summary.get("average_certifications", 0)
                )

                top_skills = safe_dataframe(
                    dataset_result.get("top_skills")
                )

                missing_data = safe_dataframe(
                    dataset_result.get("missing_data")
                )

                education_data = safe_dataframe(
                    dataset_result.get("education_data")
                )

                profiles = safe_dataframe(
                    dataset_result.get("profiles")
                )

                st.markdown("---")
                st.markdown("## Most Common Skills")

                if not top_skills.empty:

                    st.dataframe(
                        top_skills,
                        use_container_width=True,
                        hide_index=True
                    )

                    if top_skills.shape[1] >= 2:
                        chart_data = top_skills.copy()
                        chart_data.iloc[:, 1] = pd.to_numeric(
                            chart_data.iloc[:, 1],
                            errors="coerce"
                        )
                        chart_data = chart_data.dropna(
                            subset=[chart_data.columns[1]]
                        )

                        if not chart_data.empty:
                            chart_data = chart_data.set_index(
                                chart_data.columns[0]
                            )
                            st.bar_chart(chart_data.iloc[:, 0])

                else:
                    st.info("No top skills data available.")

                st.markdown("---")
                st.markdown("## Missing Profile Information")

                if not missing_data.empty:
                    st.dataframe(
                        missing_data,
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.info("No missing data summary available.")

                st.markdown("---")
                st.markdown("## Education Distribution")

                if not education_data.empty:

                    st.dataframe(
                        education_data,
                        use_container_width=True,
                        hide_index=True
                    )

                    if education_data.shape[1] >= 2:
                        chart_data = education_data.copy()
                        chart_data.iloc[:, 1] = pd.to_numeric(
                            chart_data.iloc[:, 1],
                            errors="coerce"
                        )
                        chart_data = chart_data.dropna(
                            subset=[chart_data.columns[1]]
                        )

                        if not chart_data.empty:
                            chart_data = chart_data.set_index(
                                chart_data.columns[0]
                            )
                            st.bar_chart(chart_data.iloc[:, 0])

                else:
                    st.info("No education distribution available.")

                st.markdown("---")
                st.markdown("## Resume Profile Preview")

                if not profiles.empty:
                    st.dataframe(
                        profiles.head(10),
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.info("No profile preview available.")

                st.caption(
                    "This section presents descriptive dataset statistics. "
                    "It does not represent supervised model accuracy."
                )


# =========================================================
# ABOUT PROJECT
# =========================================================

elif page == "About Project":

    show_hero(
        "About Resume Analyzer",
        "A smarter way to understand resumes and explore career opportunities.",
        "PROJECT OVERVIEW"
    )

    st.markdown("## Project Overview")

    st.write(
        "AI Resume Analyzer and Job Recommender is an application "
        "that extracts skills from resumes, evaluates resume "
        "completeness, compares resumes with job descriptions and "
        "recommends relevant sample job profiles."
    )

    st.markdown("## Core Features")

    features = [
        ("Resume Parsing", "Extracts text from PDF resumes using PyMuPDF."),
        ("Skill Extraction", "Identifies skills using a predefined skill database."),
        ("Resume Analysis", "Checks the presence of important resume sections."),
        ("Text Matching", "Uses BoW, TF-IDF and Sentence-BERT similarity."),
        ("Job Recommendations", "Ranks predefined sample job profiles."),
        ("Dataset Analysis", "Displays descriptive resume dataset insights."),
        ("PDF Reporting", "Creates downloadable resume analysis reports.")
    ]

    for title, description in features:
        st.markdown(
            f"""
            <div class="section-card">
                <h3>{html.escape(title)}</h3>
                <p>{html.escape(description)}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("## Technologies Used")

    technologies = [
        "Python", "Streamlit", "Pandas", "NumPy",
        "Scikit-learn", "Sentence Transformers",
        "PyMuPDF", "Matplotlib", "ReportLab"
    ]

    display_skills(technologies)

    st.markdown("## Important Notes")

    st.info(
        "Resume completeness is rule-based. Skill extraction uses "
        "a predefined dictionary. Similarity scores are not hiring "
        "probabilities. Job recommendations use predefined sample "
        "profiles and are not live vacancies."
    )


# =========================================================
# FOOTER
# =========================================================

st.markdown("---")
st.markdown(
    """
    <div class="footer">
        <b>Resume Analyzer</b> · AI Resume Analyzer & Job Recommender<br>
        Built with Python and Streamlit · Intelligent Career Exploration
    </div>
    """,
    unsafe_allow_html=True
)
