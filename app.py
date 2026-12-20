import streamlit as st
import json
from datetime import datetime
from io import BytesIO
from pypdf import PdfReader

from agents.reader_agent import read_report
from pipeline import run_medlens_pipeline
from supabase_store import (
    save_report,
    save_test_results,
    save_explanation,
    save_doctor_prep,
    get_user_reports,
    get_report_details,
)


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="MedLens AI",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# THEME / CSS
# ============================================================

st.markdown(
    """
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@700;800&display=swap');

:root {
    --bg:#0a1712;
    --panel:#14271f;
    --panel2:#1b3429;
    --panel3:#10231d;
    --gold:#8e6710;
    --gold2:#c69a2c;
    --cream:#fff6df;
    --muted:#c1cec3;
    --line:rgba(220,190,104,.20);
    --green:#5b9b7b;
    --red:#c98276;
}

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stApp"],
section[data-testid="stSidebar"] {
    background:#0a1712 !important;
    color:#f4f1e8;
    font-family:'DM Sans',sans-serif;
}

[data-testid="stSidebar"] > div:first-child {
    background:#0a1712!important;
}

[data-testid="stHeader"] {
    background:transparent;
}

[data-testid="stToolbar"] {
    right:1rem;
}

.block-container {
    padding:0 2rem 2rem 2rem;
    max-width:1500px;
}

#MainMenu,
footer {
    visibility:hidden;
}

.page-context {
    font-size:13px;
    font-weight:700;
    letter-spacing:.25px;
    color:#dce8dc;
    padding:8px 2px;
}

.brandbar {
    margin:0 -2rem 20px -2rem;
    padding:10px 2.1%;
    background:#0a1712;
    border-bottom:1px solid rgba(91,155,123,.16);
    display:flex;
    align-items:center;
    justify-content:space-between;
}

.brand {
    display:flex;
    align-items:center;
    gap:10px;
    font-weight:800;
    font-size:17px;
}

.brand-mark {
    width:36px;
    height:36px;
    border-radius:10px;
    background:linear-gradient(135deg,#f0c65c,#a97912);
    color:#15221b;
    display:flex;
    align-items:center;
    justify-content:center;
    font-size:21px;
    box-shadow:0 0 0 1px #edc55c;
}

.brand small {
    display:block;
    color:#aeb9ae;
    font-size:9px;
    font-weight:400;
    letter-spacing:.2px;
}

.brand em {
    font-style:normal;
    color:var(--gold2);
    font-size:10px;
    border:1px solid #8c702c;
    padding:1px 4px;
    border-radius:5px;
}

h1,h2,h3,h4 {
    color:#f6f1e5 !important;
}

h1 {
    font-size:32px !important;
    font-weight:800 !important;
    letter-spacing:-.7px;
}

h2 {
    font-family:'Playfair Display',serif !important;
    font-size:25px !important;
}

h3 {
    font-size:19px !important;
}

p, label, li {
    color:#d4ddd4;
}

div[data-testid="stMarkdownContainer"] p {
    line-height:1.55;
}

.card {
    background:linear-gradient(
        135deg,
        rgba(31,56,45,.98),
        rgba(20,43,34,.98)
    );
    border:1px solid rgba(202,187,128,.19);
    border-radius:19px;
    padding:19px 20px;
    box-shadow:0 10px 24px rgba(0,0,0,.13);
    margin-bottom:12px;
}

.card.tight {
    padding:14px 16px;
}

.notice {
    background:linear-gradient(120deg,#132d22,#10251b);
    color:#dce7dc;
    border:1px solid rgba(91,155,123,.25);
    border-left:3px solid #5b9b7b;
    padding:12px 15px;
    border-radius:12px;
    margin:8px 0 18px 0;
    font-size:14px;
}

.notice * {
    color:#dce7dc !important;
}

.muted {
    color:var(--muted);
    font-size:13px;
}

.gold {
    color:var(--gold2);
}

.big-brand {
    font-family:'DM Sans',sans-serif;
    font-size:clamp(64px,12vw,130px);
    font-weight:800;
    letter-spacing:-7px;
    text-align:center;
    line-height:1.1;
    color:rgba(190,145,20,.14);
    margin:28px 0 10px;
}

div.stButton > button,
div.stButton > button[kind="primary"] {
    background:linear-gradient(135deg,#9a741b,#73520c)!important;
    color:#fffdf5!important;
    border:1px solid #c49a2d!important;
    border-radius:11px!important;
    font-weight:800!important;
    box-shadow:0 5px 14px rgba(0,0,0,.22)!important;
}

div.stButton > button:not([kind="primary"]) {
    background:#192d23!important;
    color:#f6f0df!important;
    border:1px solid rgba(210,190,125,.28)!important;
}

div.stButton > button:hover {
    border-color:#c69a2c!important;
    color:#fff!important;
    background:#304635!important;
}

div[data-testid="stTextArea"] textarea,
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
div[data-testid="stSelectbox"] div[data-baseweb="select"] {
    background:#0d2019!important;
    color:#f3f0e8!important;
    border:1px solid rgba(214,165,44,.3)!important;
    border-radius:9px!important;
}

div[data-testid="stFileUploader"] section {
    background:#10231c;
    border:1px dashed #b9953a;
    border-radius:15px;
}

div[data-testid="stFileUploader"] * {
    color:#e8e7dc!important;
}

div[data-testid="stSidebar"] {
    background:#0a1712;
    border-right:1px solid rgba(91,155,123,.18);
    min-width:278px!important;
}

div[data-testid="stSidebar"] .block-container {
    padding:1.05rem .85rem 1.25rem;
}

[data-testid="stSidebarCollapseButton"],
[data-testid="collapsedControl"] {
    display:none!important;
}

section[data-testid="stSidebar"] {
    width:286px!important;
    min-width:286px!important;
    transform:none!important;
    visibility:visible!important;
}

div[data-testid="stSidebar"] hr {
    display:none!important;
}

div[data-testid="stSidebar"] .brand {
    padding:9px 10px 18px;
    margin-bottom:18px;
    border-bottom:1px solid rgba(91,155,123,.20);
}

.sidebar-section-label {
    font-size:10px!important;
    letter-spacing:2.1px!important;
    color:#c69a2c!important;
    font-weight:800!important;
    padding:15px 12px 10px!important;
}

.sidebar-nav div.stButton > button {
    background:linear-gradient(110deg,#14281f,#102119)!important;
    color:#e5eee5!important;
    border:1px solid rgba(100,145,115,.20)!important;
    border-radius:13px!important;
    text-align:left!important;
    min-height:49px!important;
    margin:4px 0!important;
    padding:0 15px!important;
    font-size:13px!important;
    font-weight:700!important;
}

.sidebar-nav div.stButton > button:hover {
    background:linear-gradient(110deg,#1c382a,#172e22)!important;
    border-color:rgba(198,154,44,.52)!important;
    color:#fff!important;
}

.sidebar-nav .sidebar-active div.stButton > button {
    background:linear-gradient(105deg,#76570f,#4f3b0d)!important;
    color:#fff9e9!important;
    border:1px solid #a98224!important;
    box-shadow:
        inset 3px 0 0 #c69a2c,
        0 7px 18px rgba(0,0,0,.25)!important;
}

.sidebar-divider {
    height:1px;
    background:linear-gradient(
        90deg,
        transparent,
        rgba(91,155,123,.34),
        transparent
    );
    margin:14px 5px 10px;
}

.sidebar-foot {
    margin-top:24px;
    padding:13px;
    border:1px solid rgba(215,173,66,.18);
    border-radius:14px;
    background:linear-gradient(
        145deg,
        rgba(184,138,24,.10),
        rgba(255,255,255,.018)
    );
}

.sidebar-foot-title {
    font-size:9px;
    letter-spacing:1.5px;
    color:#d7ad42;
    font-weight:800;
}

.sidebar-foot-copy {
    font-size:11px;
    color:#b5c1b6;
    line-height:1.55;
    margin-top:6px;
}

.stepper {
    display:flex;
    justify-content:space-between;
    border-top:2px solid #355044;
    margin:14px 0 22px;
    padding-top:9px;
    color:#b9c3b8;
    font-size:13px;
}

.stepper .active {
    color:#e4b43d;
}

.metric {
    background:linear-gradient(135deg,#20392e,#172b23);
    border:1px solid var(--line);
    border-radius:17px;
    padding:15px 17px;
    min-height:100px;
}

.metric .num {
    font-size:28px;
    font-weight:800;
    color:#e2b33c;
}

.status {
    display:inline-block;
    border:1px solid #a66f66;
    color:#e5a49a;
    border-radius:20px;
    padding:2px 9px;
    font-size:11px;
}

.status.ok {
    border-color:#548b70;
    color:#9bd2b2;
}

.progress-wrap {
    display:grid;
    grid-template-columns:repeat(4,minmax(0,1fr));
    gap:10px;
    margin:14px 0 22px;
}

.progress-step {
    padding:13px 10px;
    border:1px solid rgba(116,151,124,.22);
    border-radius:13px;
    background:#11251b;
    min-height:90px;
}

.progress-step.done {
    border-color:rgba(91,155,123,.7);
    background:linear-gradient(145deg,#183b2b,#12271d);
}

.progress-step.active {
    border-color:#bd922c;
    background:linear-gradient(145deg,#3b3219,#1c2b1d);
}

.progress-num {
    font-size:10px;
    letter-spacing:1.2px;
    font-weight:800;
    color:#c69a2c;
}

.progress-name {
    font-size:12px;
    font-weight:700;
    color:#e8eee6;
    margin-top:8px;
}

.progress-status {
    font-size:10px;
    color:#aebcaf;
    margin-top:5px;
}

.welcome-hero {
    position:relative;
    overflow:hidden;
    padding:34px 36px;
    border-radius:22px;
    margin:8px 0 22px;
    background:
        radial-gradient(
            circle at 85% 25%,
            rgba(198,154,44,.18),
            transparent 30%
        ),
        linear-gradient(
            125deg,
            #183528,
            #102219 65%,
            #0d1c15
        );
    border:1px solid rgba(198,154,44,.28);
    box-shadow:0 16px 35px rgba(0,0,0,.18);
}

.welcome-kicker {
    font-size:10px;
    letter-spacing:2.2px;
    font-weight:800;
    color:#d2aa45;
    margin-bottom:11px;
}

.welcome-title {
    font-family:'Playfair Display',serif;
    font-size:clamp(28px,4vw,42px);
    font-weight:800;
    color:#f5f1e7;
    line-height:1.15;
}

.welcome-subtitle {
    font-size:15px;
    color:#c5d1c6;
    margin-top:10px;
}

.footer {
    border-top:1px solid rgba(214,190,120,.2);
    margin:34px -2rem 0;
    padding:24px 2.1% 12px;
    background:#091611;
}

.footer-cols {
    display:grid;
    grid-template-columns:1.3fr 1fr 1.3fr 1.3fr;
    gap:28px;
    font-size:12px;
    color:#c2ccc2;
}

.footer-cols b {
    color:#f3f0e7;
    display:block;
    margin-bottom:9px;
}

.footer-cols span {
    display:block;
    line-height:1.8;
}

.small-caption {
    font-size:11px;
    color:#9aa99d;
}

@media(max-width:800px) {
    .block-container {
        padding:0 1rem 1rem;
    }

    .brandbar {
        margin-left:-1rem;
        margin-right:-1rem;
    }

    .footer {
        margin-left:-1rem;
        margin-right:-1rem;
    }

    .footer-cols {
        grid-template-columns:1fr 1fr;
    }

    h1 {
        font-size:26px!important;
    }
}

@media(max-width:700px) {
    .progress-wrap {
        grid-template-columns:repeat(2,minmax(0,1fr));
    }

    .welcome-hero {
        padding:25px 22px;
    }
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# SESSION STATE
# ============================================================

PAGES = [
    "Dashboard",
    "New analysis",
    "Check what was read",
    "AI agents",
    "Your results",
    "Explain this test",
    "Doctor preparation",
    "My reports",
    "Profile & settings",
]

DEFAULTS = {
    "page": "Dashboard",
    "lab_text": "",
    "tests": [],
    "reports": [],
    "active_report": None,
    "display_name": "Guest",
    "language": "English",
    "checked_questions": {},
    "notes": "",
    "explain_test": "",
    "reader_tests": [],
    "analysis_result": None,
    "analysis_completed": False,
    "analysis_error": None,
    "saved_report_id": None,
    "report_name": "",
    "original_file_name": None,
    "supabase_reports": [],
    "supabase_error": None,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# NAVIGATION
# ============================================================

def go(page):
    st.session_state.page = page
    st.rerun()


def logo():
    st.markdown(
        """
        <div class="brand">
            <div class="brand-mark">⌕</div>
            <div>
                Med<span style="color:#e6bd52">Lens</span>
                <em>AI</em>
                <small>Your personal lab report assistant</small>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def header(page_title):
    st.markdown('<div class="brandbar">', unsafe_allow_html=True)

    left, right = st.columns([7, 2])

    with left:
        st.markdown(
            f'<div class="page-context">{page_title}</div>',
            unsafe_allow_html=True,
        )

    with right:
        if st.button(
            "＋  New analysis",
            key="header_new",
            use_container_width=True,
        ):
            go("New analysis")

    st.markdown("</div>", unsafe_allow_html=True)


def sidebar():
    with st.sidebar:

        logo()

        st.markdown(
            '<div class="sidebar-section-label">WORKSPACE</div>',
            unsafe_allow_html=True,
        )

        primary = [
            ("Dashboard", "⌂"),
            ("New analysis", "＋"),
            ("My reports", "▤"),
            ("AI agents", "✧"),
        ]

        st.markdown(
            '<div class="sidebar-nav">',
            unsafe_allow_html=True,
        )

        for page_name, icon in primary:

            active = st.session_state.page == page_name

            st.markdown(
                '<div class="sidebar-active">'
                if active
                else "<div>",
                unsafe_allow_html=True,
            )

            if st.button(
                f"{icon}   {page_name}",
                key=f"nav_{page_name}",
                use_container_width=True,
                type="primary" if active else "secondary",
            ):
                go(page_name)

            st.markdown("</div>", unsafe_allow_html=True)

        has_report_data = bool(
            st.session_state.tests
            or st.session_state.analysis_result
        )

        if has_report_data:

            st.markdown(
                """
                <div class="sidebar-divider"></div>
                <div class="sidebar-section-label">
                    REPORT TOOLS
                </div>
                """,
                unsafe_allow_html=True,
            )

            contextual = [
                ("Check what was read", "▧"),
                ("Your results", "◈"),
                ("Explain this test", "◎"),
                ("Doctor preparation", "♡"),
            ]

            for page_name, icon in contextual:

                active = st.session_state.page == page_name

                st.markdown(
                    '<div class="sidebar-active">'
                    if active
                    else "<div>",
                    unsafe_allow_html=True,
                )

                if st.button(
                    f"{icon}   {page_name}",
                    key=f"nav_{page_name}",
                    use_container_width=True,
                    type="primary" if active else "secondary",
                ):
                    go(page_name)

                st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            """
            <div class="sidebar-divider"></div>
            <div class="sidebar-section-label">ACCOUNT</div>
            """,
            unsafe_allow_html=True,
        )

        active = st.session_state.page == "Profile & settings"

        st.markdown(
            '<div class="sidebar-active">'
            if active
            else "<div>",
            unsafe_allow_html=True,
        )

        if st.button(
            "⚙   Profile & settings",
            key="nav_profile",
            use_container_width=True,
            type="primary" if active else "secondary",
        ):
            go("Profile & settings")

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            """
            <div class="sidebar-foot">
                <div class="sidebar-foot-title">
                    MEDLENS AI · PRIVATE WORKSPACE
                </div>

                <div class="sidebar-foot-copy">
                    Your reports and helpful tools,
                    together in one calm space.
                </div>

                <div style="
                    font-size:10px;
                    color:#87988b;
                    margin-top:8px;
                ">
                    Education only · Not a diagnosis
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def footer():
    st.markdown(
        """
        <div class="footer">

            <div class="footer-cols">

                <div>
                    <b>⌕ &nbsp; MedLens <span class="gold">AI</span></b>
                    <span>
                        Helping you walk into your doctor's visit prepared.
                    </span>
                </div>

                <div>
                    <b>Explore</b>
                    <span>Dashboard</span>
                    <span>New analysis</span>
                    <span>My reports</span>
                </div>

                <div>
                    <b>Help and privacy</b>
                    <span>How the agents work</span>
                    <span>Privacy and settings</span>
                </div>

                <div>
                    <b>Safety first</b>
                    <span>
                        Education only. No diagnosis or medicine advice.
                        Discuss every result with a qualified healthcare professional.
                    </span>
                </div>

            </div>

            <div class="big-brand">
                Med<span style="color:rgba(196,145,16,.24)">Lens</span>
            </div>

            <hr>

            <div class="small-caption">
                © 2026 MedLens AI. Prototype for demonstration.
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# HELPERS
# ============================================================

