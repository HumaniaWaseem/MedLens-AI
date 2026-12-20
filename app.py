import streamlit as st
import re
import json
import inspect
import os
import unicodedata
from html import escape as esc
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape as xml_escape
from pypdf import PdfReader

from agents.reader_agent import read_report
from pipeline import run_medlens_pipeline
from supabase_store import (
    save_report, save_test_results, save_explanation, save_doctor_prep,
    get_user_reports, get_report_details
)
import json as _json
import re as _re

_orig_loads = _json.loads

def _loads_fixed(s, *a, **k):
    try:
        return _orig_loads(s, *a, **k)
    except _json.JSONDecodeError:
        if isinstance(s, (bytes, bytearray)):
            s = s.decode("utf-8")
        if not isinstance(s, str):
            raise
        s = _re.sub(r",\s*([\]}])", r"\1", s)   # trailing comma hatao
        return _orig_loads(s, *a, **k)

_json.loads = _loads_fixed

# MedLens AI — Streamlit implementation based on the 11-page reference PDF.
# Run with: streamlit run app.py

st.set_page_config(
    page_title="MedLens AI",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)


def ui(html):
    """Render an HTML/CSS block.

    Every line is stripped and blank lines are removed, so Markdown can never
    treat indented HTML as a code block (this is what made source code appear in the UI).
    """
    cleaned = "\n".join(line.strip() for line in str(html).splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


# ----------------------------- Theme / CSS -----------------------------
ui("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600&display=swap');

:root {
  --bg:#0a1712; --panel:#14271f; --panel2:#1b3429; --panel3:#10231d;
  --gold:#8e6710; --gold2:#c69a2c; --cream:#fff6df; --muted:#c1cec3;
  --line:rgba(220,190,104,.20); --green:#5b9b7b; --red:#c98276;
}
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"], section[data-testid="stSidebar"] {
  background:#0a1712 !important; color:#f4f1e8; font-family:'DM Sans',sans-serif;
}
[data-testid="stSidebar"] > div:first-child {background:#0a1712!important;}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stToolbar"] {right:1rem;}
.block-container {padding:0 2.0rem 2rem 2.0rem; max-width:1500px;}
#MainMenu, footer {visibility:hidden;}
.page-context {font-size:13px;font-weight:700;letter-spacing:.25px;color:#dce8dc;padding:8px 2px;}
.brandbar {border-bottom:1px solid rgba(91,155,123,.16);}
.brandbar {
  margin:0 -2rem 20px -2rem; padding:10px 2.1%;
  background:#0a1712; border-bottom:1px solid rgba(91,155,123,.16);
  display:flex; align-items:center; justify-content:space-between;
}
.brand {display:flex;align-items:center;gap:10px;font-weight:800;font-size:17px;}
.brand-mark {
  width:36px;height:36px;border-radius:10px;background:linear-gradient(135deg,#f0c65c,#a97912);
  color:#15221b;display:flex;align-items:center;justify-content:center;font-size:21px;
  box-shadow:0 0 0 1px #edc55c;
}
.brand small {display:block;color:#aeb9ae;font-size:9px;font-weight:400;letter-spacing:.2px;}
.brand em {font-style:normal;color:var(--gold2);font-size:10px;border:1px solid #8c702c;padding:1px 4px;border-radius:5px;}
h1,h2,h3,h4 {color:#f6f1e5 !important;}
h1 {font-size:32px !important;font-weight:800 !important;letter-spacing:-.7px;}
h2 {font-family:'Playfair Display',serif !important;font-size:25px !important;}
h3 {font-size:19px !important;}
p, label, li {color:#d4ddd4;}
div[data-testid="stMarkdownContainer"] p {line-height:1.55;}
.card {
  background:linear-gradient(135deg,rgba(31,56,45,.98),rgba(20,43,34,.98));
  border:1px solid rgba(202,187,128,.19); border-radius:19px;
  padding:19px 20px; box-shadow:0 10px 24px rgba(0,0,0,.13); margin-bottom:12px;
}
.card.tight {padding:14px 16px;}
.notice {
  background:linear-gradient(120deg,#132d22,#10251b);color:#dce7dc;border:1px solid rgba(91,155,123,.25);
  border-left:3px solid #5b9b7b;padding:12px 15px;border-radius:12px;margin:8px 0 18px 0;font-size:14px;
}
.notice * {color:#dce7dc !important;}
.muted {color:var(--muted);font-size:13px;}
.gold {color:var(--gold2);}
.big-brand {
  font-family:'DM Sans',sans-serif;font-size:clamp(64px,12vw,130px);font-weight:800;
  letter-spacing:-7px;text-align:center;line-height:1.1;color:rgba(190,145,20,.14);
  margin:28px 0 10px;
}
.gold-button div.stButton > button, div.stButton > button[kind="primary"] {
  background:linear-gradient(135deg,#9a741b,#73520c)!important;color:#fffdf5!important;
  border:1px solid #c49a2d!important;border-radius:11px!important;font-weight:800!important;
  box-shadow:0 5px 14px rgba(0,0,0,.22)!important;
}
div.stButton > button {
  background:#192d23!important;color:#f6f0df!important;border:1px solid rgba(210,190,125,.28)!important;
  border-radius:11px!important;font-weight:700!important;min-height:42px;
}
div.stButton > button:hover {border-color:#c69a2c!important;color:#fff!important;background:#304635!important;}
div[data-testid="stTextArea"] textarea, div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input, div[data-testid="stSelectbox"] div[data-baseweb="select"] {
  background:#0d2019!important;color:#f3f0e8!important;border:1px solid rgba(214,165,44,.3)!important;
  border-radius:9px!important;
}
div[data-testid="stFileUploader"] section {
  background:#10231c;border:1px dashed #b9953a;border-radius:15px;
}
div[data-testid="stFileUploader"] * {color:#e8e7dc!important;}
div[data-testid="stDataFrame"] {border:1px solid var(--line);border-radius:12px;overflow:hidden;}
div[data-testid="stSidebar"] {
  background:#0a1712;
  border-right:1px solid rgba(91,155,123,.18);min-width:278px!important;
}
div[data-testid="stSidebar"] .block-container {padding:1.05rem .85rem 1.25rem;}
[data-testid="stSidebarCollapseButton"], [data-testid="collapsedControl"] {display:none!important;}
section[data-testid="stSidebar"] {width:286px!important;min-width:286px!important;transform:none!important;visibility:visible!important;}
div[data-testid="stSidebar"] hr {display:none!important;border:0!important;height:0!important;margin:0!important;}
div[data-testid="stSidebar"] .brand {padding:9px 10px 18px;margin-bottom:18px;border-bottom:1px solid rgba(91,155,123,.20);}
div[data-testid="stSidebar"] .brand-mark {width:39px;height:39px;border-radius:12px;box-shadow:0 5px 16px rgba(0,0,0,.3),0 0 0 1px rgba(255,220,120,.65);}
.sidebar-section-label {font-size:9px;letter-spacing:2px;color:#9eaa9e;font-weight:800;padding:8px 11px 9px;}
.sidebar-nav div.stButton > button {
  background:linear-gradient(110deg,#14281f,#102119)!important;color:#e5eee5!important;
  border:1px solid rgba(100,145,115,.20)!important;border-radius:13px!important;
  text-align:left!important;min-height:47px!important;padding:0 14px!important;
  font-size:13px!important;font-weight:700!important;letter-spacing:.1px;
  transition:all .18s ease!important;box-shadow:0 3px 10px rgba(0,0,0,.13)!important;
}
.sidebar-nav div.stButton > button:hover {
  background:linear-gradient(110deg,#1c382a,#172e22)!important;border-color:rgba(198,154,44,.52)!important;
  color:#fff!important;transform:translateX(2px);
}
.sidebar-nav .sidebar-active div.stButton > button {
  background:linear-gradient(105deg,#76570f,#4f3b0d)!important;
  color:#fff9e9!important;border:1px solid #a98224!important;
  box-shadow:inset 3px 0 0 #c69a2c,0 7px 18px rgba(0,0,0,.25)!important;
}
.sidebar-foot {
  margin-top:24px;padding:13px 13px 12px;border:1px solid rgba(215,173,66,.18);
  border-radius:14px;background:linear-gradient(145deg,rgba(184,138,24,.10),rgba(255,255,255,.018));
}
.sidebar-foot-title {font-size:9px;letter-spacing:1.5px;color:#d7ad42;font-weight:800;}
.sidebar-foot-copy {font-size:11px;color:#b5c1b6;line-height:1.55;margin-top:6px;}
div[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {font-size:12px;}
.stepper {display:flex;justify-content:space-between;border-top:2px solid #355044;margin:14px 0 22px;padding-top:9px;color:#b9c3b8;font-size:13px;}
.stepper .active {color:#e4b43d;}
.metric {
  background:linear-gradient(135deg,#20392e,#172b23);border:1px solid var(--line);
  border-radius:17px;padding:15px 17px;min-height:100px;
}
.metric .num {font-size:28px;font-weight:800;color:#e2b33c;}
.status {display:inline-block;border:1px solid #a66f66;color:#e5a49a;border-radius:20px;padding:2px 9px;font-size:11px;}
.status.ok {border-color:#548b70;color:#9bd2b2;}
hr {border-color:rgba(207,188,126,.15)!important;}
.footer {
 border-top:1px solid rgba(214,190,120,.2);margin:34px -2rem 0;padding:24px 2.1% 12px;
 background:#091611;
}
.footer-cols {display:grid;grid-template-columns:1.3fr 1fr 1.3fr 1.3fr;gap:28px;font-size:12px;color:#c2ccc2;}
.footer-cols b {color:#f3f0e7;display:block;margin-bottom:9px;}
.footer-cols span {display:block;line-height:1.8;}
.small-caption {font-size:11px;color:#9aa99d;}
div[data-testid="stCheckbox"] label p {color:#dce3da;}
@media(max-width:800px){
 .block-container{padding:0 1rem 1rem;}
 .brandbar{margin-left:-1rem;margin-right:-1rem;}
 .footer{margin-left:-1rem;margin-right:-1rem;}
 .footer-cols{grid-template-columns:1fr 1fr;}
 h1{font-size:26px!important;}
}

/* Premium motion and navigation polish */
@keyframes medlensFade {from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
@keyframes medlensFloat {0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
@keyframes medlensGlow {0%,100%{opacity:.45}50%{opacity:.9}}
.main .block-container {animation:medlensFade .42s ease-out both;}
.card,.metric {transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease;}
.card:hover,.metric:hover {transform:translateY(-2px);border-color:rgba(198,154,44,.42);box-shadow:0 12px 28px rgba(0,0,0,.22);}
.sidebar-section-label {font-size:10px!important;letter-spacing:2.1px!important;color:#c69a2c!important;font-weight:800!important;padding:15px 12px 10px!important;}
.sidebar-nav div.stButton>button {min-height:49px!important;margin:4px 0!important;padding:0 15px!important;border-radius:13px!important;}
.sidebar-nav .sidebar-active div.stButton>button {background:linear-gradient(110deg,#76570f,#4f3b0d)!important;border-color:#b58a25!important;box-shadow:inset 3px 0 #d5ad4b,0 7px 18px rgba(0,0,0,.2)!important;}
.sidebar-divider {height:1px;background:linear-gradient(90deg,transparent,rgba(91,155,123,.34),transparent);margin:14px 5px 10px;}
.welcome-hero {position:relative;overflow:hidden;padding:34px 36px;border-radius:22px;margin:8px 0 22px;
 background:radial-gradient(circle at 85% 25%,rgba(198,154,44,.18),transparent 30%),linear-gradient(125deg,#183528,#102219 65%,#0d1c15);
 border:1px solid rgba(198,154,44,.28);box-shadow:0 16px 35px rgba(0,0,0,.18);animation:medlensFade .55s ease-out both;}
.welcome-hero:after {content:'✦';position:absolute;right:7%;top:7%;font-size:94px;color:rgba(198,154,44,.18);animation:medlensFloat 5s ease-in-out infinite;pointer-events:none;}
.welcome-kicker {font-size:10px;letter-spacing:2.2px;font-weight:800;color:#d2aa45;margin-bottom:11px;}
.welcome-title {font-family:'Playfair Display',serif;font-size:clamp(28px,4vw,42px);font-weight:800;color:#f5f1e7;line-height:1.15;}
.welcome-subtitle {font-size:15px;color:#c5d1c6;margin-top:10px;}
.progress-wrap {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:14px 0 22px;}
.progress-step {padding:13px 10px;border:1px solid rgba(116,151,124,.22);border-radius:13px;background:#11251b;min-height:90px;}
.progress-step.done {border-color:rgba(91,155,123,.7);background:linear-gradient(145deg,#183b2b,#12271d);}
.progress-step.active {border-color:#bd922c;background:linear-gradient(145deg,#3b3219,#1c2b1d);box-shadow:0 0 0 1px rgba(198,154,44,.12);}
.progress-num {font-size:10px;letter-spacing:1.2px;font-weight:800;color:#c69a2c;}
.progress-name {font-size:12px;font-weight:700;color:#e8eee6;margin-top:8px;}
.progress-status {font-size:10px;color:#aebcaf;margin-top:5px;}
@media(max-width:700px){.welcome-hero{padding:25px 22px}.progress-wrap{grid-template-columns:repeat(2,minmax(0,1fr));}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;}}

/* Result cards: all content lives inside the card and the card grows with its content */
.glance-card {min-height:175px;height:auto;overflow:visible;}
.glance-card .g-name {font-weight:700;color:#f6f1e5;word-break:break-word;overflow-wrap:anywhere;}
.glance-card .g-value {font-size:22px;font-weight:700;color:#f6f1e5;margin:8px 0 4px;line-height:1.25;word-break:break-word;overflow-wrap:anywhere;}
.glance-card .g-range {font-size:12px;color:#aebcaf;margin-bottom:10px;word-break:break-word;overflow-wrap:anywhere;}

/* Explanation sections (same card style as the rest of the app) */
.sec-title {font-size:11px;letter-spacing:1.6px;font-weight:800;color:#d2aa45;margin-bottom:8px;text-transform:uppercase;}
.card p {margin:0 0 8px 0;color:#d4ddd4;}
.card ul {margin:4px 0 0 0;padding-left:20px;}
.card li {margin:0 0 5px 0;color:#d4ddd4;}
.detail-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;}
.detail-grid .lbl {font-size:11px;color:#aebcaf;letter-spacing:.6px;}
.detail-grid .val {font-size:16px;font-weight:700;color:#f6f1e5;margin-top:3px;word-break:break-word;overflow-wrap:anywhere;}
@media(max-width:800px){.detail-grid{grid-template-columns:repeat(2,minmax(0,1fr));}}
.urdu-text {direction:rtl;text-align:right;line-height:2.1;font-size:17px;font-family:'Noto Naskh Arabic','Noto Nastaliq Urdu','Segoe UI',Tahoma,serif;}
.card ul.urdu-text {padding-left:0;padding-right:22px;}
.disclaimer {font-size:12px;color:#aebcaf;line-height:1.7;}
.sec-title {font-size:16px !important;font-weight:800 !important;color:#e4b43d !important;letter-spacing:.8px;padding-bottom:8px;margin-bottom:12px;border-bottom:1px solid rgba(198,154,44,.3);text-transform:uppercase;}
.detail-grid .lbl {font-size:11px;font-weight:800;color:#c69a2c;letter-spacing:.8px;text-transform:uppercase;}
.detail-grid .val {font-weight:800;}
.card b, .card strong {font-weight:800;color:#f6f1e5;}
</style>
""")

# ----------------------------- Constants -----------------------------
PAGES = [
    "Dashboard", "New analysis", "Check what was read", "AI agents",
    "Your results", "Explain this test", "Doctor preparation",
    "My reports", "Profile & settings"
]
LANGUAGES = ["English", "Urdu"]

DISCLAIMER_EN = ("This report is for educational purposes only. It is not a diagnosis and does not replace "
                 "professional medical advice, treatment or medicine guidance. Always discuss your results "
                 "with a qualified healthcare professional.")
DISCLAIMER_UR = ("یہ رپورٹ صرف تعلیمی مقصد کے لیے ہے۔ یہ کسی بیماری کی تشخیص نہیں ہے اور نہ ہی ڈاکٹر کے مشورے یا علاج "
                 "کا متبادل ہے۔ اپنے نتائج پر ہمیشہ کسی مستند معالج سے بات کریں۔")

_DEFAULTS = {
    "page": "Dashboard", "lab_text": "", "tests": [], "reports": [],
    "active_report": None, "display_name": "Guest", "language": "English",
    "checked_questions": {}, "notes": "", "explain_test": "Hemoglobin",
    "theme_white": False, "reader_tests": [], "analysis_result": None,
    "analysis_completed": False, "analysis_error": None, "saved_report_id": None,
    "report_name": "", "original_file_name": None, "supabase_reports": [],
    "supabase_error": None, "results_by_lang": {}
}
for _key, _value in _DEFAULTS.items():
    if _key not in st.session_state:
        st.session_state[_key] = _value


def normalize_language(value):
    v = str(value or "").strip().lower()
    if v in ("urdu", "ur", "اردو"):
        return "Urdu"
    return "English"


st.session_state.language = normalize_language(st.session_state.language)


def _on_language_change():
    # Copy the widget value into a persistent key (widget keys are dropped when not rendered).
    st.session_state.language = normalize_language(st.session_state.get("language_widget"))


def reset_analysis():
    st.session_state.analysis_result = None
    st.session_state.analysis_completed = False
    st.session_state.analysis_error = None
    st.session_state.saved_report_id = None
    st.session_state.active_report = None
    st.session_state.results_by_lang = {}


def go(page):
    st.session_state.page = page
    st.rerun()


def logo():
    ui("""
    <div class="brand">
      <div class="brand-mark">⌕</div>
      <div>Med<span style="color:#e6bd52">Lens</span> <em>AI</em>
      <small>Your personal lab report assistant</small></div>
    </div>""")


def header(page_title):
    ui('<div class="brandbar">')
    left, right = st.columns([7, 2])
    with left:
        ui(f"<div class='page-context'>{esc(page_title)}</div>")
    with right:
        if st.button("＋  New analysis", key="header_new", use_container_width=True):
            go("New analysis")
    ui('</div>')


def sidebar():
    with st.sidebar:
        logo()
        ui("<div class='sidebar-section-label'>WORKSPACE</div>")

        primary = [
            ("Dashboard", "⌂"),
            ("New analysis", "＋"),
            ("My reports", "▤"),
            ("AI agents", "✧"),
        ]
        ui("<div class='sidebar-nav'>")
        for p, ic in primary:
            ui('<div class="sidebar-active">' if st.session_state.page == p else '<div>')
            if st.button(f"{ic}   {p}", key="nav_" + p, use_container_width=True,
                         type="primary" if st.session_state.page == p else "secondary"):
                go(p)
            ui("</div>")

        has_report_data = bool(st.session_state.tests or st.session_state.reports)
        if has_report_data:
            ui("<div class='sidebar-divider'></div><div class='sidebar-section-label'>REPORT TOOLS</div>")
            contextual = [
                ("Check what was read", "▧"),
                ("Your results", "◈"),
                ("Explain this test", "◎"),
                ("Doctor preparation", "♡"),
            ]
            for p, ic in contextual:
                ui('<div class="sidebar-active">' if st.session_state.page == p else '<div>')
                if st.button(f"{ic}   {p}", key="nav_" + p, use_container_width=True,
                             type="primary" if st.session_state.page == p else "secondary"):
                    go(p)
                ui("</div>")
        ui("</div>")

        ui("<div class='sidebar-divider'></div><div class='sidebar-section-label'>ACCOUNT</div>")
        ui('<div class="sidebar-nav">')
        ui('<div class="sidebar-active">' if st.session_state.page == "Profile & settings" else '<div>')
        if st.button("⚙   Profile & settings", key="nav_Profile & settings", use_container_width=True,
                     type="primary" if st.session_state.page == "Profile & settings" else "secondary"):
            go("Profile & settings")
        ui("</div></div>")

        ui("""
        <div class="sidebar-foot">
          <div class="sidebar-foot-title">MEDLENS AI · PRIVATE WORKSPACE</div>
          <div class="sidebar-foot-copy">Your reports and helpful tools, together in one calm space.</div>
          <div style="font-size:10px;color:#87988b;margin-top:8px">Education only · Not a diagnosis</div>
        </div>""")


def footer():
    ui("""
    <div class="footer">
      <div class="footer-cols">
        <div><b>⌕ &nbsp; MedLens <span class="gold">AI</span></b><span>Helping you walk into your doctor's visit prepared.</span></div>
        <div><b>Explore</b><span>Dashboard</span><span>New analysis</span><span>My reports</span></div>
        <div><b>Help and privacy</b><span>How the agents work</span><span>Privacy and settings</span></div>
        <div><b>Safety first</b><span>Education only. No diagnosis or medicine advice. Discuss every result with a qualified healthcare professional.</span></div>
      </div>
      <div class="big-brand">Med<span style="color:rgba(196,145,16,.24)">Lens</span></div>
      <hr><div class="small-caption">© 2026 MedLens AI. Prototype for demonstration.</div>
    </div>""")


def stepper(active):
    labels = ["1. Paste", "2. Check", "3. Analyze", "4. Results"]
    html = '<div class="stepper">'
    for i, lab in enumerate(labels, 1):
        html += f'<span class="{"active" if i <= active else ""}">{lab}</span>'
    ui(html + "</div>")


def extract_pdf_text(file_bytes):
    """Extract selectable text from a PDF. Scanned image-only PDFs need OCR."""
    reader = PdfReader(BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()


# ----------------------------- Test data helpers -----------------------------
def _first(data, *keys, default=None):
    if not isinstance(data, dict):
        return default
    for key in keys:
        value = data.get(key)
        if value is not None and value != "":
            return value
    return default


def _range_text(test):
    value = _first(test, "reference_range", "Reference Range", "range", "Range")
    if value is not None:
        return str(value)
    low = _first(test, "Low", "low", "ref_low")
    high = _first(test, "High", "high", "ref_high")
    if low is not None and high is not None:
        return f"{low} - {high}"
    return "Not provided"


def _num(value):
    try:
        m = re.search(r"-?\d+(?:[.,]\d+)?", str(value).replace(",", ""))
        return float(m.group(0)) if m else None
    except Exception:
        return None


def _compute_status(value, range_text):
    """Fallback only when the pipeline did not return a status."""
    v = _num(value)
    r = str(range_text or "")
    if v is None or not r or r == "Not provided":
        return "Unknown"
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*(?:-|–|to)\s*(-?\d+(?:\.\d+)?)", r)
    if m:
        lo, hi = float(m.group(1)), float(m.group(2))
        return "Low" if v < lo else "High" if v > hi else "Normal"
    m = re.search(r"(?:<=|<|≤|up to)\s*(-?\d+(?:\.\d+)?)", r)
    if m:
        return "Normal" if v <= float(m.group(1)) else "High"
    m = re.search(r"(?:>=|>|≥)\s*(-?\d+(?:\.\d+)?)", r)
    if m:
        return "Normal" if v >= float(m.group(1)) else "Low"
    return "Unknown"


def _to_ui_test(test):
    """Normalize agent/database test shapes for the existing UI."""
    if not isinstance(test, dict):
        return {"Test": str(test), "Value": "", "Unit": "", "Reference Range": "Not provided", "Reported Flag": None, "Status": "Unknown"}
    name = _first(test, "test_name", "Test", "name", "test", default="Unnamed test")
    value = _first(test, "value", "Value", "result", default="")
    rng = _range_text(test)
    status = _first(test, "status", "Status", "risk_status", "risk_level", "flag_status")
    status = str(status).strip().title() if status else ""
    if status in ("Needs Attention", "Abnormal"):
        status = "Unknown"
    if status not in {"Low", "High", "Normal", "Unknown"}:
        status = _compute_status(value, rng)
    return {
        "Test": str(name),
        "Value": value,
        "Unit": str(_first(test, "unit", "Unit", default="") or ""),
        "Reference Range": rng,
        "Reported Flag": _first(test, "reported_flag", "Reported Flag", "flag"),
        "Status": status
    }


def _to_agent_test(test):
    """Convert reviewed UI rows back to the agent schema."""
    return {
        "test_name": str(_first(test, "Test", "test_name", default="Unnamed test")),
        "value": _first(test, "Value", "value"),
        "unit": _first(test, "Unit", "unit", default=""),
        "reference_range": _first(test, "Reference Range", "reference_range", default=None),
        "reported_flag": _first(test, "Reported Flag", "reported_flag", default=None)
    }


def _status(test):
    value = str(_first(test, "Status", "status", default="Unknown")).strip().title()
    if value == "Needs Attention":
        value = "Unknown"
    return value if value in {"Low", "High", "Normal", "Unknown"} else "Unknown"


def status_label(s):
    """User-facing label: Normal / High / Low / Needs Attention."""
    s = str(s)
    return {"Normal": "Normal", "High": "High", "Low": "Low"}.get(s, "Needs Attention")


def current_tests():
    return st.session_state.tests or []


def ensure_tests():
    return st.session_state.tests


def status_html(s):
    label = status_label(s)
    return f'<span class="status {"ok" if label == "Normal" else ""}">{esc(label)}</span>'


def _value_line(test):
    return f"{test.get('Value', '')} {test.get('Unit', '')}".strip()


def change_summary(test):
    """Plain-language 'what changed' text in English and Urdu (no diagnosis)."""
    name = str(test.get("Test", "This test"))
    val = _value_line(test) or "not reported"
    rng = _range_text(test)
    s = _status(test)
    if s == "Low":
        en = (f"{name} is {val}, which is below the laboratory reference range ({rng}). Results below range can have "
              f"many different causes, and one value alone cannot explain why. Please review it with your doctor.")
        ur = (f"{name} کی قدر {val} ہے، جو لیب کی reference range ({rng}) سے کم ہے۔ اس کی کئی مختلف وجوہات ہو سکتی ہیں، "
              f"اس لیے اپنے ڈاکٹر سے ضرور بات کریں۔")
    elif s == "High":
        en = (f"{name} is {val}, which is above the laboratory reference range ({rng}). Results above range can have "
              f"many different causes, and one value alone cannot explain why. Please review it with your doctor.")
        ur = (f"{name} کی قدر {val} ہے، جو لیب کی reference range ({rng}) سے زیادہ ہے۔ اس کی کئی مختلف وجوہات ہو سکتی ہیں، "
              f"اس لیے اپنے ڈاکٹر سے ضرور بات کریں۔")
    elif s == "Normal":
        en = (f"{name} is {val}, which is within the laboratory reference range ({rng}). "
              f"No change from the expected range is flagged for this test.")
        ur = (f"{name} کی قدر {val} ہے، جو لیب کی reference range ({rng}) کے اندر ہے۔ "
              f"اس ٹیسٹ میں متوقع range سے کوئی تبدیلی ظاہر نہیں ہوئی۔")
    else:
        en = (f"No usable reference range was supplied for {name}, so this result could not be compared and "
              f"needs attention. Please ask your doctor or the laboratory how to interpret it.")
        ur = (f"{name} کی reference range رپورٹ میں موجود نہیں، اس لیے اس کا موازنہ ممکن نہیں اور اس پر توجہ درکار ہے۔ "
              f"براہِ کرم اپنے ڈاکٹر یا لیب سے رہنمائی لیں۔")
    return en, ur


# ----------------------------- Explanation parsing (clean text only) -----------------------------
_URDU_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]")
_IGNORE_KEYS = {"test_name", "test", "name", "id", "report_id", "user_id", "created_at", "updated_at",
                "language", "lang", "status", "risk", "risk_level", "flag", "value", "unit",
                "reference_range", "success", "message", "uploaded_at"}
_SIMPLE_KEYS = {"explanation", "simple_explanation", "plain_explanation", "plain_language", "summary",
                "english_explanation", "explanation_en", "english", "explanation_text", "content", "text",
                "urdu_explanation", "explanation_urdu", "explanation_ur", "urdu", "urdu_text"}
_MEANING_KEYS = {"what_it_may_mean", "what_it_means", "meaning", "may_mean", "possible_meaning",
                 "interpretation", "why_it_matters", "what_it_may_mean_urdu", "urdu_meaning"}
_POINT_KEYS = {"important_points", "precautions", "important_notes", "important_limits", "limitations",
               "notes", "tips", "key_points", "points", "advice", "urdu_points"}


def _lang_of(text):
    letters = [c for c in str(text) if c.isalpha()]
    if not letters:
        return "en"
    urdu = sum(1 for c in letters if _URDU_RE.match(c))
    return "ur" if urdu / len(letters) > 0.35 else "en"


def _label(key):
    return str(key).replace("_", " ").strip().title()


def _texts(value):
    """Turn any agent value (string / list / dict / JSON text) into a list of clean sentences."""
    if value is None:
        return []
    if isinstance(value, str):
        s = value.strip()
        if not s:
            return []
        if s[0] in "[{":
            try:
                return _texts(json.loads(s))
            except Exception:
                pass
        s = re.sub(r"```.*?```", "", s, flags=re.S)
        s = s.replace("**", "").replace("__", "").replace("`", "")
        s = re.sub(r"^#+\s*", "", s, flags=re.M)
        out = []
        for line in s.splitlines():
            line = re.sub(r"^\s*(?:[-*•●▪]|\d+[.)])\s+", "", line).strip()
            if line:
                out.append(line)
        return out
    if isinstance(value, (list, tuple)):
        out = []
        for v in value:
            out.extend(_texts(v))
        return out
    if isinstance(value, dict):
        out = []
        for k, v in value.items():
            if str(k).lower() in _IGNORE_KEYS:
                continue
            sub = _texts(v)
            if not sub:
                continue
            sub[0] = f"{_label(k)}: {sub[0]}"
            out.extend(sub)
        return out
    return [str(value)]


def _flatten_expl(raw):
    """Return a flat list of per-test explanation dicts from any stored/agent shape."""
    items = []
    if raw is None:
        return items
    if isinstance(raw, str):
        s = raw.strip()
        if s[:1] in "[{":
            try:
                return _flatten_expl(json.loads(s))
            except Exception:
                pass
        return [{"test_name": "General explanation", "explanation": raw}] if s else []
    if isinstance(raw, dict):
        for key in ("explanations", "items", "results", "data"):
            if isinstance(raw.get(key), (list, dict)):
                return _flatten_expl(raw[key])
        if any(k in raw for k in ("test_name", "Test", "explanation", "simple_explanation")):
            items.append(raw)
        else:
            for k, v in raw.items():
                items.append({"test_name": str(k), "explanation": v})
    elif isinstance(raw, list):
        for x in raw:
            if isinstance(x, dict) and isinstance(x.get("explanations"), (list, dict)) and not x.get("test_name"):
                items.extend(_flatten_expl(x["explanations"]))
            elif isinstance(x, dict):
                items.append(x)
            elif isinstance(x, str) and x.strip():
                items.append({"test_name": "General explanation", "explanation": x})
    fixed = []
    for it in items:
        it = dict(it)
        ex = it.get("explanation")
        if isinstance(ex, str) and ex.strip()[:1] == "{":
            try:
                parsed = json.loads(ex)
                if isinstance(parsed, dict):
                    it.pop("explanation", None)
                    it.update(parsed)
            except Exception:
                pass
        fixed.append(it)
    return fixed


def _extract_explanation(item):
    out = {k: [] for k in ("simple_en", "simple_ur", "meaning_en", "meaning_ur", "points_en", "points_ur")}

    def put(field, texts):
        for t in texts:
            out[f"{field}_{_lang_of(t)}"].append(t)

    for key, value in item.items():
        k = str(key).strip().lower()
        if k in _SIMPLE_KEYS:
            put("simple", _texts(value))
        elif k in _MEANING_KEYS:
            put("meaning", _texts(value))
        elif k in _POINT_KEYS:
            put("points", _texts(value))
    return out


def explanation_for(test_name):
    """Merge every available explanation (English / Urdu runs and saved ones) for one test."""
    sources = []
    primary = st.session_state.analysis_result
    if primary:
        sources.append(primary)
    for res in st.session_state.results_by_lang.values():
        if res is not primary:
            sources.append(res)
    merged = {k: [] for k in ("simple_en", "simple_ur", "meaning_en", "meaning_ur", "points_en", "points_ur")}
    want = str(test_name).strip().lower()
    for src in sources:
        items = _flatten_expl(src.get("explanations"))
        match = [it for it in items if str(_first(it, "test_name", "Test", "name", default="")).strip().lower() == want]
        if not match and len(items) == 1:
            match = items
        for it in match:
            part = _extract_explanation(it)
            for k, v in part.items():
                for t in v:
                    if t not in merged[k]:
                        merged[k].append(t)
    return merged if any(merged.values()) else None


def _clean_list(value):
    out = []
    for t in _texts(value):
        out.append(t)
    return out


def _paras_html(texts, urdu=None):
    """Paragraph HTML, with RTL class for Urdu text."""
    parts = []
    for t in texts:
        is_ur = (_lang_of(t) == "ur") if urdu is None else urdu
        parts.append(f'<p class="{"urdu-text" if is_ur else ""}">{esc(t)}</p>')
    return "".join(parts)


def _bullets_html(texts, urdu=False):
    items = "".join(f"<li>{esc(t)}</li>" for t in texts)
    return f'<ul class="{"urdu-text" if urdu else ""}">{items}</ul>' if items else ""


# ----------------------------- Pipeline -----------------------------
def execute_pipeline(language):
    """Run the whole pipeline synchronously (it returns only after ALL agents finish)."""
    language = normalize_language(language)
    kwargs = {"language": language}
    try:
        params = inspect.signature(run_medlens_pipeline).parameters
        reviewed = [_to_agent_test(t) for t in st.session_state.tests]
        for name in ("tests", "reviewed_tests", "extracted_tests"):
            if name in params:
                kwargs[name] = reviewed
                break
    except (TypeError, ValueError):
        pass
    result = run_medlens_pipeline(st.session_state.lab_text, **kwargs)
    if not isinstance(result, dict) or not result.get("success"):
        msg = _first(result, "message", "error", default="The pipeline did not return a successful result.")
        raise ValueError(msg)
    if not result.get("tests"):
        raise ValueError("The pipeline completed without test results.")
    result["language"] = language
    return result


def _db_explanations(result):
    """Clean {test_name, explanation} rows for Supabase."""
    rows = []
    for item in _flatten_expl(result.get("explanations", [])):
        name = str(_first(item, "test_name", "Test", "name", default="General explanation"))
        body = {k: v for k, v in item.items() if str(k).lower() not in {"test_name", "test", "name"}}
        if list(body.keys()) == ["explanation"] and isinstance(body["explanation"], str):
            text = body["explanation"]
        else:
            text = json.dumps(body, ensure_ascii=False, default=str)
        rows.append({"test_name": name, "explanation": text})
    return rows


def ensure_language(lang):
    """Return the pipeline result for a language, generating and caching it if needed."""
    lang = normalize_language(lang)
    cache = st.session_state.results_by_lang
    if lang in cache:
        return cache[lang]
    result = execute_pipeline(lang)
    cache[lang] = result
    if st.session_state.saved_report_id:
        try:
            rows = _db_explanations(result)
            if rows:
                save_explanation(st.session_state.saved_report_id, lang, rows)
        except Exception as e:
            st.session_state.analysis_error = f"Explanation generated, but Supabase saving failed: {e}"
    return result


def switch_language(lang):
    """Persist the language and make the matching result the active one."""
    lang = normalize_language(lang)
    st.session_state.language = lang
    if not st.session_state.lab_text.strip() or not st.session_state.analysis_result:
        return
    result = ensure_language(lang)
    st.session_state.analysis_result = result
    if st.session_state.saved_report_id:
        try:
            doctor = result.get("doctor_preparation") or {}
            if isinstance(doctor, dict):
                save_doctor_prep(st.session_state.saved_report_id, {
                    "questions": doctor.get("questions", []),
                    "summary": doctor.get("summary", "")
                })
        except Exception as e:
            st.session_state.analysis_error = f"Language updated, but Supabase saving failed: {e}"


def _save_completed_report():
    """Persist input, tests, explanations (all generated languages) and doctor preparation."""
    if st.session_state.saved_report_id:
        return st.session_state.saved_report_id
    result = st.session_state.analysis_result
    if not result or not result.get("success"):
        raise ValueError("Complete the analysis before saving the report.")

    report_row = save_report(
        report_name=st.session_state.report_name or f"Lab report {datetime.now().strftime('%d %b %Y %H:%M')}",
        report_text=st.session_state.lab_text,
        original_file_name=st.session_state.original_file_name
    )
    report_id = report_row["id"]
    tests_for_db = []
    for test in result.get("tests", []):
        ui_row = _to_ui_test(test)
        normalized = _to_agent_test(ui_row)
        normalized["status"] = _status(ui_row)
        tests_for_db.append(normalized)
    save_test_results(report_id, tests_for_db)

    langs = dict(st.session_state.results_by_lang)
    langs.setdefault(normalize_language(result.get("language")), result)
    for lang, res in langs.items():
        rows = _db_explanations(res)
        if rows:
            save_explanation(report_id, lang, rows)

    doctor = result.get("doctor_preparation") or {}
    if isinstance(doctor, dict) and (doctor.get("questions") is not None or doctor.get("summary") is not None):
        save_doctor_prep(report_id, {
            "questions": doctor.get("questions", []),
            "summary": doctor.get("summary", "")
        })
    st.session_state.saved_report_id = report_id
    st.session_state.active_report = report_row
    return report_id


def _load_saved_report(report_id):
    details = get_report_details(report_id)
    report = details.get("report") or {}
    db_tests = details.get("tests") or []
    st.session_state.lab_text = report.get("report_text", "")
    st.session_state.report_name = report.get("report_name", "") or ""
    st.session_state.tests = [_to_ui_test(t) for t in db_tests]
    st.session_state.saved_report_id = report_id
    st.session_state.active_report = report
    st.session_state.results_by_lang = {}
    expl = details.get("explanations") or []
    prep = details.get("doctor_prep") or []
    if isinstance(prep, list):
        prep = prep[0] if prep else {}
    st.session_state.analysis_result = {
        "success": True,
        "language": st.session_state.language,
        "total_tests": len(db_tests),
        "tests": db_tests,
        "explanations": expl,
        "doctor_preparation": prep if isinstance(prep, dict) else {},
        "message": "Retrieved from Supabase"
    }
    st.session_state.analysis_completed = True


# ----------------------------- PDF export -----------------------------
_WIN = "C:/Windows/Fonts/"
_URDU_FONT_FILES = [
    "Amiri-Regular.ttf", "NotoNaskhArabic-Regular.ttf", "Scheherazade-Regular.ttf",
    "NotoSansArabic-Regular.ttf",
]
_URDU_SYSTEM_FONTS = [
    _WIN + "arial.ttf", _WIN + "tahoma.ttf", _WIN + "segoeui.ttf", _WIN + "times.ttf",
    "/Library/Fonts/Arial Unicode.ttf", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]

# If the chosen font lacks a presentation-form glyph, use the closest available letter.
_GLYPH_FALLBACK = {
    0xFBA6: 0xFEE9, 0xFBA7: 0xFEEA, 0xFBA8: 0xFEEB, 0xFBA9: 0xFEEC,   # ہ -> ه forms
    0xFBAE: 0xFEEF, 0xFBAF: 0xFEF0,                                    # ے -> ى forms
    0x06C1: 0xFEE9, 0x06D2: 0xFEEF,
}


_AMIRI_URL = "https://github.com/google/fonts/raw/main/ofl/amiri/Amiri-Regular.ttf"


def _font_has_urdu(path):
    """A usable Urdu font must contain the letter ے (a wrong substitute would change the meaning)."""
    try:
        from reportlab.pdfbase.ttfonts import TTFont
        cmap = TTFont("MLProbe", path).face.charToGlyph
        return 0x06D2 in cmap or 0xFBAE in cmap
    except Exception:
        return False


def _download_urdu_font(folder):
    try:
        import urllib.request
        os.makedirs(folder, exist_ok=True)
        target = os.path.join(folder, "Amiri-Regular.ttf")
        with urllib.request.urlopen(_AMIRI_URL, timeout=20) as resp:
            data = resp.read()
        if len(data) > 100000:
            with open(target, "wb") as fh:
                fh.write(data)
            return target
    except Exception:
        pass
    return None


def _find_urdu_font():
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = []
    for folder in (os.path.join(here, "fonts"), here):
        for name in _URDU_FONT_FILES:
            candidates.append(os.path.join(folder, name))
    candidates += _URDU_SYSTEM_FONTS
    for path in candidates:
        if os.path.exists(path) and _font_has_urdu(path):
            return path
    # Last resort: download the open-source Amiri font once (tried only once per session).
    if not st.session_state.get("urdu_font_download_tried"):
        st.session_state.urdu_font_download_tried = True
        path = _download_urdu_font(os.path.join(here, "fonts"))
        if path and _font_has_urdu(path):
            return path
    return None


def _latin(text):
    """Make text safe for the built-in Helvetica font."""
    text = str(text if text is not None else "")
    for a, b in (("≥", ">="), ("≤", "<="), ("→", "->"), ("–", "-"), ("—", "-"), ("‘", "'"),
                 ("’", "'"), ("“", '"'), ("”", '"'), ("μ", "µ"), ("\u00a0", " ")):
        text = text.replace(a, b)
    return text.encode("cp1252", "replace").decode("cp1252")


def build_pdf():
    """Return (pdf_bytes, notes). Raises only if reportlab itself is missing."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_RIGHT, TA_LEFT
    from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                    TableStyle, KeepTogether, HRFlowable)
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    notes = []
    green = colors.HexColor("#14392b")
    gold = colors.HexColor("#8e6710")
    grey = colors.HexColor("#5b6760")

    # ---- Urdu support (reshape + bidi + a font that has Arabic-script glyphs) ----
    urdu_ok, shape, charmap = False, None, set()
    font_path = _find_urdu_font()
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        if font_path:
            tt = TTFont("MLUrdu", font_path)
            pdfmetrics.registerFont(tt)
            charmap = set(tt.face.charToGlyph.keys())

            def shape(line):
                s = arabic_reshaper.reshape(line)
                s = "".join(
                    ch if ord(ch) in charmap or ch.isspace() or ord(ch) < 0x600
                    else chr(_GLYPH_FALLBACK.get(ord(ch), ord(ch)))
                    for ch in s
                )
                return get_display(s, base_dir="R")
            urdu_ok = True
        else:
            notes.append("Urdu text was left out of the PDF because no Urdu-capable font was found. "
                         "Put Amiri-Regular.ttf in a 'fonts' folder next to app.py and download again.")
    except ImportError:
        notes.append("Urdu text was left out of the PDF. Install support with: pip install arabic-reshaper python-bidi")

    left_margin = right_margin = 18 * mm
    page_w, page_h = A4
    avail = page_w - left_margin - right_margin

    S = {
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=22, leading=26, textColor=green),
        "sub": ParagraphStyle("sub", fontName="Helvetica", fontSize=10.5, leading=14, textColor=grey),
        "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=green,
                             spaceBefore=14, spaceAfter=4),
        "h3": ParagraphStyle("h3", fontName="Helvetica-Bold", fontSize=11, leading=15, textColor=colors.black,
                             spaceBefore=8, spaceAfter=2),
        "lbl": ParagraphStyle("lbl", fontName="Helvetica-Bold", fontSize=11, leading=15, textColor=gold,
                              spaceBefore=4, spaceAfter=1),
        "normal": ParagraphStyle( "normal", fontName="Helvetica", fontSize=10, leading=14,textColor=colors.black),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=14.5, textColor=colors.black,
                               spaceAfter=3),
        "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=10, leading=14.5, leftIndent=12,
                                 bulletIndent=2, spaceAfter=2),
        "small": ParagraphStyle("small", fontName="Helvetica", fontSize=8.5, leading=12, textColor=grey),
        "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=9, leading=12),
        "cellh": ParagraphStyle("cellh", fontName="Helvetica-Bold", fontSize=9, leading=12, textColor=colors.white),
    }
    ur_size = 11.5
    ur_style = ParagraphStyle("ur", fontName="MLUrdu" if urdu_ok else "Helvetica", fontSize=ur_size,
                              leading=ur_size * 1.95, alignment=TA_RIGHT, spaceAfter=0)

    def en(text, style="body"):
        return Paragraph(xml_escape(_latin(text)), S[style])

    def wrap_urdu(text, max_w):
        lines, cur = [], []
        for word in str(text).split():
            trial = " ".join(cur + [word])
            if cur and pdfmetrics.stringWidth(shape(trial), "MLUrdu", ur_size) > max_w:
                lines.append(" ".join(cur))
                cur = [word]
            else:
                cur.append(word)
        if cur:
            lines.append(" ".join(cur))
        return lines

    def urdu(text, indent=0):
        """Right-to-left lines, wrapped in logical order so they never overflow the page."""
        if not urdu_ok:
            return []
        max_w = (avail - indent) * 0.96
        return [Paragraph(xml_escape(shape(line)), ur_style) for line in wrap_urdu(text, max_w)] + [Spacer(1, 4)]

    def any_text(text, style="body"):
        """English or Urdu paragraph depending on script."""
        if _lang_of(text) == "ur":
            return urdu(text)
        return [en(text, style)]

    def bullets(texts):
        out = []
        for t in texts:
            if _lang_of(t) == "ur":
                out.extend(urdu(t))
            else:
                out.append(Paragraph(xml_escape(_latin(t)), S["bullet"], bulletText="•"))
        return out

    def section(title_en, title_ur=None):
        out = [Paragraph(xml_escape(_latin(title_en)), S["h2"]),
               HRFlowable(width="100%", thickness=0.8, color=gold, spaceAfter=5)]
        return out

    status_color = {"Normal": colors.HexColor("#1f7a4d"), "High": colors.HexColor("#b3412f"),
                    "Low": colors.HexColor("#b3412f"), "Needs Attention": colors.HexColor("#a56a00")}

    tests = current_tests()
    result = st.session_state.analysis_result or {}
    lang_note = st.session_state.language
    n_total = len(tests)
    n_normal = sum(_status(t) == "Normal" for t in tests)
    n_out = sum(_status(t) in ("Low", "High") for t in tests)
    n_attn = sum(_status(t) == "Unknown" for t in tests)

    story = []
    story.append(Paragraph("MedLens AI", S["title"]))
    story.append(Paragraph("Lab Report Summary", S["sub"]))
    story.append(Spacer(1, 8))

    # ---- Report information ----
    info_rows = [
        ["Report name", st.session_state.report_name or (st.session_state.active_report or {}).get("report_name") or "Lab report"],
        ["Source file", st.session_state.original_file_name or "Pasted text"],
        ["Prepared for", st.session_state.display_name if st.session_state.display_name and st.session_state.display_name != "Guest" else "Not provided"],
        ["Date generated", datetime.now().strftime("%d %B %Y, %H:%M")],
        ["Explanation language", lang_note],
    ]
    info = Table([[en(a, "lbl"), en(b)] for a, b in info_rows], colWidths=[40 * mm, avail - 40 * mm])
    info.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.HexColor("#d9d2bd")),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story += section("Report information") + [info]

    # ---- Summary ----
    story += section("Report summary")
    story.append(en(f"{n_total} tests were read from this report: {n_normal} within the reference range, "
                    f"{n_out} outside the range (high or low) and {n_attn} that need attention because no usable "
                    f"reference range was available. Statuses use only the reference ranges printed in your report."))

    # ---- Results table ----
    story += section("Test results")
    rows = [[Paragraph(h, S["cellh"]) for h in ("Test", "Result", "Reference range", "Status")]]
    for t in tests:
        label = status_label(_status(t))
        st_style = ParagraphStyle("st", parent=S["cell"], fontName="Helvetica-Bold", textColor=status_color.get(label, colors.black))
        rows.append([
            Paragraph(xml_escape(_latin(t["Test"])), S["cell"]),
            Paragraph(xml_escape(_latin(_value_line(t) or "-")), S["cell"]),
            Paragraph(xml_escape(_latin(_range_text(t))), S["cell"]),
            Paragraph(label, st_style),
        ])
    widths = [avail * 0.34, avail * 0.22, avail * 0.26, avail * 0.18]
    table = Table(rows, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), green),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f1e6")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9c1a8")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(table)

    # ---- Important observations ----
    story += section("Important observations")
    flagged = [t for t in tests if _status(t) != "Normal"]
    if flagged:
        for t in flagged:
            en_text, ur_text = change_summary(t)
            block = [Paragraph(f"<b>{xml_escape(_latin(t['Test']))}</b> - {status_label(_status(t))}", S["bullet"], bulletText="•"),
                     en(en_text)]
            block += urdu(ur_text)
            story.append(KeepTogether(block))
    else:
        story.append(en("All tests are within the reference ranges supplied in the report."))
        story += urdu("رپورٹ میں دی گئی reference range کے مطابق تمام ٹیسٹ normal ہیں۔")

    # ---- Explanations ----
    story += section("Explanations")
    any_expl = False
    for t in tests:
        ex = explanation_for(t["Test"])
        label = status_label(_status(t))
        head = Paragraph(f"{xml_escape(_latin(t['Test']))} &nbsp;<font size='9' color='{status_color.get(label, colors.black).hexval().replace('0x', '#')}'>({label})</font>", S["h3"])
        block = [head, en(f"Result: {_value_line(t) or '-'}   |   Reference range: {_range_text(t)}", "small")]
        if ex:
            any_expl = True
            if ex["simple_en"]:
                block.append(en("SIMPLE EXPLANATION", "lbl"))
                block += [en(x) for x in ex["simple_en"]]
            if ex["simple_ur"] and urdu_ok:
                block.append(en("URDU EXPLANATION", "lbl"))
                for x in ex["simple_ur"]:
                    block += urdu(x)
            if ex["meaning_en"] or (ex["meaning_ur"] and urdu_ok):
                block.append(en("WHAT IT MAY MEAN", "lbl"))
                block += [en(x) for x in ex["meaning_en"]]
                if urdu_ok:
                    for x in ex["meaning_ur"]:
                        block += urdu(x)
            if ex["points_en"] or (ex["points_ur"] and urdu_ok):
                block.append(en("IMPORTANT POINTS", "lbl"))
                block += bullets(ex["points_en"])
                if urdu_ok:
                    for x in ex["points_ur"]:
                        block += urdu(x)
        else:
            block.append(en("No explanation was generated for this test."))
        story.append(KeepTogether(block[:4]))
        story += block[4:]
    if not any_expl:
        notes.append("No AI explanations were available for this report.")

    # ---- Doctor preparation ----
    doctor = result.get("doctor_preparation") or {}
    summary = _texts(doctor.get("summary")) if isinstance(doctor, dict) else []
    questions = _texts(doctor.get("questions")) if isinstance(doctor, dict) else []
    if summary or questions or st.session_state.notes.strip():
        story += section("Doctor preparation")
        if summary:
            story.append(en("APPOINTMENT SUMMARY", "lbl"))
            for s_ in summary:
                story += any_text(s_)
        if questions:
            story.append(en("QUESTIONS TO ASK", "lbl"))
            for i, q in enumerate(questions, 1):
                mark = "[x]" if st.session_state.checked_questions.get(q, False) else "[  ]"
                if _lang_of(q) == "ur":
                    story += urdu(f"{i}. {q}")
                else:
                    story.append(Paragraph(f"{mark} {i}. {xml_escape(_latin(q))}", S["bullet"]))
        if st.session_state.notes.strip():
            story.append(en("YOUR APPOINTMENT NOTES", "lbl"))
            for line in st.session_state.notes.splitlines():
                if line.strip():
                    story += any_text(line)

    # ---- Disclaimer ----
    story += section("Medical disclaimer")
    story.append(en(DISCLAIMER_EN, "small"))
    story += urdu(DISCLAIMER_UR)

    def page_frame(canv, doc):
        canv.saveState()
        canv.setStrokeColor(gold)
        canv.setLineWidth(1.2)
        canv.line(left_margin, page_h - 12 * mm, page_w - right_margin, page_h - 12 * mm)
        canv.setFont("Helvetica-Bold", 8.5)
        canv.setFillColor(green)
        canv.drawString(left_margin, page_h - 9.5 * mm, "MedLens AI")
        canv.setFont("Helvetica", 8)
        canv.setFillColor(grey)
        canv.drawRightString(page_w - right_margin, page_h - 9.5 * mm, "Lab Report Summary")
        canv.setStrokeColor(colors.HexColor("#c9c1a8"))
        canv.setLineWidth(0.5)
        canv.line(left_margin, 13 * mm, page_w - right_margin, 13 * mm)
        canv.drawString(left_margin, 8.5 * mm, "Educational use only - not a diagnosis. Discuss results with your doctor.")
        canv.drawRightString(page_w - right_margin, 8.5 * mm, f"Page {doc.page}")
        canv.restoreState()

    buff = BytesIO()
    doc = BaseDocTemplate(buff, pagesize=A4, leftMargin=left_margin, rightMargin=right_margin,
                          topMargin=20 * mm, bottomMargin=20 * mm, title="MedLens AI - Lab Report Summary",
                          author="MedLens AI")
    frame = Frame(left_margin, 20 * mm, avail, page_h - 40 * mm, id="main", leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=page_frame)])
    doc.build(story)
    return buff.getvalue(), notes


# ----------------------------- UI blocks -----------------------------
def dashboard_welcome():
    ui("""
    <section class="welcome-hero">
      <div class="welcome-kicker">MEDLENS AI · PERSONAL HEALTH WORKSPACE</div>
      <div class="welcome-title">Welcome Back!</div>
      <div class="welcome-subtitle">Your health insights, all in one place.</div>
    </section>
    """)


def analysis_progress(active_step):
    labels = ["Add report", "Review data", "Analyze", "Results"]
    html = '<div class="progress-wrap">'
    for idx, label in enumerate(labels, 1):
        state = 'done' if idx < active_step else ('active' if idx == active_step else '')
        status = '✓ Completed' if idx < active_step else ('● Current step' if idx == active_step else '○ Upcoming')
        html += f'<div class="progress-step {state}"><div class="progress-num">STEP {idx}</div><div class="progress-name">{label}</div><div class="progress-status">{status}</div></div>'
    html += '</div>'
    ui(html)


def empty_workspace(title, description, button_label="＋ Add a lab report"):
    ui(f"""
    <div class="card" style="text-align:center;padding:42px 24px;margin:22px 0">
      <div style="font-size:38px;color:#d7ad42;margin-bottom:8px">✧</div>
      <h3 style="margin:8px 0 10px">{esc(title)}</h3>
      <p style="max-width:560px;margin:0 auto;color:#b8c5bb;line-height:1.7">{esc(description)}</p>
    </div>""")
    if st.button(button_label, type="primary", use_container_width=True):
        go("New analysis")


def glance_card_html(test):
    """One self-contained card: name, value + unit, reference range and status all inside."""
    value_line = _value_line(test)
    return (
        '<div class="card glance-card">'
        f'<div class="g-name">{esc(str(test["Test"]))}</div>'
        f'<div class="g-value">{esc(value_line) if value_line else "—"}</div>'
        f'<div class="g-range">Lab range: {esc(_range_text(test))}</div>'
        f'{status_html(_status(test))}'
        '</div>'
    )


# ----------------------------- Render -----------------------------
page = st.session_state.page
titles = {
    "Dashboard": "Dashboard with results", "New analysis": "Add your lab report",
    "Check what was read": "Check what was read", "AI agents": "AI agents at work",
    "Your results": "Your results", "Explain this test": "Explain this test",
    "Doctor preparation": "Doctor preparation", "My reports": "My reports",
    "Profile & settings": "Profile and settings"
}
header(titles.get(page, page))
sidebar()

# Dashboard
if page == "Dashboard":
    dashboard_welcome()
    tests = current_tests()
    if not tests:
        ui("""
        <div class="card" style="text-align:center;padding:36px 24px;margin-top:14px">
          <div style="font-size:34px;color:#c69a2c;margin-bottom:10px">＋</div>
          <h3 style="margin:6px 0 8px;color:#eef4eb">No reports added</h3>
          <p style="max-width:520px;margin:0 auto;color:#c1cec3;line-height:1.75">Upload a lab report to unlock your extracted values, explanations and report tools.</p>
        </div>""")
        if st.button("＋  Add lab report", type="primary", use_container_width=True):
            go("New analysis")
    else:
        total = len(tests)
        normal = sum(_status(t) == "Normal" for t in tests)
        discuss = sum(_status(t) in ("Low", "High") for t in tests)
        cols = st.columns(4)
        metrics = [("▤", "1" if st.session_state.saved_report_id else "0", "Reports"), ("▦", str(total), "Tests in latest"), ("✓", str(normal), "Within range"), ("▱", str(discuss), "Outside range")]
        for c, (ic, n, label) in zip(cols, metrics):
            with c:
                ui(f'<div class="metric"><div class="muted">{ic}</div><div class="num">{n}</div><div>{label}</div></div>')
        ui(f'<div class="card tight"><b>Latest report at a glance</b><div class="muted">{normal} of {total} tests within supplied range. Unknown ranges are not treated as normal.</div></div>')
        lines = "".join(
            f"<div style='margin:5px 0;word-break:break-word'><b>{esc(str(t['Test']))}</b> · {esc(_value_line(t))} · {esc(_range_text(t))} · {esc(status_label(_status(t)))}</div>"
            for t in tests
        )
        ui(f'<div class="card"><b>Latest report values</b>{lines}</div>')
        st.markdown("## Your AI team")
        cols = st.columns(4)
        agents = [("▣", "Reader", "Extracts test names, values and ranges"), ("▱", "Explainer", "Explains results in simple language"), ("⚑", "Risk Flagger", "Compares values with supplied ranges"), ("♧", "Doctor-Prep", "Creates questions and a summary")]
        for c, (ic, name, desc) in zip(cols, agents):
            with c:
                ui(f'<div class="card tight"><div class="gold">{ic}</div><b>{name}</b><p class="muted">{desc}</p></div>')
        st.markdown("## Recent reports")
        if st.session_state.saved_report_id:
            ui(f'<div class="card tight"><b>{esc(st.session_state.report_name or "Latest report")}</b> · Saved in Supabase</div>')
        else:
            ui('<div class="card tight">Your completed report will appear here after it is saved.</div>')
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

# New analysis
elif page == "New analysis":
    analysis_progress(1)
    st.title("New analysis")
    st.markdown("Add your lab report to begin. The Reader Agent will extract values so you can review them before analysis.")
    ui('<div class="card" style="border:1px dashed rgba(198,154,44,.62);text-align:center;padding:22px"><b>Upload a PDF or TXT report, or paste the report text below.</b><div class="muted">Text-based PDFs are supported. Scanned/image-only PDFs may need OCR.</div></div>')
    uploaded = st.file_uploader("Choose a PDF or TXT file", type=["pdf", "txt"], label_visibility="collapsed")
    if uploaded:
        try:
            raw_bytes = uploaded.getvalue()
            if uploaded.name.lower().endswith(".pdf"):
                extracted = extract_pdf_text(raw_bytes)
            else:
                extracted = raw_bytes.decode("utf-8-sig")
            if extracted.strip():
                if st.session_state.original_file_name != uploaded.name or not st.session_state.lab_text.strip():
                    st.session_state.lab_text = extracted
                st.session_state.original_file_name = uploaded.name
                st.success("Report text loaded. Review it before continuing.")
            else:
                st.warning("No selectable text was found. This may be a scanned PDF; OCR is not enabled in this version.")
        except Exception as error:
            st.error(f"Could not read this file: {error}")
    st.write("Or paste report text below")
    st.session_state.lab_text = st.text_area("Lab report text", value=st.session_state.lab_text, height=205, label_visibility="collapsed")
    st.session_state.report_name = st.text_input("Report name", value=st.session_state.report_name, placeholder="e.g. Complete blood count")
    st.caption(f"Explanation language: {st.session_state.language} (change it in Profile & settings). Privacy: use synthetic or de-identified reports.")
    back_col, continue_col = st.columns([1, 2])
    with back_col:
        if st.button("← Back to dashboard", use_container_width=True):
            go("Dashboard")
    with continue_col:
        if st.button("Continue · Review extracted data", type="primary", use_container_width=True):
            if not st.session_state.lab_text.strip():
                st.error("Please upload a report or paste report text first.")
            else:
                try:
                    with st.spinner("Reader Agent is extracting test names, values and reference ranges..."):
                        reader_result = read_report(st.session_state.lab_text)
                    if not isinstance(reader_result, dict) or not reader_result.get("success", True):
                        raise ValueError(_first(reader_result, "message", "error", default="Reader Agent could not process this report."))
                    extracted_tests = reader_result.get("tests", [])
                    if not extracted_tests:
                        raise ValueError("Reader Agent did not find any laboratory tests in this report.")
                    st.session_state.reader_tests = extracted_tests
                    st.session_state.tests = [_to_ui_test(t) for t in extracted_tests]
                    reset_analysis()
                    go("Check what was read")
                except Exception as error:
                    st.error(f"Reader Agent error: {error}")

# Review extracted data
elif page == "Check what was read":
    analysis_progress(2)
    if not st.session_state.tests:
        st.title("Check what was read")
        empty_workspace("Nothing to review yet", "Upload or paste your report first. The Reader Agent will extract test names and values here.")
        st.stop()
    st.title("Check what was read")
    ui('<div class="card"><span class="muted">Extracted report text</span></div>')
    with st.expander("View original report text"):
        st.code(st.session_state.lab_text, language=None)
    st.markdown("**Review extracted values. Correct any reading before analysis.**")
    edited = st.data_editor(
        st.session_state.tests,
        use_container_width=True,
        hide_index=True,
        disabled=["Status"],
        column_config={
            "Test": st.column_config.TextColumn("Test name", required=True),
            "Value": st.column_config.TextColumn("Value"),
            "Unit": st.column_config.TextColumn("Unit"),
            "Reference Range": st.column_config.TextColumn("Reference range"),
            "Reported Flag": st.column_config.TextColumn("Flag printed by lab"),
            "Status": st.column_config.TextColumn("Status", help="Assigned by Risk Flagger after analysis")
        }, key="lab_editor"
    )
    st.session_state.tests = edited.to_dict("records") if hasattr(edited, "to_dict") else list(edited)
    back_col, continue_col = st.columns([1, 2])
    with back_col:
        if st.button("← Back", use_container_width=True):
            go("New analysis")
    with continue_col:
        if st.button("Continue · Analyze report", type="primary", use_container_width=True):
            valid = [t for t in st.session_state.tests if str(t.get("Test", "")).strip()]
            if not valid:
                st.error("Keep at least one test with a name.")
            else:
                st.session_state.tests = valid
                reset_analysis()
                go("AI agents")

# Run the complete agent pipeline once
elif page == "AI agents":
    analysis_progress(3)
    if not st.session_state.lab_text.strip() or not st.session_state.tests:
        st.title("Your agent team")
        empty_workspace("Your AI workspace is waiting", "Upload a report and review the Reader Agent extraction first.")
        st.stop()
    st.title("Your agent team")
    st.write(f"The four agents run on your reviewed report in **{st.session_state.language}**. Results are shown only after the pipeline returns successfully.")
    agent_specs = [("▣", "Reader", "Extracts test names, values and ranges"), ("▱", "Explainer", "Explains the test results"), ("⚑", "Risk Flagger", "Checks supplied reference ranges"), ("♧", "Doctor-Prep", "Prepares questions and a summary")]
    if not st.session_state.analysis_completed:
        cols = st.columns(4)
        for c, (ic, name, desc) in zip(cols, agent_specs):
            with c:
                ui(f'<div class="card" style="min-height:165px"><div class="gold">{ic}</div><b>{name}</b><p class="muted">{desc}</p><small>Waiting to run</small></div>')
        if st.button("Run all agents", type="primary", use_container_width=True):
            try:
                lang = st.session_state.language
                other = "Urdu" if lang == "English" else "English"
                with st.status("Running MedLens AI pipeline...", expanded=True) as status_box:
                    st.write(f"Reader · Explainer · Risk Flagger · Doctor-Prep are running in {lang}. Please wait until all finish...")
                    result = execute_pipeline(lang)
                    st.session_state.results_by_lang = {lang: result}
                    st.session_state.analysis_result = result
                    st.session_state.tests = [_to_ui_test(t) for t in result.get("tests", [])]
                    st.session_state.analysis_completed = True
                    st.session_state.analysis_error = None
                    st.write(f"Preparing the companion {other} explanation...")
                    try:
                        ensure_language(other)
                    except Exception as companion_error:
                        st.session_state.analysis_error = f"The {other} explanation could not be generated now: {companion_error}"
                    status_box.update(label="All four agents completed successfully", state="complete", expanded=False)
                try:
                    _save_completed_report()
                except Exception as save_error:
                    prior = st.session_state.analysis_error
                    msg = f"Analysis completed, but Supabase saving failed: {save_error}"
                    st.session_state.analysis_error = f"{prior} {msg}" if prior else msg
                st.rerun()
            except Exception as error:
                st.session_state.analysis_completed = False
                st.session_state.analysis_error = str(error)
                st.error(f"Pipeline failed: {error}")
        if st.session_state.analysis_error:
            st.error(st.session_state.analysis_error)
    else:
        cols = st.columns(4)
        for c, (ic, name, desc) in zip(cols, agent_specs):
            with c:
                ui(f'<div class="card" style="min-height:165px"><div class="gold">{ic}</div><b>{name}</b><p class="muted">{desc}</p><small>✓ Completed</small></div>')
        ui('<div class="card"><b>Processing overview</b><p class="muted">The pipeline returned results for all four agents. The risk status uses only reference ranges supplied in the report.</p></div>')
        if st.session_state.saved_report_id:
            st.success("Analysis completed and saved to your Supabase account.")
        if st.session_state.analysis_error:
            st.warning(st.session_state.analysis_error)
        if st.button("View results", type="primary", use_container_width=True):
            go("Your results")
    if st.button("Start a new analysis"):
        st.session_state.lab_text = ""
        st.session_state.tests = []
        st.session_state.reader_tests = []
        reset_analysis()
        st.session_state.report_name = ""
        st.session_state.original_file_name = None
        go("New analysis")

# Results (Latest Glance cards)
elif page == "Your results":
    analysis_progress(4)
    if not st.session_state.analysis_completed and not st.session_state.tests:
        st.title("Your results")
        empty_workspace("No results to display", "Your results will appear here after you run the AI agents.")
        st.stop()
    st.title("Your results")
    tests = current_tests()
    cols = st.columns(4)
    for i, test in enumerate(tests):
        with cols[i % 4]:
            ui(glance_card_html(test))
            if st.button("Explain this", key=f"explain_{i}", use_container_width=True):
                st.session_state.explain_test = test["Test"]
                go("Explain this test")
    a, b = st.columns(2)
    with a:
        if st.button("Prepare for doctor", type="primary", use_container_width=True):
            go("Doctor preparation")
    with b:
        if st.button("Open saved report", use_container_width=True):
            go("My reports")

# Structured AI explanation
elif page == "Explain this test":
    if not current_tests():
        st.title("Explain this test")
        empty_workspace("No test selected", "Add a lab report and run the agents first.")
        st.stop()
    names = [t["Test"] for t in current_tests()]
    if st.session_state.explain_test not in names:
        st.session_state.explain_test = names[0]
    chosen = st.selectbox("Choose a test", names, index=names.index(st.session_state.explain_test))
    st.session_state.explain_test = chosen
    row = next((t for t in current_tests() if t["Test"] == chosen), None)
    ui('<div class="notice">This explanation is generated from the report analysis. It is educational and is not a diagnosis.</div>')
    st.title(chosen)
    c1, c2, c3 = st.columns([1, 1, 2])
    with c1:
        if st.button("English", type="primary" if st.session_state.language == "English" else "secondary"):
            try:
                switch_language("English")
                st.rerun()
            except Exception as error:
                st.error(f"Could not generate the English explanation: {error}")
    with c2:
        if st.button("اردو", type="primary" if st.session_state.language == "Urdu" else "secondary"):
            try:
                switch_language("Urdu")
                st.rerun()
            except Exception as error:
                st.error(f"Could not generate the Urdu explanation: {error}")
    with c3:
        if row:
            ui(status_html(_status(row)))

    if row:
        ui(f"""
        <div class="card"><div class="sec-title">Test details</div>
        <div class="detail-grid">
          <div><div class="lbl">Test name</div><div class="val">{esc(str(row['Test']))}</div></div>
          <div><div class="lbl">Result / value</div><div class="val">{esc(_value_line(row) or '—')}</div></div>
          <div><div class="lbl">Reference range</div><div class="val">{esc(_range_text(row))}</div></div>
          <div><div class="lbl">Status</div><div class="val">{esc(status_label(_status(row)))}</div></div>
        </div></div>""")
    ex = explanation_for(chosen) if st.session_state.analysis_result else None
    sel = st.session_state.language
    is_ur = sel == "Urdu"
    sfx = "ur" if is_ur else "en"
    simple = ex[f"simple_{sfx}"] if ex else []
    meaning = ex[f"meaning_{sfx}"] if ex else []
    points = ex[f"points_{sfx}"] if ex else []

    # Only the selected language is shown on this page.
    if simple:
        title = "Urdu explanation · اردو وضاحت" if is_ur else "Simple explanation"
        ui(f'<div class="card"><div class="sec-title">{title}</div>{_paras_html(simple, urdu=is_ur)}</div>')
    elif st.session_state.analysis_result and st.session_state.lab_text.strip():
        if ex and (ex["simple_en"] or ex["simple_ur"]):
            other_text = "English" if is_ur else "Urdu"
            st.warning(f"No {sel} explanation is available for this test. The agent returned {other_text} text instead.")
        else:
            st.warning(f"No {sel} explanation has been generated for this test yet.")
        if st.button(f"Generate {sel} explanation again", key="gen_missing"):
            try:
                with st.spinner(f"Generating the {sel} explanation..."):
                    st.session_state.results_by_lang.pop(sel, None)
                    res = ensure_language(sel)
                    st.session_state.analysis_result = res
                st.rerun()
            except Exception as error:
                st.error(f"Could not generate the {sel} explanation: {error}")

    # What changed (based on the supplied reference range)
    if row:
        en_change, ur_change = change_summary(row)
        text = ur_change if is_ur else en_change
        ui(f'<div class="card"><div class="sec-title">What changed</div><p class="{"urdu-text" if is_ur else ""}">{esc(text)}</p></div>')

    # What it may mean
    if meaning:
        ui(f'<div class="card"><div class="sec-title">What it may mean</div>{_paras_html(meaning, urdu=is_ur)}</div>')

    # Important points / precautions + disclaimer
    disc = DISCLAIMER_UR if is_ur else DISCLAIMER_EN
    ui(f'<div class="card"><div class="sec-title">Important points</div>{_bullets_html(points, urdu=is_ur)}'
       f'<p class="disclaimer {"urdu-text" if is_ur else ""}" style="margin-top:10px">{esc(disc)}</p></div>')
    if st.button("Back to results"):
        go("Your results")

# Doctor preparation from the Doctor-Prep agent
elif page == "Doctor preparation":
    if not current_tests():
        st.title("Doctor preparation")
        empty_workspace("Doctor preparation is empty", "Run an analysis first to prepare questions based on your report.")
        st.stop()
    ui('<div class="notice">Take this page with you and discuss every result with a qualified healthcare professional.</div>')
    st.title("Doctor preparation")
    doctor = (st.session_state.analysis_result or {}).get("doctor_preparation", {})
    if isinstance(doctor, dict):
        summary = _texts(doctor.get("summary"))
        questions = _texts(doctor.get("questions"))
    else:
        summary, questions = [], []
    if summary:
        ui(f'<div class="card"><b>Appointment summary</b>{_paras_html(summary)}</div>')
    if questions:
        ui('<div class="card tight"><b>Questions to ask</b></div>')
        for i, q in enumerate(questions):
            st.session_state.checked_questions[q] = st.checkbox(q, value=st.session_state.checked_questions.get(q, False), key=f"doctor_q_{i}")
    else:
        st.info("The Doctor-Prep agent did not return questions. Run the analysis again to retry.")
    lines = "".join(
        f"<div style='margin:5px 0;word-break:break-word'>• {esc(str(t['Test']))}: {esc(_value_line(t))} (lab range: {esc(_range_text(t))}) — {esc(status_label(_status(t)))}</div>"
        for t in current_tests()
    )
    ui(f'<div class="card"><b>Observed report values</b>{lines}</div>')
    st.write("Your appointment notes")
    st.session_state.notes = st.text_area("Appointment notes", value=st.session_state.notes, height=110, label_visibility="collapsed")

    try:
        pdf_bytes, pdf_notes = build_pdf()
    except ImportError:
        pdf_bytes, pdf_notes = None, []
        st.warning("PDF export requires reportlab. Install it with: pip install reportlab")
    except Exception as error:
        pdf_bytes, pdf_notes = None, []
        st.error(f"The PDF could not be created: {error}")
    if pdf_bytes:
        st.download_button("Download PDF", data=pdf_bytes, file_name="MedLens_report.pdf",
                           mime="application/pdf", type="primary", use_container_width=True)
        for note in pdf_notes:
            st.caption(note)

# Supabase-backed report history
elif page == "My reports":
    ui('<div class="notice">Your saved reports are retrieved from your private Supabase account.</div>')
    st.title("My reports")
    search = st.text_input("Search name or date", placeholder="Search name or date")
    filt = st.selectbox("Filter reports", ["All reports", "Analysed"])
    try:
        reports = get_user_reports()
        st.session_state.supabase_reports = reports
        st.session_state.supabase_error = None
    except Exception as error:
        reports = []
        st.session_state.supabase_error = str(error)
        st.error(f"Could not retrieve reports from Supabase: {error}")
    if not reports and not st.session_state.supabase_error:
        empty_workspace("No saved reports yet", "Reports will appear here after a successful analysis is saved to Supabase.")
    for i, report in enumerate(reports):
        report_name = str(report.get("report_name") or "Untitled report")
        uploaded_at = str(report.get("uploaded_at") or "Date not available")
        searchable = (report_name + " " + uploaded_at).lower()
        if search and search.lower() not in searchable:
            continue
        a, b, c = st.columns([4, 2, 1])
        with a:
            ui(f'<div class="card tight"><b>{esc(report_name)}</b></div>')
        with b:
            ui(f'<div style="padding-top:14px;color:#bac5bb">{esc(uploaded_at[:10])}</div>')
        with c:
            if st.button("Open", key=f"report_open_{report.get('id', i)}"):
                try:
                    _load_saved_report(report["id"])
                    go("Your results")
                except Exception as error:
                    st.error(f"Could not open this report: {error}")

# Profile and settings
elif page == "Profile & settings":
    ui('<div class="notice">Choose your name and explanation language.</div>')
    st.title("Profile and settings")
    st.write("Display name")
    st.session_state.display_name = st.text_input("Display name", value=st.session_state.display_name, label_visibility="collapsed")
    st.write("Explanation language")
    st.selectbox(
        "Explanation language", LANGUAGES,
        index=LANGUAGES.index(st.session_state.language),
        key="language_widget", on_change=_on_language_change,
        label_visibility="collapsed"
    )
    st.caption(f"Current language: {st.session_state.language}. It is used by every agent in the pipeline. Reports and analysis results are stored in Supabase and protected by your existing row-level security policies.")
    if st.session_state.analysis_result and st.session_state.analysis_completed and st.session_state.lab_text.strip():
        active = normalize_language(st.session_state.analysis_result.get("language"))
        if active != st.session_state.language:
            if st.button(f"Show current report in {st.session_state.language}", type="primary"):
                try:
                    with st.spinner("Preparing the report in the selected language..."):
                        switch_language(st.session_state.language)
                    st.success("Report updated in the selected language.")
                except Exception as error:
                    st.error(f"Could not update the report: {error}")
    if st.button("Clear current workspace"):
        st.session_state.tests = []
        st.session_state.lab_text = ""
        st.session_state.reader_tests = []
        reset_analysis()
        st.session_state.notes = ""
        st.success("Current workspace cleared. Previously saved Supabase reports are not deleted.")

footer()
