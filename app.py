import streamlit as st
import PyPDF2
import io
from datetime import datetime

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ResumeBloom | AI Resume Analyzer",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# ORIGINAL RESUME ANALYSIS LOGIC
# =====================================================

skills_list = [
    "python", "java", "c++", "machine learning", "data science",
    "sql", "html", "css", "javascript", "cloud computing",
    "deep learning", "ai", "communication", "problem solving"
]


def extract_text(file):
    pdf_reader = PyPDF2.PdfReader(file)
    text = ""

    for page in pdf_reader.pages:
        content = page.extract_text()
        if content:
            text += content

    return text.lower()


def analyze_resume(resume_text):
    found_skills = []

    for skill in skills_list:
        if skill in resume_text:
            found_skills.append(skill)

    score = (len(found_skills) / len(skills_list)) * 100

    return found_skills, score


def get_missing_skills(found_skills):
    return [skill for skill in skills_list if skill not in found_skills][:5]


# =====================================================
# SESSION STATE
# =====================================================

if "current_result" not in st.session_state:
    st.session_state.current_result = None

if "history" not in st.session_state:
    st.session_state.history = []

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


# =====================================================
# CUSTOM CSS - PEACH CORAL THEME
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

:root {
    --peach: #FFF4ED;
    --coral: #E98570;
    --coral-dark: #C96655;
    --cream: #FFFBF8;
    --ink: #493A36;
    --muted: #99857E;
    --border: #F2DED4;
    --green: #479D79;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #FFF9F5;
    color: var(--ink);
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #FFF0E8;
    border-right: 1px solid #F0D9CD;
}

[data-testid="stSidebar"] * {
    color: #59443C;
}

.brand {
    font-family: 'Playfair Display', serif;
    font-size: 28px;
    font-weight: 700;
    color: #B85F50;
    padding: 12px 0 3px;
}

.brand small {
    font-family: 'DM Sans', sans-serif;
    font-size: 10px;
    letter-spacing: 2px;
    color: #A8897D;
    display: block;
    margin-top: 5px;
}

.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(115deg, #FFE4D8, #FFD4C5 55%, #F6B8A6);
    border: 1px solid #F5C5B5;
    border-radius: 25px;
    padding: 38px;
    margin-bottom: 28px;
    box-shadow: 0 10px 30px rgba(193, 112, 89, 0.09);
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,.65);
    color: #B75F4F;
    border: 1px solid #F4C0B0;
    border-radius: 30px;
    padding: 7px 13px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1px;
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    color: #70463D;
    font-size: clamp(30px, 4vw, 43px);
    line-height: 1.2;
    margin: 18px 0 10px;
}

.hero p {
    color: #865D52;
    font-size: 15px;
    max-width: 650px;
    line-height: 1.8;
}

.section-title {
    font-family: 'Playfair Display', serif;
    color: #70483E;
    font-size: 25px;
    font-weight: 700;
    margin: 25px 0 6px;
}

.section-description {
    color: #9C8278;
    font-size: 13px;
    margin-bottom: 19px;
}

.panel {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 19px;
    padding: 23px;
    margin-bottom: 17px;
    box-shadow: 0 5px 20px rgba(145, 91, 70, .045);
}