def stepper(active):
    labels = [
        "1. Paste",
        "2. Check",
        "3. Analyze",
        "4. Results",
    ]

    html = '<div class="stepper">'

    for i, label in enumerate(labels, 1):
        active_class = "active" if i <= active else ""
        html += (
            f'<span class="{active_class}">{label}</span>'
        )

    html += "</div>"

    st.markdown(html, unsafe_allow_html=True)


def analysis_progress(active_step):

    labels = [
        "Add report",
        "Review data",
        "Analyze",
        "Results",
    ]

    html = '<div class="progress-wrap">'

    for index, label in enumerate(labels, 1):

        if index < active_step:
            state = "done"
            status = "✓ Completed"

        elif index == active_step:
            state = "active"
            status = "● Current step"

        else:
            state = ""
            status = "○ Upcoming"

        html += f"""
        <div class="progress-step {state}">
            <div class="progress-num">STEP {index}</div>
            <div class="progress-name">{label}</div>
            <div class="progress-status">{status}</div>
        </div>
        """

    html += "</div>"

    st.markdown(html, unsafe_allow_html=True)


def extract_pdf_text(file_bytes):
    reader = PdfReader(BytesIO(file_bytes))

    pages = [
        page.extract_text() or ""
        for page in reader.pages
    ]

    return "\n".join(pages).strip()


def _first(data, *keys, default=None):

    if not isinstance(data, dict):
        return default

    for key in keys:

        value = data.get(key)

        if value is not None and value != "":
            return value

    return default


def _range_text(test):

    value = _first(
        test,
        "reference_range",
        "Reference Range",
        "range",
        "Range",
    )

    if value is not None:
        return str(value)

    low = _first(test, "Low", "low")
    high = _first(test, "High", "high")

    if low is not None and high is not None:
        return f"{low} - {high}"

    return "Not provided"


def _to_ui_test(test):

    if not isinstance(test, dict):

        return {
            "Test": str(test),
            "Value": "",
            "Unit": "",
            "Reference Range": "Not provided",
            "Reported Flag": None,
            "Status": "Unknown",
        }

    name = _first(
        test,
        "test_name",
        "Test",
        "name",
        "test",
        default="Unnamed test",
    )

    return {
        "Test": str(name),
        "Value": _first(
            test,
            "value",
            "Value",
            default="",
        ),
        "Unit": str(
            _first(
                test,
                "unit",
                "Unit",
                default="",
            )
            or ""
        ),
        "Reference Range": _range_text(test),
        "Reported Flag": _first(
            test,
            "reported_flag",
            "Reported Flag",
            "flag",
        ),
        "Status": str(
            _first(
                test,
                "status",
                "Status",
                default="Unknown",
            )
            or "Unknown"
        ),
    }


def _to_agent_test(test):

    return {
        "test_name": str(
            _first(
                test,
                "Test",
                "test_name",
                default="Unnamed test",
            )
        ),
        "value": _first(
            test,
            "Value",
            "value",
        ),
        "unit": _first(
            test,
            "Unit",
            "unit",
            default="",
        ),
        "reference_range": _first(
            test,
            "Reference Range",
            "reference_range",
            default=None,
        ),
        "reported_flag": _first(
            test,
            "Reported Flag",
            "reported_flag",
            default=None,
        ),
    }


def _status(test):

    value = str(
        _first(
            test,
            "Status",
            "status",
            default="Unknown",
        )
    ).strip().title()

    if value in {
        "Low",
        "High",
        "Normal",
        "Unknown",
    }:
        return value

    return "Unknown"


def _explanation_items(explanations):

    if isinstance(explanations, list):
        return explanations

    if isinstance(explanations, dict):

        if isinstance(
            explanations.get("explanations"),
            list,
        ):
            return explanations["explanations"]

        if any(
            key in explanations
            for key in (
                "test_name",
                "Test",
                "explanation",
            )
        ):
            return [explanations]

        return [
            {
                "test_name": str(key),
                "explanation": value,
            }
            for key, value in explanations.items()
        ]

    if isinstance(explanations, str):

        return [
            {
                "test_name": "General explanation",
                "explanation": explanations,
            }
        ]

    return []