.metric {
    background: linear-gradient(145deg, #FFFFFF, #FFF0E8);
    border: 1px solid #F0D9CD;
    border-radius: 18px;
    padding: 21px;
    min-height: 135px;
}

.metric-icon {
    font-size: 22px;
    margin-bottom: 12px;
}

.metric-label {
    color: #9A8177;
    font-size: 12px;
    font-weight: 700;
}

.metric-value {
    color: #B65F50;
    font-size: 31px;
    font-weight: 800;
    margin-top: 8px;
}

.skill-pill {
    display: inline-block;
    background: #E8F5EF;
    color: #367C60;
    border: 1px solid #C9E6D7;
    border-radius: 9px;
    padding: 9px 13px;
    margin: 5px 5px 5px 0;
    font-size: 12px;
    font-weight: 700;
    text-transform: capitalize;
}

.missing-pill {
    background: #FFF0E9;
    color: #C36D52;
    border-color: #F5D4C5;
}

.score-circle {
    width: 175px;
    height: 175px;
    border-radius: 50%;
    background: conic-gradient(
        #E98570 var(--score),
        #F8E8E1 var(--score)
    );
    display: flex;
    justify-content: center;
    align-items: center;
    margin: 22px auto;
}

.score-inner {
    width: 143px;
    height: 143px;
    border-radius: 50%;
    background: white;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
}

.score-number {
    font-size: 39px;
    font-weight: 800;
    color: #B75F50;
}

.score-label {
    color: #A18B81;
    font-size: 12px;
}

.tip-card {
    background: #FFF1E9;
    border: 1px solid #F4D6C7;
    border-radius: 15px;
    padding: 18px;
    color: #855D50;
    font-size: 13px;
    line-height: 1.8;
    margin-top: 15px;
}

.feature-card {
    background: white;
    border: 1px solid #F0DED5;
    border-radius: 17px;
    padding: 20px;
    min-height: 140px;
    box-shadow: 0 5px 15px rgba(145, 91, 70, .04);
}

.feature-icon {
    font-size: 25px;
    margin-bottom: 10px;
}

.feature-title {
    color: #754C40;
    font-size: 15px;
    font-weight: 800;
}

.feature-text {
    color: #9A8379;
    font-size: 12px;
    line-height: 1.6;
    margin-top: 7px;
}

.stButton button {
    background: linear-gradient(100deg, #E98570, #D97866);
    color: white;
    border: none;
    border-radius: 11px;
    padding: 11px 22px;
    font-weight: 800;
    transition: .2s ease;
}

.stButton button:hover {
    background: #C96655;
    color: white;
    border: none;
    box-shadow: 0 5px 15px #E9857050;
}

div[data-testid="stFileUploader"] {
    background: #FFFAF7;
    border: 2px dashed #E9AE9B;
    border-radius: 16px;
    padding: 17px;
}

div[data-testid="stFileUploader"] label,
div[data-testid="stFileUploader"] small {
    color: #86665A !important;
}

div[data-testid="stProgress"] > div > div {
    background: #E98570;
}

.stAlert {
    border-radius: 12px;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #F0DED5;
    padding: 15px;
    border-radius: 13px;
}

hr {
    border-color: #F0DED5;
}

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

@media(max-width: 700px) {
    .block-container {
        padding: 1rem;
    }

    .hero {
        padding: 23px;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

with st.sidebar:

    st.markdown("""
    <div class="brand">
        ResumeBloom 🌸
        <small>SMART RESUME ANALYSIS</small>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.caption("MAIN MENU")

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Resume Analyzer",
            "Skill Intelligence",
            "Improvement Tips",
            "Analysis History",
            "About Project"
        ],
        key="page",
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown("### ✨ Your Career Companion")
    st.caption(
        "Understand your resume, discover your strengths "
        "and identify opportunities to improve."
    )

    st.markdown("---")
    st.caption("ResumeBloom | 2026")


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def show_heading(title, description):
    st.markdown(
        f'<div class="section-title">{title}</div>'
        f'<div class="section-description">{description}</div>',
        unsafe_allow_html=True
    )


def show_metric(icon, label, value):
    st.markdown(f"""
    <div class="metric">
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def show_skills(skills, missing=False):
    if not skills:
        st.info("No skills to display.")
        return

    css_class = "skill-pill missing-pill" if missing else "skill-pill"
    symbol = "+" if missing else "✓"

    html = "".join(
        f'<span class="{css_class}">{symbol} {skill}</span>'
        for skill in skills
    )

    st.markdown(html, unsafe_allow_html=True)


def show_score(score):
    st.markdown(f"""
    <div class="panel" style="text-align:center;">
        <div style="color:#9A8177;font-size:12px;font-weight:700;">
            RESUME SKILL COVERAGE
        </div>
        <div class="score-circle" style="--score:{score:.2f}%;">
            <div class="score-inner">
                <div class="score-number">{score:.0f}%</div>
                <div class="score-label">Skill coverage</div>
            </div>
        </div>
        <div style="color:#9A8177;font-size:12px;">
            Based on 14 predefined skills
        </div>
    </div>
    """, unsafe_allow_html=True)


def show_results(result):
    found = result["found"]
    missing = result["missing"]
    score = result["score"]

    a, b, c = st.columns(3)

    with a:
        show_metric("✦", "SKILLS DETECTED", len(found))

    with b:
        show_metric("◈", "SKILL COVERAGE", f"{score:.1f}%")

    with c:
        show_metric("◎", "SKILLS TO EXPLORE", len(missing))

    st.markdown("")

    left, right = st.columns([1, 1.5])

    with left:
        show_score(score)

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("### Your Skill Profile")
        st.caption("Percentage of predefined skills detected.")
        st.progress(score / 100)
        st.write(f"**{len(found)} of {len(skills_list)} skills detected**")

        if score >= 70:
            st.success("Good coverage of the predefined skill list.")
        elif score >= 40:
            st.info("There is room to improve your skill coverage.")
        else:
            st.warning("Explore the suggested skills relevant to your goals.")

        st.markdown("</div>", unsafe_allow_html=True)

    x, y = st.columns(2)

    with x:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("### 🟢 Matched Skills")
        st.caption("Skills detected in your resume")
        show_skills(found)
        st.markdown("</div>", unsafe_allow_html=True)

    with y:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("### 🟠 Missing Skills")
        st.caption("Skills not detected in your resume")
        show_skills(missing, missing=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("""
    <div class="tip-card">
        <b>Important:</b> This score represents the percentage
        of predefined skills detected in your resume. It is
        not a validated ATS score or a measure of your overall
        employability. Only include skills you genuinely possess.
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# DASHBOARD PAGE
# =====================================================

if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">🌸 WELCOME TO RESUMEBLOOM</div>
        <h1>Make Your Resume<br>Bloom With Confidence.</h1>
        <p>
            Discover your skills, understand your resume profile
            and find areas where you can grow.
            Your career improvement journey starts here.
        </p>
    </div>
    """, unsafe_allow_html=True)

    show_heading(
        "Your Dashboard",
        "A simple overview of your resume analysis workspace."
    )

    total = len(st.session_state.history)

    latest_score = (
        f"{st.session_state.history[0]['score']:.1f}%"
        if total else "—"
    )

    detected = (
        len(st.session_state.current_result["found"])
        if st.session_state.current_result else 0
    )

    a, b, c = st.columns(3)

    with a:
        show_metric("📄", "TOTAL ANALYSES", total)

    with b:
        show_metric("✦", "LATEST SKILL COVERAGE", latest_score)

    with c:
        show_metric("✓", "LATEST SKILLS DETECTED", detected)

    show_heading(
        "Explore Your Workspace",
        "Choose a section to get started."
    )

    a, b, c = st.columns(3)

    with a:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📄</div>
            <div class="feature-title">Resume Analyzer</div>
            <div class="feature-text">
                Upload a PDF resume and discover your predefined skills.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Analyze Resume", use_container_width=True):
            st.session_state.page = "Resume Analyzer"
            st.rerun()

    with b:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">💡</div>
            <div class="feature-title">Skill Intelligence</div>
            <div class="feature-text">
                Explore detected skills and skills not found in your resume.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Explore Skills", use_container_width=True):
            st.session_state.page = "Skill Intelligence"
            st.rerun()

    with c:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🌱</div>
            <div class="feature-title">Improvement Tips</div>
            <div class="feature-text">
                Find useful suggestions based on your skill gaps.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("View Suggestions", use_container_width=True):
            st.session_state.page = "Improvement Tips"
            st.rerun()

    if st.session_state.current_result:
        show_heading(
            "Your Latest Analysis",
            "Your most recent resume analysis."
        )

        st.markdown(
            f"**File:** {st.session_state.current_result['filename']}"
        )

        st.markdown(
            f"**Skill coverage:** "
            f"{st.session_state.current_result['score']:.1f}%"
        )


# =====================================================
# RESUME ANALYZER PAGE
# =====================================================

elif page == "Resume Analyzer":

    show_heading(
        "Resume Analyzer",
        "Upload your PDF resume to discover your technical skills."
    )

    st.markdown('<div class="panel">', unsafe_allow_html=True)

    st.markdown("### 📄 Upload Your Resume")
    st.caption("Supported format: PDF")

    uploaded_file = st.file_uploader(
        "Choose your PDF resume",
        type=["pdf"],
        key="resume_upload"
    )

    if uploaded_file:
        st.success(f"Selected: {uploaded_file.name}")
        st.caption(
            f"File size: {uploaded_file.size / 1024:.1f} KB"
        )

        if st.button("✨ Analyze My Resume", use_container_width=True):

            try:
                with st.spinner("Analyzing your resume..."):
                    pdf_bytes = uploaded_file.getvalue()
                    resume_text = extract_text(io.BytesIO(pdf_bytes))

                    if not resume_text.strip():
                        st.error(
                            "Could not extract text. "
                            "Please upload a text-based PDF."
                        )

                    else:
                        found, score = analyze_resume(resume_text)
                        missing = get_missing_skills(found)

                        result = {
                            "filename": uploaded_file.name,
                            "found": found,
                            "missing": missing,
                            "score": score,
                            "date": datetime.now().strftime(
                                "%d %b %Y, %I:%M %p"
                            )
                        }

                        st.session_state.current_result = result
                        st.session_state.history.insert(0, result)

                        st.success("Resume analysis completed!")

            except Exception as e:
                st.error(f"Analysis error: {e}")

    st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.current_result:
        show_heading(
            "Analysis Results",
            "Your latest resume analysis."
        )

        show_results(st.session_state.current_result)


# =====================================================
# SKILL INTELLIGENCE PAGE
# =====================================================

elif page == "Skill Intelligence":

    show_heading(
        "Skill Intelligence",
        "Understand your technical strengths and skill gaps."
    )

    result = st.session_state.current_result

    if result:

        st.markdown("### Your Detected Skills")
        show_skills(result["found"])

        st.markdown("---")

        st.markdown("### Skills Not Detected")
        show_skills(result["missing"], missing=True)

        st.markdown("---")

        st.markdown("### Skill Coverage by Category")

        categories = {
            "Programming": ["python", "java", "c++"],
            "Web Development": ["html", "css", "javascript"],
            "Data & AI": [
                "machine learning", "data science",
                "deep learning", "ai", "sql"
            ],
            "Other Skills": [
                "cloud computing", "communication",
                "problem solving"
            ]
        }

        for category, category_skills in categories.items():

            detected = [
                skill for skill in category_skills
                if skill in result["found"]
            ]

            coverage = len(detected) / len(category_skills)

            st.markdown(f"**{category}**")
            st.progress(coverage)

            st.caption(
                f"{len(detected)} of {len(category_skills)} skills detected"
            )

    else:
        st.info(
            "Please analyze a resume first. "
            "Your skill intelligence report will appear here."
        )


# =====================================================
# IMPROVEMENT TIPS PAGE
# =====================================================

elif page == "Improvement Tips":

    show_heading(
        "Resume Improvement",
        "Suggestions based on the skills not detected in your resume."
    )

    result = st.session_state.current_result

    if result:

        suggestions = {
            "python": "Explore Python programming, practice problem solving and build small applications.",
            "java": "Practice Java fundamentals, OOP concepts and basic coding problems.",
            "c++": "Strengthen C++ fundamentals, data structures and problem solving.",
            "machine learning": "Learn supervised learning, model evaluation and practical ML workflows.",
            "data science": "Explore data cleaning, analysis and visualization.",
            "sql": "Practice SQL queries, joins, grouping and database concepts.",
            "html": "Learn semantic HTML and accessible web page structure.",
            "css": "Practice responsive layouts, Flexbox, Grid and modern styling.",
            "javascript": "Practice DOM manipulation, events and asynchronous JavaScript.",
            "cloud computing": "Explore cloud fundamentals, deployment and cloud services.",
            "deep learning": "Study neural networks and practical deep learning concepts.",
            "ai": "Explore AI fundamentals and practical applications.",
            "communication": "Practice explaining technical ideas clearly and confidently.",
            "problem solving": "Practice logical reasoning and programming exercises."
        }

        if result["missing"]:

            for skill in result["missing"]:
                st.markdown(f"""
                <div class="panel">
                    <b style="color:#B75F50;">🌱 {skill.title()}</b>
                    <p style="color:#927A70;font-size:13px;margin-top:8px;">
                        {suggestions.get(skill, "Explore this skill and add relevant experience if applicable.")}
                    </p>
                </div>
                """, unsafe_allow_html=True)

        else:
            st.success(
                "All skills from the predefined list were detected."
            )

        st.markdown("""
        <div class="tip-card">
            Remember: These are learning suggestions, not requirements.
            Include a skill in your resume only when you genuinely
            understand or possess it.
        </div>
        """, unsafe_allow_html=True)

    else:
        st.info("Analyze a resume first to receive improvement suggestions.")


# =====================================================
# ANALYSIS HISTORY PAGE
# =====================================================

elif page == "Analysis History":

    show_heading(
        "Analysis History",
        "Review resumes analyzed during this browser session."
    )

    history = st.session_state.history

    if history:

        for index, item in enumerate(history):

            with st.expander(
                f"📄 {item['filename']} — {item['date']}"
            ):

                st.metric(
                    "Skill Coverage",
                    f"{item['score']:.1f}%"
                )

                st.write(
                    f"Skills detected: {len(item['found'])}"
                )

                show_skills(item["found"])

        report_lines = ["RESUME ANALYZER REPORT", ""]

        for item in history:
            report_lines.extend([
                f"Resume: {item['filename']}",
                f"Date: {item['date']}",
                f"Skill Coverage: {item['score']:.1f}%",
                f"Detected Skills: {', '.join(item['found'])}",
                f"Missing Skills: {', '.join(item['missing'])}",
                "-" * 40
            ])

        st.download_button(
            "⬇ Download History Report",
            data="\n".join(report_lines),
            file_name="resume_analysis_history.txt",
            mime="text/plain"
        )

        if st.button("Clear Session History"):
            st.session_state.history = []
            st.session_state.current_result = None
            st.rerun()

    else:
        st.info(
            "No analysis history yet. Upload a resume to get started."
        )


# =====================================================
# ABOUT PROJECT PAGE
# =====================================================

elif page == "About Project":

    show_heading(
        "About ResumeBloom",
        "An overview of our AI Resume Analyzer project."
    )

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">ABOUT THE PROJECT</div>
        <h1>ResumeBloom 🌸</h1>
        <p>
            ResumeBloom is a resume analysis application designed
            to extract text from PDF resumes, identify predefined
            skills and show users areas where they may improve.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Technologies Used")

    a, b, c = st.columns(3)

    with a:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🐍</div>
            <div class="feature-title">Python</div>
            <div class="feature-text">Application logic and analysis.</div>
        </div>
        """, unsafe_allow_html=True)

    with b:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">⚡</div>
            <div class="feature-title">Streamlit</div>
            <div class="feature-text">Interactive web interface.</div>
        </div>
        """, unsafe_allow_html=True)

    with c:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📑</div>
            <div class="feature-title">PyPDF2</div>
            <div class="feature-text">PDF text extraction.</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### How It Works")

    st.markdown("""
    1. Upload a text-based PDF resume.
    2. Extract text from the PDF.
    3. Identify matches against 14 predefined skills.
    4. Calculate skill coverage.
    5. Display detected skills and improvement suggestions.
    """)

    st.markdown("""
    <div class="tip-card">
        <b>Project limitation:</b> The current implementation uses
        predefined keyword detection. It does not perform
        semantic AI analysis, compare against a job description,
        or calculate a validated ATS score.
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# FOOTER
# =====================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center;padding:15px;color:#A18A80;font-size:12px;">
    <b style="color:#B75F50;">ResumeBloom 🌸</b><br>
    Built with Python and Streamlit<br>
    Your resume. Your skills. Your growth.
</div>
""", unsafe_allow_html=True)