def _find_explanation(test_name):

    if not st.session_state.analysis_result:
        return None

    items = _explanation_items(
        st.session_state.analysis_result.get(
            "explanations",
            [],
        )
    )

    for item in items:

        if isinstance(item, dict):

            name = _first(
                item,
                "test_name",
                "Test",
                "name",
                default="",
            )

            if (
                str(name).strip().lower()
                == str(test_name).strip().lower()
            ):
                return item

    return items[0] if len(items) == 1 else None


def current_tests():
    return st.session_state.tests or []


def status_html(status):

    safe = str(status)

    css = "ok" if safe == "Normal" else ""

    return (
        f'<span class="status {css}">'
        f"{safe}"
        f"</span>"
    )


# ============================================================
# SUPABASE SAVE
# ============================================================

def _save_completed_report():

    if st.session_state.saved_report_id:
        return st.session_state.saved_report_id

    result = st.session_state.analysis_result

    if not result or not result.get("success"):
        raise ValueError(
            "Complete the analysis before saving the report."
        )

    report_row = save_report(
        report_name=(
            st.session_state.report_name
            or
            f"Lab report "
            f"{datetime.now().strftime('%d %b %Y %H:%M')}"
        ),
        report_text=st.session_state.lab_text,
        original_file_name=st.session_state.original_file_name,
    )

    report_id = report_row["id"]

    tests_for_db = []

    for test in result.get("tests", []):

        normalized = _to_agent_test(test)

        normalized["status"] = _status(
            _to_ui_test(test)
        )

        tests_for_db.append(normalized)

    if tests_for_db:
        save_test_results(
            report_id,
            tests_for_db,
        )

    explanation_items = _explanation_items(
        result.get("explanations", [])
    )

    normalized_explanations = []

    for item in explanation_items:

        if isinstance(item, dict):

            normalized_explanations.append(
                {
                    "test_name": str(
                        _first(
                            item,
                            "test_name",
                            "Test",
                            "name",
                            default="General explanation",
                        )
                    ),
                    "explanation": str(
                        _first(
                            item,
                            "explanation",
                            "text",
                            "summary",
                            default=json.dumps(
                                item,
                                ensure_ascii=False,
                            ),
                        )
                    ),
                }
            )

        else:

            normalized_explanations.append(
                {
                    "test_name": "General explanation",
                    "explanation": str(item),
                }
            )

    if normalized_explanations:

        save_explanation(
            report_id,
            st.session_state.language,
            normalized_explanations,
        )

    doctor = result.get(
        "doctor_preparation"
    ) or {}

    if isinstance(doctor, dict):

        save_doctor_prep(
            report_id,
            {
                "questions": doctor.get(
                    "questions",
                    [],
                ),
                "summary": doctor.get(
                    "summary",
                    "",
                ),
            },
        )

    st.session_state.saved_report_id = report_id
    st.session_state.active_report = report_row

    return report_id


def _load_saved_report(report_id):

    details = get_report_details(report_id)

    report = details.get("report") or {}

    db_tests = details.get("tests") or []

    st.session_state.lab_text = (
        report.get("report_text", "")
    )

    st.session_state.tests = [
        _to_ui_test(test)
        for test in db_tests
    ]

    st.session_state.saved_report_id = report_id

    st.session_state.active_report = report

    explanations = (
        details.get("explanations")
        or []
    )

    doctor_rows = (
        details.get("doctor_prep")
        or []
    )

    doctor = (
        doctor_rows[0]
        if doctor_rows
        else {}
    )

    st.session_state.analysis_result = {
        "success": True,
        "language": st.session_state.language,
        "total_tests": len(db_tests),
        "tests": db_tests,
        "explanations": explanations,
        "doctor_preparation": doctor,
        "message": "Retrieved from Supabase",
    }

    st.session_state.analysis_completed = True


# ============================================================
# PDF
# ============================================================

def make_pdf():

    try:

        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            Table,
            TableStyle,
        )
        from reportlab.lib import colors
        from reportlab.lib.styles import (
            getSampleStyleSheet,
            ParagraphStyle,
        )

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40,
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "MedLensTitle",
            parent=styles["Title"],
            fontSize=20,
            leading=24,
            spaceAfter=15,
        )

        heading_style = ParagraphStyle(
            "MedLensHeading",
            parent=styles["Heading2"],
            fontSize=13,
            leading=17,
            spaceBefore=12,
            spaceAfter=8,
        )

        body_style = ParagraphStyle(
            "MedLensBody",
            parent=styles["BodyText"],
            fontSize=9,
            leading=13,
            spaceAfter=6,
        )

        story = []

        story.append(
            Paragraph(
                "MedLens AI - Doctor Preparation Report",
                title_style,
            )
        )

        story.append(
            Paragraph(
                "Educational summary only. "
                "Discuss all results with a qualified "
                "healthcare professional.",
                body_style,
            )
        )

        story.append(Spacer(1, 10))

        story.append(
            Paragraph(
                "Observed Report Values",
                heading_style,
            )
        )

        table_data = [
            [
                "Test",
                "Value",
                "Unit",
                "Reference Range",
                "Status",
            ]
        ]

        for test in current_tests():

            table_data.append(
                [
                    str(test.get("Test", "")),
                    str(test.get("Value", "")),
                    str(test.get("Unit", "")),
                    str(_range_text(test)),
                    str(_status(test)),
                ]
            )

        table = Table(
            table_data,
            repeatRows=1,
            colWidths=[
                100,
                70,
                65,
                120,
                65,
            ],
        )

        table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#1b3429"),
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        colors.white,
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, 0),
                        "Helvetica-Bold",
                    ),
                    (
                        "FONTNAME",
                        (0, 1),
                        (-1, -1),
                        "Helvetica",
                    ),
                    (
                        "FONTSIZE",
                        (0, 0),
                        (-1, -1),
                        8,
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.4,
                        colors.grey,
                    ),
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "TOP",
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                ]
            )
        )

        story.append(table)

        story.append(Spacer(1, 15))

        story.append(
            Paragraph(
                "Questions to Ask",
                heading_style,
            )
        )

        if questions:

            for question in questions:

                checked = (
                    "✓"
                    if st.session_state.checked_questions.get(
                        str(question),
                        False,
                    )
                    else "□"
                )

                story.append(
                    Paragraph(
                        f"{checked} {str(question)}",
                        body_style,
                    )
                )

        else:

            story.append(
                Paragraph(
                    "No questions were generated.",
                    body_style,
                )
            )

        story.append(
            Paragraph(
                "Appointment Notes",
                heading_style,
            )
        )

        notes = st.session_state.notes.strip()

        if notes:

            for line in notes.splitlines():

                story.append(
                    Paragraph(
                        line,
                        body_style,
                    )
                )

        else:

            story.append(
                Paragraph(
                    "No appointment notes added.",
                    body_style,
                )
            )

        story.append(Spacer(1, 15))

        story.append(
            Paragraph(
                "MedLens AI is an educational tool "
                "and does not provide a medical diagnosis.",
                body_style,
            )
        )

        document.build(story)

        buffer.seek(0)

        return buffer

    except Exception as error:

        st.error(
            f"Could not generate PDF: {error}"
        )

        return None


# ============================================================
# EMPTY WORKSPACE
# ============================================================

def empty_workspace(
    title,
    description,
    button_label="＋ Add a lab report",
):

    st.markdown(
        f"""
        <div class="card"
             style="
                text-align:center;
                padding:42px 24px;
                margin:22px 0
             ">

            <div style="
                font-size:38px;
                color:#d7ad42;
                margin-bottom:8px
            ">
                ✧
            </div>

            <h3 style="margin:8px 0 10px">
                {title}
            </h3>

            <p style="
                max-width:560px;
                margin:0 auto;
                color:#b8c5bb;
                line-height:1.7
            ">
                {description}
            </p>

        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button(
        button_label,
        type="primary",
        use_container_width=True,
    ):
        go("New analysis")


# ============================================================
# PAGE ROUTING
# ============================================================

page = st.session_state.page

titles = {
    "Dashboard": "Dashboard with results",
    "New analysis": "Add your lab report",
    "Check what was read": "Check what was read",
    "AI agents": "AI agents at work",
    "Your results": "Your results",
    "Explain this test": "Explain this test",
    "Doctor preparation": "Doctor preparation",
    "My reports": "My reports",
    "Profile & settings": "Profile and settings",
}

header(
    titles.get(
        page,
        page,
    )
)

sidebar()


# ============================================================
# DASHBOARD
# ============================================================

if page == "Dashboard":

    st.markdown(
        """
        <section class="welcome-hero">

            <div class="welcome-kicker">
                MEDLENS AI · PERSONAL HEALTH WORKSPACE
            </div>

            <div class="welcome-title">
                Welcome Back!
            </div>

            <div class="welcome-subtitle">
                Your health insights, all in one place.
            </div>

        </section>
        """,
        unsafe_allow_html=True,
    )

    tests = current_tests()

    if not tests:

        st.markdown(
            """
            <div class="card"
                 style="
                    text-align:center;
                    padding:36px 24px;
                    margin-top:14px
                 ">

                <div style="
                    font-size:34px;
                    color:#c69a2c;
                    margin-bottom:10px
                ">
                    ＋
                </div>

                <h3>
                    No reports added
                </h3>

                <p style="
                    max-width:520px;
                    margin:0 auto;
                    color:#c1cec3;
                    line-height:1.75
                ">
                    Upload a lab report to unlock your
                    extracted values, explanations and
                    report tools.
                </p>

            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button(
            "＋  Add lab report",
            type="primary",
            use_container_width=True,
        ):
            go("New analysis")

    else:

        total = len(tests)

        normal = sum(
            _status(t) == "Normal"
            for t in tests
        )

        discuss = sum(
            _status(t) in ("Low", "High")
            for t in tests
        )

        cols = st.columns(4)

        metrics = [
            (
                "▤",
                "1"
                if st.session_state.saved_report_id
                else "0",
                "Reports",
            ),
            (
                "▦",
                str(total),
                "Tests in latest",
            ),
            (
                "✓",
                str(normal),
                "Within range",
            ),
            (
                "▱",
                str(discuss),
                "Outside range",
            ),
        ]

        for col, metric in zip(
            cols,
            metrics,
        ):

            icon, number, label = metric

            with col:

                st.markdown(
                    f"""
                    <div class="metric">

                        <div class="muted">
                            {icon}
                        </div>

                        <div class="num">
                            {number}
                        </div>

                        <div>
                            {label}
                        </div>

                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown(
            f"""
            <div class="card tight">

                <b>
                    Latest report at a glance
                </b>

                <div class="muted">
                    {normal} of {total}
                    tests within supplied range.
                    Unknown ranges are not treated
                    as normal.
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

        # ====================================================
        # LATEST GLANCE
        # ====================================================

        st.markdown(
            "### Latest Glance"
        )

        glance_cols = st.columns(
            min(4, max(1, len(tests)))
        )

        for index, test in enumerate(tests):

            with glance_cols[
                index % len(glance_cols)
            ]:

                status = _status(test)

                st.markdown(
                    f"""
                    <div class="card"
                         style="
                            min-height:185px;
                            overflow:hidden;
                         ">

                        <div style="
                            color:#c69a2c;
                            font-size:11px;
                            font-weight:800;
                            letter-spacing:.8px;
                        ">
                            LAB TEST
                        </div>

                        <div style="
                            color:#f5f1e7;
                            font-size:17px;
                            font-weight:800;
                            margin-top:7px;
                            word-break:break-word;
                        ">
                            {test.get("Test", "Unnamed test")}
                        </div>

                        <div style="
                            color:#e2b33c;
                            font-size:27px;
                            font-weight:800;
                            margin-top:10px;
                            word-break:break-word;
                        ">
                            {test.get("Value", "")}
                            <span style="
                                font-size:13px;
                                color:#c1cec3;
                            ">
                                {test.get("Unit", "")}
                            </span>
                        </div>

                        <div style="
                            color:#aebcaf;
                            font-size:11px;
                            margin-top:7px;
                            line-height:1.5;
                        ">
                            Reference:
                            {_range_text(test)}
                        </div>

                        <div style="margin-top:9px;">
                            {status_html(status)}
                        </div>

                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("## Your AI team")

        agent_cards = [
            (
                "▣",
                "Reader",
                "Extracts test names, values and ranges",
            ),
            (
                "▱",
                "Explainer",
                "Explains results in simple language",
            ),
            (
                "⚑",
                "Risk Flagger",
                "Compares values with supplied ranges",
            ),
            (
                "♧",
                "Doctor-Prep",
                "Creates questions and a summary",
            ),
        ]

        cols = st.columns(4)

        for col, card in zip(
            cols,
            agent_cards,
        ):

            icon, name, description = card

            with col:

                st.markdown(
                    f"""
                    <div class="card tight">

                        <div class="gold">
                            {icon}
                        </div>

                        <b>
                            {name}
                        </b>

                        <p class="muted">
                            {description}
                        </p>

                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("## Recent reports")

        if st.session_state.saved_report_id:

            st.markdown(
                f"""
                <div class="card tight">

                    <b>
                        {
                            st.session_state.report_name
                            or "Latest report"
                        }
                    </b>

                    <span class="muted">
                        · Saved in Supabase
                    </span>

                </div>
                """,
                unsafe_allow_html=True,
            )

        else:

            st.markdown(
                """
                <div class="card tight">
                    Your completed report will appear
                    here after analysis.
                </div>
                """,
                unsafe_allow_html=True,
            )

        a, b, c = st.columns(3)

        with a:

            if st.button("All reports"):
                go("My reports")

        with b:

            if st.button("Doctor preparation"):
                go("Doctor preparation")

        with c:

            if st.button("Watch agents"):
                go("AI agents")


# ============================================================
# NEW ANALYSIS
# ============================================================

elif page == "New analysis":

    analysis_progress(1)

    st.title("New analysis")

    st.markdown(
        """
        Add your lab report to begin.
        The Reader Agent will extract values
        so you can review them before analysis.
        """
    )

    st.markdown(
        """
        <div class="card"
             style="
                border:1px dashed rgba(198,154,44,.62);
                text-align:center;
                padding:22px
             ">

            <b>
                Upload a PDF or TXT report,
                or paste the report text below.
            </b>

            <div class="muted">
                Text-based PDFs are supported.
                Scanned PDFs may need OCR.
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded = st.file_uploader(
        "Choose a PDF or TXT file",
        type=["pdf", "txt"],
        label_visibility="collapsed",
    )

    if uploaded:

        try:

            raw_bytes = uploaded.getvalue()

            if uploaded.name.lower().endswith(".pdf"):

                extracted = extract_pdf_text(
                    raw_bytes
                )

            else:

                extracted = raw_bytes.decode(
                    "utf-8-sig"
                )

            if extracted.strip():

                st.session_state.lab_text = extracted
                st.session_state.original_file_name = (
                    uploaded.name
                )

                st.success(
                    "Report text loaded."
                )

            else:

                st.warning(
                    "No selectable text was found. "
                    "This may be a scanned PDF."
                )

        except Exception as error:

            st.error(
                f"Could not read this file: {error}"
            )

    st.write(
        "Or paste report text below"
    )

    st.session_state.lab_text = st.text_area(
        "Lab report text",
        value=st.session_state.lab_text,
        height=205,
        label_visibility="collapsed",
    )

    st.session_state.report_name = st.text_input(
        "Report name",
        value=st.session_state.report_name,
        placeholder="e.g. Complete blood count",
    )

    st.caption(
        "Privacy: use synthetic or de-identified reports."
    )

    back, continue_col = st.columns([1, 2])

    with back:

        if st.button(
            "← Back to dashboard",
            use_container_width=True,
        ):
            go("Dashboard")

    with continue_col:

        if st.button(
            "Continue · Review extracted data",
            type="primary",
            use_container_width=True,
        ):

            if not st.session_state.lab_text.strip():

                st.error(
                    "Please upload a report "
                    "or paste report text first."
                )

            else:

                try:

                    with st.spinner(
                        "Reader Agent is extracting "
                        "test names, values and ranges..."
                    ):

                        reader_result = read_report(
                            st.session_state.lab_text
                        )

                    if (
                        not isinstance(
                            reader_result,
                            dict,
                        )
                        or not reader_result.get(
                            "success",
                            True,
                        )
                    ):

                        raise ValueError(
                            _first(
                                reader_result,
                                "message",
                                "error",
                                default=(
                                    "Reader Agent "
                                    "could not process "
                                    "this report."
                                ),
                            )
                        )

                    extracted_tests = (
                        reader_result.get(
                            "tests",
                            [],
                        )
                    )

                    if not extracted_tests:

                        raise ValueError(
                            "Reader Agent did not find "
                            "any laboratory tests."
                        )

                    st.session_state.reader_tests = (
                        extracted_tests
                    )

                    st.session_state.tests = [
                        _to_ui_test(test)
                        for test in extracted_tests
                    ]

                    st.session_state.analysis_result = None
                    st.session_state.analysis_completed = False
                    st.session_state.analysis_error = None
                    st.session_state.saved_report_id = None
                    st.session_state.active_report = None

                    go("Check what was read")

                except Exception as error:

                    st.error(
                        f"Reader Agent error: {error}"
                    )


# ============================================================
# CHECK WHAT WAS READ
# ============================================================

elif page == "Check what was read":

    analysis_progress(2)

    if not st.session_state.tests:

        st.title("Check what was read")

        empty_workspace(
            "Nothing to review yet",
            "Upload or paste your report first.",
        )

        st.stop()

    st.title("Check what was read")

    with st.expander(
        "View original report text"
    ):

        st.code(
            st.session_state.lab_text,
            language=None,
        )

    st.markdown(
        """
        <div class="card">
        <b>
            Review extracted values.
            Correct any reading before analysis.
        </b>
        """,
        unsafe_allow_html=True,
    )

    edited = st.data_editor(
        st.session_state.tests,
        use_container_width=True,
        hide_index=True,
        disabled=["Status"],
        column_config={
            "Test": st.column_config.TextColumn(
                "Test name",
                required=True,
            ),
            "Value": st.column_config.TextColumn(
                "Value"
            ),
            "Unit": st.column_config.TextColumn(
                "Unit"
            ),
            "Reference Range": st.column_config.TextColumn(
                "Reference range"
            ),
            "Reported Flag": st.column_config.TextColumn(
                "Flag printed by lab"
            ),
            "Status": st.column_config.TextColumn(
                "Status"
            ),
        },
        key="lab_editor",
    )

    st.session_state.tests = (
        edited.to_dict("records")
        if hasattr(edited, "to_dict")
        else edited
    )

    st.markdown(
        "</div>",
        unsafe_allow_html=True,
    )

    back, continue_col = st.columns([1, 2])

    with back:

        if st.button(
            "← Back",
            use_container_width=True,
        ):
            go("New analysis")

    with continue_col:

        if st.button(
            "Continue · Analyze report",
            type="primary",
            use_container_width=True,
        ):

            valid = [
                test
                for test in st.session_state.tests
                if str(
                    test.get(
                        "Test",
                        "",
                    )
                ).strip()
            ]

            if not valid:

                st.error(
                    "Keep at least one test with a name."
                )

            else:

                st.session_state.tests = valid
                st.session_state.analysis_result = None
                st.session_state.analysis_completed = False
                st.session_state.analysis_error = None

                go("AI agents")


# ============================================================
# AI AGENTS
# ============================================================

elif page == "AI agents":

    analysis_progress(3)

    if (
        not st.session_state.lab_text.strip()
        or not st.session_state.tests
    ):

        st.title("Your agent team")

        empty_workspace(
            "Your AI workspace is waiting",
            "Upload a report and review the Reader Agent extraction first.",
        )

        st.stop()

    st.title("Your agent team")

    st.write(
        "The agents run on your reviewed report. "
        "Results are shown after the pipeline returns successfully."
    )

    agent_specs = [
        (
            "▣",
            "Reader",
            "Extracts test names, values and ranges",
        ),
        (
            "▱",
            "Explainer",
            "Explains the test results",
        ),
        (
            "⚑",
            "Risk Flagger",
            "Checks supplied reference ranges",
        ),
        (
            "♧",
            "Doctor-Prep",
            "Prepares questions and a summary",
        ),
    ]

    if not st.session_state.analysis_completed:

        cols = st.columns(4)

        for col, spec in zip(
            cols,
            agent_specs,
        ):

            icon, name, description = spec

            with col:

                st.markdown(
                    f"""
                    <div class="card"
                         style="min-height:165px">

                        <div class="gold">
                            {icon}
                        </div>

                        <b>{name}</b>

                        <p class="muted">
                            {description}
                        </p>

                        <small>
                            Waiting to run
                        </small>

                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        if st.button(
            "Run all agents",
            type="primary",
            use_container_width=True,
        ):

            try:

                with st.status(
                    "Running MedLens AI pipeline...",
                    expanded=True,
                ) as status_box:

                    st.write(
                        "Reader Agent: checking report extraction."
                    )

                    st.write(
                        "Explainer Agent: preparing explanation."
                    )

                    st.write(
                        "Risk Flagger: checking supplied ranges."
                    )

                    st.write(
                        "Doctor-Prep: preparing questions."
                    )

                    language = (
                        st.session_state.language
                    )

                    result = run_medlens_pipeline(
                        st.session_state.lab_text,
                        language=language,
                    )

                    if (
                        not isinstance(
                            result,
                            dict,
                        )
                        or not result.get(
                            "success"
                        )
                    ):

                        raise ValueError(
                            "The pipeline did not return "
                            "a successful result."
                        )

                    if not result.get("tests"):

                        raise ValueError(
                            "The pipeline completed "
                            "without test results."
                        )

                    st.session_state.analysis_result = result

                    st.session_state.tests = [
                        _to_ui_test(test)
                        for test in result.get(
                            "tests",
                            [],
                        )
                    ]

                    st.session_state.analysis_completed = True
                    st.session_state.analysis_error = None

                    status_box.update(
                        label=(
                            "All agents completed successfully"
                        ),
                        state="complete",
                        expanded=False,
                    )

                # ==========================================
                # AUTOMATIC SUPABASE SAVE
                # ==========================================

                try:

                    _save_completed_report()

                except Exception as save_error:

                    st.session_state.analysis_error = (
                        "Analysis completed, but "
                        f"Supabase saving failed: {save_error}"
                    )

                    st.warning(
                        st.session_state.analysis_error
                    )

                st.rerun()

            except Exception as error:

                st.session_state.analysis_error = str(
                    error
                )

                st.error(
                    f"Pipeline failed: {error}"
                )

    else:

        cols = st.columns(4)

        for col, spec in zip(
            cols,
            agent_specs,
        ):

            icon, name, description = spec

            with col:

                st.markdown(
                    f"""
                    <div class="card"
                         style="min-height:165px">

                        <div class="gold">
                            {icon}
                        </div>

                        <b>{name}</b>

                        <p class="muted">
                            {description}
                        </p>

                        <small>
                            ✓ Completed
                        </small>

                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown(
            """
            <div class="card">

                <b>
                    Processing overview
                </b>

                <p class="muted">
                    The pipeline returned results
                    for all required agents.
                </p>

            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.analysis_error:

            st.warning(
                st.session_state.analysis_error
            )

        if st.button(
            "View results",
            type="primary",
            use_container_width=True,
        ):
            go("Your results")

    if st.button(
        "Start a new analysis"
    ):

        st.session_state.lab_text = ""
        st.session_state.tests = []
        st.session_state.reader_tests = []
        st.session_state.analysis_result = None
        st.session_state.analysis_completed = False
        st.session_state.analysis_error = None
        st.session_state.saved_report_id = None
        st.session_state.report_name = ""
        st.session_state.original_file_name = None

        go("New analysis")


# ============================================================
# RESULTS
# ============================================================

elif page == "Your results":

    analysis_progress(4)

    if (
        not st.session_state.analysis_completed
        and not st.session_state.tests
    ):

        st.title("Your results")

        empty_workspace(
            "No results to display",
            "Your results will appear after you run the AI agents.",
        )

        st.stop()

    st.title("Your results")

    tests = current_tests()

    cols = st.columns(
        min(4, max(1, len(tests)))
    )

    for index, test in enumerate(tests):

        with cols[index % len(cols)]:

            status = _status(test)

            st.markdown(
                f"""
                <div class="card"
                     style="
                        min-height:175px;
                        overflow:hidden;
                     ">

                    <div style="
                        font-weight:800;
                        font-size:16px;
                        word-break:break-word;
                    ">
                        {test.get("Test", "")}
                    </div>

                    <div style="
                        font-size:27px;
                        color:#e2b33c;
                        font-weight:800;
                        margin-top:10px;
                        word-break:break-word;
                    ">
                        {test.get("Value", "")}
                        <span style="
                            font-size:13px;
                            color:#c1cec3;
                        ">
                            {test.get("Unit", "")}
                        </span>
                    </div>

                    <div class="muted">
                        Lab range:
                        {_range_text(test)}
                    </div>

                    <div style="margin-top:9px">
                        {status_html(status)}
                    </div>

                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.button(
                "Explain this",
                key=f"explain_{index}",
                use_container_width=True,
            ):

                st.session_state.explain_test = (
                    test["Test"]
                )

                go("Explain this test")

    a, b = st.columns(2)

    with a:

        if st.button(
            "Prepare for doctor",
            type="primary",
            use_container_width=True,
        ):
            go("Doctor preparation")

    with b:

        if st.button(
            "Open saved report",
            use_container_width=True,
        ):
            go("My reports")


# ============================================================
# EXPLAIN THIS TEST
# ============================================================

elif page == "Explain this test":

    if not current_tests():

        st.title("Explain this test")

        empty_workspace(
            "No test selected",
            "Add a lab report and run the agents first.",
        )

        st.stop()

    names = [
        test["Test"]
        for test in current_tests()
    ]

    if (
        st.session_state.explain_test
        not in names
    ):

        st.session_state.explain_test = names[0]

    selected = st.selectbox(
        "Choose a test",
        names,
        index=names.index(
            st.session_state.explain_test
        ),
    )

    st.session_state.explain_test = selected

    row = next(
        (
            test
            for test in current_tests()
            if test["Test"] == selected
        ),
        None,
    )

    st.markdown(
        """
        <div class="notice">
            This explanation is generated from
            the report analysis. It is educational
            and is not a diagnosis.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.title(selected)

    c1, c2, c3 = st.columns(
        [1, 1, 2]
    )

    with c1:

        if st.button("English"):

            st.session_state.language = "English"

            # Re-run explanation pipeline
            if st.session_state.lab_text:

                try:

                    with st.spinner(
                        "Generating English explanation..."
                    ):

                        result = run_medlens_pipeline(
                            st.session_state.lab_text,
                            language="English",
                        )

                    if (
                        isinstance(result, dict)
                        and result.get("success")
                    ):

                        st.session_state.analysis_result = result

                        st.session_state.tests = [
                            _to_ui_test(test)
                            for test in result.get(
                                "tests",
                                [],
                            )
                        ]

                        st.session_state.language = "English"

                        st.success(
                            "English explanation updated."
                        )

                        st.rerun()

                except Exception as error:

                    st.error(
                        f"Could not update explanation: {error}"
                    )

    with c2:

        if st.button("اردو"):

            st.session_state.language = "Urdu"

            if st.session_state.lab_text:

                try:

                    with st.spinner(
                        "Urdu explanation generate ho rahi hai..."
                    ):

                        result = run_medlens_pipeline(
                            st.session_state.lab_text,
                            language="Urdu",
                        )

                    if (
                        isinstance(result, dict)
                        and result.get("success")
                    ):

                        st.session_state.analysis_result = result

                        st.session_state.tests = [
                            _to_ui_test(test)
                            for test in result.get(
                                "tests",
                                [],
                            )
                        ]

                        st.session_state.language = "Urdu"

                        st.success(
                            "Urdu explanation updated."
                        )

                        st.rerun()

                except Exception as error:

                    st.error(
                        f"Explanation update failed: {error}"
                    )

    with c3:

        if row:

            st.markdown(
                status_html(
                    _status(row)
                ),
                unsafe_allow_html=True,
            )

    explanation = _find_explanation(
        selected
    )

    st.markdown(
        '<div class="card">',
        unsafe_allow_html=True,
    )

    if explanation:

        if isinstance(
            explanation,
            dict,
        ):

            displayed = False

            fields = [
                (
                    "explanation",
                    "Explanation",
                ),
                (
                    "why_it_matters",
                    "Why it matters",
                ),
                (
                    "what_it_means",
                    "What it may mean",
                ),
                (
                    "limitations",
                    "Important limits",
                ),
            ]

            for key, label in fields:

                value = explanation.get(
                    key
                )

                if value:

                    displayed = True

                    st.markdown(
                        f"**{label}**"
                    )

                    st.write(value)

            if not displayed:

                st.write(
                    explanation
                )

        else:

            st.write(
                explanation
            )

    else:

        st.warning(
            "No explanation was returned for this test."
        )

    st.markdown(
        "</div>",
        unsafe_allow_html=True,
    )

    if st.button(
        "Back to results"
    ):
        go("Your results")


# ============================================================
# DOCTOR PREPARATION
# ============================================================

elif page == "Doctor preparation":

    if not current_tests():

        st.title("Doctor preparation")

        empty_workspace(
            "Doctor preparation is empty",
            "Run an analysis first.",
        )

        st.stop()

    st.markdown(
        """
        <div class="notice">
            Take this page with you and discuss
            every result with a qualified healthcare
            professional.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.title("Doctor preparation")

    doctor = (
        st.session_state.analysis_result or {}
    ).get(
        "doctor_preparation",
        {},
    )

    if isinstance(doctor, dict):

        summary = doctor.get(
            "summary",
            "",
        )

        questions = doctor.get(
            "questions",
            [],
        )

    else:

        summary = ""
        questions = []

    if summary:

        st.markdown(
            """
            <div class="card">
                <b>Appointment summary</b>
            """,
            unsafe_allow_html=True,
        )

        st.write(summary)

        st.markdown(
            "</div>",
            unsafe_allow_html=True,
        )

    if not isinstance(
        questions,
        list,
    ):
        questions = []

    if questions:

        st.markdown(
            """
            <div class="card">
                <b>Questions to ask</b>
            """,
            unsafe_allow_html=True,
        )

        for index, question in enumerate(
            questions
        ):

            question_text = str(
                question
            )

            st.session_state.checked_questions[
                question_text
            ] = st.checkbox(
                question_text,
                value=st.session_state.checked_questions.get(
                    question_text,
                    False,
                ),
                key=f"doctor_question_{index}",
            )

        st.markdown(
            "</div>",
            unsafe_allow_html=True,
        )

    else:

        st.info(
            "The Doctor-Prep agent did not return questions."
        )

    st.markdown(
        """
        <div class="card">
            <b>Observed report values</b>
        """,
        unsafe_allow_html=True,
    )

    for test in current_tests():

        st.write(
            f"• {test['Test']}: "
            f"{test['Value']} "
            f"{test['Unit']} "
            f"(lab range: "
            f"{_range_text(test)}) — "
            f"{_status(test)}"
        )

    st.markdown(
        "</div>",
        unsafe_allow_html=True,
    )

    st.write(
        "Your appointment notes"
    )

    st.session_state.notes = st.text_area(
        "Appointment notes",
        value=st.session_state.notes,
        height=110,
        label_visibility="collapsed",
    )

    # ========================================================
    # PDF ONLY
    # ========================================================

    st.markdown(
        "### Export report"
    )

    st.caption(
        "Download a PDF copy of the doctor preparation report."
    )

    pdf = make_pdf()

    if pdf:

        st.download_button(
            "Download PDF Report",
            data=pdf.getvalue(),
            file_name=(
                "MedLens_AI_Doctor_Preparation_Report.pdf"
            ),
            mime="application/pdf",
            type="primary",
            use_container_width=True,
        )


# ============================================================
# MY REPORTS
# ============================================================

elif page == "My reports":

    st.markdown(
        """
        <div class="notice">
            Your saved reports are retrieved
            from your private Supabase account.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.title("My reports")

    search = st.text_input(
        "Search name or date",
        placeholder="Search name or date",
    )

    try:

        reports = get_user_reports()

        st.session_state.supabase_reports = reports
        st.session_state.supabase_error = None

    except Exception as error:

        reports = []

        st.session_state.supabase_error = str(
            error
        )

        st.error(
            f"Could not retrieve reports from Supabase: {error}"
        )

    if (
        not reports
        and not st.session_state.supabase_error
    ):

        empty_workspace(
            "No saved reports yet",
            "Reports will appear here after a successful analysis.",
        )

    for index, report in enumerate(
        reports
    ):

        report_name = str(
            report.get(
                "report_name",
                "Untitled report",
            )
            or "Untitled report"
        )

        uploaded_at = str(
            report.get(
                "uploaded_at",
                "Date not available",
            )
            or "Date not available"
        )

        searchable = (
            report_name
            + " "
            + uploaded_at
        ).lower()

        if (
            search
            and search.lower()
            not in searchable
        ):
            continue

        a, b, c = st.columns(
            [4, 2, 1]
        )

        with a:

            st.markdown(
                f"""
                <div class="card tight">
                    <b>{report_name}</b>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with b:

            st.markdown(
                f"""
                <div style="
                    padding-top:14px;
                    color:#bac5bb
                ">
                    {uploaded_at[:10]}
                </div>
                """,
                unsafe_allow_html=True,
            )

        with c:

            if st.button(
                "Open",
                key=f"report_open_{report.get('id', index)}",
            ):

                try:

                    _load_saved_report(
                        report["id"]
                    )

                    go("Your results")

                except Exception as error:

                    st.error(
                        f"Could not open report: {error}"
                    )


# ============================================================
# PROFILE & SETTINGS
# ============================================================

elif page == "Profile & settings":

    st.markdown(
        """
        <div class="notice">
            Choose your name and explanation language.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.title("Profile and settings")

    st.markdown(
        '<div class="card">',
        unsafe_allow_html=True,
    )

    st.write(
        "Display name"
    )

    st.session_state.display_name = st.text_input(
        "Display name",
        value=st.session_state.display_name,
        label_visibility="collapsed",
    )

    st.write(
        "Explanation language"
    )

    selected_language = st.selectbox(
        "Explanation language",
        ["English", "Urdu"],
        index=(
            0
            if st.session_state.language == "English"
            else 1
        ),
        label_visibility="collapsed",
    )

    # IMPORTANT:
    # Language is stored immediately in session state.
    st.session_state.language = selected_language

    st.success(
        f"Selected language: {selected_language}"
    )

    st.caption(
        "The selected language will be passed to "
        "the complete MedLens AI pipeline."
    )

    if st.button(
        "Clear current workspace"
    ):

        st.session_state.tests = []
        st.session_state.lab_text = ""
        st.session_state.reader_tests = []
        st.session_state.analysis_result = None
        st.session_state.analysis_completed = False
        st.session_state.analysis_error = None
        st.session_state.saved_report_id = None
        st.session_state.active_report = None
        st.session_state.notes = ""

        st.success(
            "Current workspace cleared. "
            "Previously saved Supabase reports are not deleted."
        )

    st.markdown(
        "</div>",
        unsafe_allow_html=True,
    )


# ============================================================
# FOOTER
# ============================================================

footer()
