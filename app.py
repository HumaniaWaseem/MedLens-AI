import os
import re
import json
from datetime import datetime
from io import BytesIO

import streamlit as st
from groq import Groq
from supabase import create_client
from pypdf import PdfReader

# MedLens AI - single-file Streamlit app (Groq agents + Supabase storage)
# Run with: streamlit run app.py

st.set_page_config(
    page_title="MedLens AI",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------- Theme / CSS -----------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@700;800&display=swap');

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
div.stButton > button[kind="primary"] {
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
.sidebar-nav div.stButton > button {
  background:linear-gradient(110deg,#14281f,#102119)!important;color:#e5eee5!important;
  border:1px solid rgba(100,145,115,.20)!important;border-radius:13px!important;
  text-align:left!important;min-height:49px!important;margin:4px 0!important;padding:0 15px!important;
  font-size:13px!important;font-weight:700!important;letter-spacing:.1px;
  transition:all .18s ease!important;box-shadow:0 3px 10px rgba(0,0,0,.13)!important;
}
.sidebar-nav div.stButton > button:hover {
  background:linear-gradient(110deg,#1c382a,#172e22)!important;border-color:rgba(198,154,44,.52)!important;
  color:#fff!important;transform:translateX(2px);
}
.sidebar-nav .sidebar-active div.stButton > button {
  background:linear-gradient(110deg,#76570f,#4f3b0d)!important;
  color:#fff9e9!important;border:1px solid #b58a25!important;
  box-shadow:inset 3px 0 #d5ad4b,0 7px 18px rgba(0,0,0,.2)!important;
}
.sidebar-section-label {font-size:10px;letter-spacing:2.1px;color:#c69a2c;font-weight:800;padding:15px 12px 10px;}
.sidebar-divider {height:1px;background:linear-gradient(90deg,transparent,rgba(91,155,123,.34),transparent);margin:14px 5px 10px;}
.sidebar-foot {
  margin-top:24px;padding:13px 13px 12px;border:1px solid rgba(215,173,66,.18);
  border-radius:14px;background:linear-gradient(145deg,rgba(184,138,24,.10),rgba(255,255,255,.018));
}
.sidebar-foot-title {font-size:9px;letter-spacing:1.5px;color:#d7ad42;font-weight:800;}
.sidebar-foot-copy {font-size:11px;color:#b5c1b6;line-height:1.55;margin-top:6px;}
div[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {font-size:12px;}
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

@keyframes medlensFade {from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
@keyframes medlensFloat {0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
.main .block-container {animation:medlensFade .42s ease-out both;}
.card,.metric {transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease;}
.card:hover,.metric:hover {transform:translateY(-2px);border-color:rgba(198,154,44,.42);box-shadow:0 12px 28px rgba(0,0,0,.22);}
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

@media(max-width:800px){
 .block-container{padding:0 1rem 1rem;}
 .brandbar{margin-left:-1rem;margin-right:-1rem;}
 .footer{margin-left:-1rem;margin-right:-1rem;}
 .footer-cols{grid-template-columns:1fr 1fr;}
 h1{font-size:26px!important;}
}
@media(max-width:700px){.welcome-hero{padding:25px 22px}.progress-wrap{grid-template-columns:repeat(2,minmax(0,1fr));}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ----------------------------- Configuration / clients -----------------------------


def read_secret(name, default=None):
    """Read a secret from Streamlit secrets first, then environment variables."""
    try:
        value = st.secrets.get(name)
        if value:
            return str(value)
    except Exception:
        pass
    return os.getenv(name, default)


GROQ_API_KEY = read_secret("GROQ_API_KEY")
SUPABASE_URL = read_secret("SUPABASE_URL")
SUPABASE_KEY = read_secret("SUPABASE_KEY")
GROQ_MODEL = read_secret("GROQ_MODEL", "openai/gpt-oss-120b")
MAX_REPORT_CHARACTERS = 30000
MAX_FILE_SIZE = 10 * 1024 * 1024
LANGUAGES = ["English", "Urdu"]


def get_supabase():
    """One Supabase client per session, signed in anonymously."""
    if "supabase_client" not in st.session_state:
        if not SUPABASE_URL or not SUPABASE_KEY:
            raise RuntimeError("SUPABASE_URL or SUPABASE_KEY is missing from Streamlit secrets.")
        client = create_client(SUPABASE_URL, SUPABASE_KEY)
        try:
            auth_result = client.auth.sign_in_anonymously()
        except Exception as exc:
            raise RuntimeError(
                "Anonymous sign-in failed. Confirm Anonymous Sign-Ins are enabled in Supabase Auth. "
                f"Details: {exc}"
            ) from exc
        user = getattr(auth_result, "user", None)
        if not user:
            session = getattr(auth_result, "session", None)
            user = getattr(session, "user", None) if session else None
        if not user:
            raise RuntimeError("Supabase did not return an anonymous user session.")
        st.session_state.supabase_client = client
        st.session_state.supabase_user_id = user.id
    return st.session_state.supabase_client


def get_groq():
    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is missing from Streamlit secrets.")
    if "groq_client" not in st.session_state:
        st.session_state.groq_client = Groq(api_key=GROQ_API_KEY)
    return st.session_state.groq_client


def generate_response(system_prompt, user_prompt, temperature=0.2, max_tokens=1500):
    response = get_groq().chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "system", "content": system_prompt},
                  {"role": "user", "content": user_prompt}],
        temperature=temperature,
        max_completion_tokens=max_tokens,
    )
    content = response.choices[0].message.content
    return (content or "").strip()


def extract_json(response_text):
    cleaned = re.sub(r"^```(?:json)?\s*", "", response_text.strip(), flags=re.I)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start < 0 or end < start:
        raise ValueError("AI agent did not return valid JSON.")
    return json.loads(cleaned[start:end + 1])


# ----------------------------- Reader Agent -----------------------------
READER_SYSTEM_PROMPT = """You are the Reader Agent of MedLens AI.
Extract laboratory test information from supplied medical reports.
Extract only information actually present. Never invent test names, values, units,
or reference ranges. Preserve numerical values and reference ranges as printed.
Use null when unit or range is missing. Extract Low/High flags only when printed.
Ignore patient names, addresses, phone numbers and other personal details.
Return valid JSON only in this structure:
{"tests":[{"test_name":"Hemoglobin","value":"10.2","unit":"g/dL","reference_range":"12.0 - 16.0","reported_flag":"L"}]}
If no tests are found, return {"tests":[]}.
"""


def _clean(value):
    return str(value).strip() if value is not None else None


def read_report(report_text):
    if not isinstance(report_text, str) or not report_text.strip():
        raise ValueError("Please provide valid report text.")
    if len(report_text) > MAX_REPORT_CHARACTERS:
        raise ValueError("Report is too long. Maximum supported length is 30000 characters.")
    prompt = ("Extract all laboratory test results from this report. "
              f"Do not invent information. Return JSON only.\n\nREPORT TEXT:\n{report_text}")
    data = extract_json(generate_response(READER_SYSTEM_PROMPT, prompt, temperature=0.1, max_tokens=3000))
    if not isinstance(data, dict) or not isinstance(data.get("tests", []), list):
        raise ValueError("Reader Agent returned an invalid test list.")
    tests = []
    for item in data.get("tests", []):
        if not isinstance(item, dict) or item.get("test_name") is None or item.get("value") is None:
            continue
        name, value = _clean(item["test_name"]), _clean(item["value"])
        if not name or not value:
            continue
        tests.append({
            "test_name": name, "value": value,
            "unit": _clean(item.get("unit")),
            "reference_range": _clean(item.get("reference_range")),
            "reported_flag": _clean(item.get("reported_flag")),
        })
    return {"success": True, "tests": tests}


# ----------------------------- Risk Flagger Agent (pure code, no AI) -----------------------------
def extract_numeric_value(value):
    if value is None:
        return None
    match = re.search(r"-?\d+(?:\.\d+)?", str(value).replace(",", ""))
    return float(match.group()) if match else None


def extract_reference_range(reference_range):
    if not reference_range:
        return None
    text = str(reference_range).strip().lower().replace(",", "")
    match = re.search(r"(-?\d+(?:\.\d+)?)\s*(?:-|–|—|to)\s*(-?\d+(?:\.\d+)?)", text)
    if match:
        low, high = float(match.group(1)), float(match.group(2))
        return {"low": low, "high": high} if low <= high else None
    match = re.search(r"(?:less than|below|<)\s*(-?\d+(?:\.\d+)?)", text)
    if match:
        return {"low": None, "high": float(match.group(1)), "exclusive_high": True}
    match = re.search(r"(?:greater than|above|>)\s*(-?\d+(?:\.\d+)?)", text)
    if match:
        return {"low": float(match.group(1)), "high": None, "exclusive_low": True}
    return None


def flag_test(test):
    value = extract_numeric_value(test.get("value"))
    reference = extract_reference_range(test.get("reference_range"))
    if value is None or reference is None:
        return {**test, "status": "Unknown", "status_reason": "Value or supported reference range unavailable."}
    low, high = reference.get("low"), reference.get("high")
    if low is not None and (value < low or (reference.get("exclusive_low") and value == low)):
        status = "Low"
    elif high is not None and (value > high or (reference.get("exclusive_high") and value == high)):
        status = "High"
    else:
        status = "Normal"
    return {**test, "status": status, "status_reason": "Compared with the reference range provided in the report."}


def flag_all_tests(tests):
    if not isinstance(tests, list):
        raise ValueError("Tests must be provided as a list.")
    return [flag_test(test) for test in tests]


# ----------------------------- Explainer Agent -----------------------------
EXPLAINER_SYSTEM_PROMPT = """You are the Explainer Agent of MedLens AI. Explain laboratory results in simple language.
Explain only supplied information. Never diagnose or prescribe treatment. Never invent ranges.
Explain Low, Normal, High or Unknown according to supplied status. For Unknown, say there is
insufficient information for comparison. A normal result does not guarantee good health.
Mention clinical context and encourage discussion with a qualified healthcare professional.
Use the requested language and clear, simple wording.
"""

EXPLAINER_BATCH_SYSTEM_PROMPT = EXPLAINER_SYSTEM_PROMPT + """
Return valid JSON only, with no text before or after it:
{"explanations":[{"test_name":"exactly as supplied","explanation":"markdown text"}]}
"""

EXPLAIN_HEADINGS = """Write a detailed but simple explanation (about 180 to 250 words) using exactly these five markdown headings, translated into the requested language:
## What this test measures
## What your result means
## Common factors that can affect this test (general factors such as fasting, hydration, time of day)
## Important limitations
## Questions to ask your doctor
Rules: never diagnose, never say the person has a disease, never name a medicine or treatment.
If the language is Urdu, write clear, simple Urdu in Urdu script and keep test names, numbers and units as printed."""

EXPLAIN_CHUNK_SIZE = 3  # tests per Groq call (keeps detailed Urdu answers from being cut off)


def explain_test(test, language="English"):
    """Explain a single test (used on the Explain page and as a fallback)."""
    if language not in LANGUAGES:
        raise ValueError("Language must be English or Urdu.")
    prompt = f"""Explain this laboratory result in {language}.
Test: {test.get('test_name', 'Unknown test')}
Result: {test.get('value', 'Not provided')}
Unit: {test.get('unit') or 'Not provided'}
Reference range: {test.get('reference_range') or 'Not provided'}
Calculated status: {test.get('status', 'Unknown')}
{EXPLAIN_HEADINGS}"""
    explanation = generate_response(EXPLAINER_SYSTEM_PROMPT, prompt, temperature=0.2, max_tokens=3500)
    if not explanation:
        raise ValueError("Explainer Agent returned an empty response.")
    return {"test_name": test.get("test_name", "Unknown test"), "language": language,
            "status": test.get("status", "Unknown"), "explanation": explanation}


def explain_chunk(chunk, language):
    """Detailed explanations for a few tests in one Groq call; falls back to one call per test."""
    payload = [{"test_name": t.get("test_name"), "value": t.get("value"), "unit": t.get("unit"),
                "reference_range": t.get("reference_range"), "status": t.get("status", "Unknown")} for t in chunk]
    results = {}
    try:
        prompt = (f"Explain each laboratory result below in {language}.\n{EXPLAIN_HEADINGS}\n\n"
                  f"{json.dumps(payload, ensure_ascii=False, indent=1)}")
        data = extract_json(generate_response(EXPLAINER_BATCH_SYSTEM_PROMPT, prompt,
                                              temperature=0.2, max_tokens=7000))
        for item in data.get("explanations", []):
            if isinstance(item, dict) and item.get("test_name") and str(item.get("explanation", "")).strip():
                results[str(item["test_name"]).strip()] = str(item["explanation"]).strip()
    except Exception:
        results = {}
    output = []
    for t in chunk:
        name = t.get("test_name", "Unknown test")
        if name in results:
            output.append({"test_name": name, "language": language,
                           "status": t.get("status", "Unknown"), "explanation": results[name]})
        else:
            try:
                output.append(explain_test(t, language))
            except Exception:
                pass  # skipped: the user can press "Generate" for this test on the Explain page
    return output


def explain_all_tests(tests, language="English", progress=None):
    if not isinstance(tests, list):
        raise ValueError("Tests must be provided as a list.")
    if language not in LANGUAGES:
        raise ValueError("Language must be English or Urdu.")
    output = []
    for i in range(0, len(tests), EXPLAIN_CHUNK_SIZE):
        output.extend(explain_chunk(tests[i:i + EXPLAIN_CHUNK_SIZE], language))
        if progress:
            progress()
    return output


# ----------------------------- Doctor Preparation Agent -----------------------------
DOCTOR_PREP_SYSTEM_PROMPT = """You are the Doctor Preparation Agent of MedLens AI.
Generate questions and a short factual summary based only on supplied laboratory results.
Never diagnose, recommend medicines or treatment, or invent symptoms, history or test results.
Explain uncertainty if reference ranges are missing. Never claim a condition is confirmed.
Return valid JSON only: {"questions":["Question 1","Question 2"],"summary":"Short factual summary."}
"""


def prepare_doctor_visit(tests, language="English"):
    if not isinstance(tests, list) or not tests:
        raise ValueError("At least one test result is required.")
    if language not in LANGUAGES:
        raise ValueError("Language must be English or Urdu.")
    report_data = [{"test_name": t.get("test_name"), "value": t.get("value"),
                    "unit": t.get("unit"), "reference_range": t.get("reference_range"),
                    "status": t.get("status", "Unknown")} for t in tests]
    prompt = (f"Prepare six relevant doctor questions and a factual appointment summary of 4 to 6 sentences in {language}. "
              f"Use only these results; do not diagnose or prescribe.\n{json.dumps(report_data, ensure_ascii=False, indent=2)}")
    data = extract_json(generate_response(DOCTOR_PREP_SYSTEM_PROMPT, prompt, temperature=0.2, max_tokens=2500))
    questions, summary = data.get("questions", []), data.get("summary", "")
    if not isinstance(questions, list) or not isinstance(summary, str) or not summary.strip():
        raise ValueError("Doctor Preparation Agent returned incomplete information.")
    questions = [str(q).strip() for q in questions if isinstance(q, str) and q.strip()][:8]
    if not questions:
        raise ValueError("No doctor questions were generated.")
    return {"success": True, "language": language, "questions": questions, "summary": summary.strip()}


def run_analysis_pipeline(tests, progress=None):
    """Risk Flagger -> Explainer (English + Urdu) -> Doctor-Prep (English), on the reviewed tests."""
    if not tests:
        raise ValueError("No laboratory tests to analyze.")
    flagged = flag_all_tests(tests)
    chunks = -(-len(flagged) // EXPLAIN_CHUNK_SIZE)
    total_steps = chunks * 2 + 1
    done = {"n": 0}

    def tick(text):
        def inner():
            done["n"] += 1
            if progress:
                progress(min(done["n"] / total_steps, 0.99), text)
        return inner

    if progress:
        progress(0.02, "Risk Flagger checked the ranges. Explainer is writing English explanations...")
    explanations = explain_all_tests(flagged, "English", tick("Explainer is writing Urdu explanations..."))
    explanations += explain_all_tests(flagged, "Urdu", tick("Doctor-Prep is preparing your questions..."))
    doctor_prep = prepare_doctor_visit(flagged, "English")
    if progress:
        progress(1.0, "Done")
    return {"tests": flagged, "explanations": explanations, "doctor_preparation": doctor_prep}


# ----------------------------- Supabase database operations -----------------------------
def save_report_to_database(report_name, report_text, original_file_name, analysis):
    sb = get_supabase()
    user_id = st.session_state.supabase_user_id
    inserted = sb.table("reports").insert({
        "user_id": user_id, "report_name": report_name,
        "report_text": report_text, "original_file_name": original_file_name,
    }).execute()
    if not inserted.data:
        raise RuntimeError("Report could not be saved to Supabase.")
    report_id = inserted.data[0]["id"]
    rows = [{"report_id": report_id, "test_name": t.get("test_name"), "value": t.get("value"),
             "unit": t.get("unit"), "reference_range": t.get("reference_range"),
             "status": t.get("status", "Unknown")} for t in analysis["tests"]]
    if rows:
        sb.table("test_results").insert(rows).execute()
    explanations = analysis.get("explanations", [])
    by_language = {}
    for x in explanations:
        by_language.setdefault(x.get("language", "English"), []).append(
            {"test_name": x["test_name"], "explanation": x["explanation"]})
    for lang, items in by_language.items():
        # Stored as JSON text (one row per language) so each test's explanation can be found again later.
        sb.table("explanations").insert({"report_id": report_id, "language": lang,
                                         "explanation": json.dumps(items, ensure_ascii=False)}).execute()
    prep = analysis.get("doctor_preparation", {})
    if prep:
        sb.table("doctor_prep").insert({"report_id": report_id, "questions": prep.get("questions", []),
                                        "summary": prep.get("summary", "")}).execute()
    return inserted.data[0]


def load_user_reports():
    sb = get_supabase()
    return (sb.table("reports").select("*")
            .eq("user_id", st.session_state.supabase_user_id)
            .order("uploaded_at", desc=True).execute().data or [])


def unpack_explanations(rows):
    """Turn stored explanation rows back into a flat list of per-test explanations."""
    items = []
    for row in rows:
        try:
            parsed = json.loads(row.get("explanation") or "")
        except Exception:
            continue  # old rows saved in the previous combined-text format are skipped
        if isinstance(parsed, list):
            for x in parsed:
                if isinstance(x, dict) and x.get("test_name"):
                    items.append({"test_name": x["test_name"], "language": row.get("language", "English"),
                                  "explanation": x.get("explanation", "")})
    return items


def load_report_into_session(report):
    sb = get_supabase()
    rid = report["id"]
    tests = sb.table("test_results").select("*").eq("report_id", rid).execute().data or []
    expl = sb.table("explanations").select("*").eq("report_id", rid).execute().data or []
    prep = sb.table("doctor_prep").select("*").eq("report_id", rid).execute().data or []
    st.session_state.tests = [{"test_name": x.get("test_name"), "value": x.get("value"), "unit": x.get("unit"),
                               "reference_range": x.get("reference_range"), "status": x.get("status", "Unknown")}
                              for x in tests]
    st.session_state.lab_text = report.get("report_text", "") or ""
    st.session_state.file_name = report.get("original_file_name")
    st.session_state.active_report = report
    st.session_state.explanations = unpack_explanations(expl)
    st.session_state.doctor_preparation = prep[0] if prep else {}
    st.session_state.checked_questions = {}


# ----------------------------- Helpers -----------------------------
def extract_report_text(uploaded_file):
    if uploaded_file is None:
        raise ValueError("Please upload a report file.")
    data = uploaded_file.getvalue()
    if len(data) > MAX_FILE_SIZE:
        raise ValueError("File size exceeds the 10 MB limit.")
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")
        text = "\n".join((p.extract_text() or "") for p in reader.pages).strip()
        if not text:
            raise ValueError("No readable text found. This PDF may be scanned or image-based.")
    elif name.endswith(".txt"):
        try:
            text = data.decode("utf-8-sig").strip()
        except UnicodeDecodeError:
            text = data.decode("latin-1").strip()
    else:
        raise ValueError("Only PDF and TXT files are supported.")
    if not text:
        raise ValueError("No readable report text was found.")
    if len(text) > MAX_REPORT_CHARACTERS:
        raise ValueError("Report is too long. Maximum supported length is 30000 characters.")
    return text


def format_date(value):
    if not value:
        return ""
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).strftime("%d %b %Y, %H:%M")
    except Exception:
        return str(value)[:16]


def status_html(status):
    label = "Within supplied range" if status == "Normal" else status
    return f'<span class="status {"ok" if status == "Normal" else ""}">{label}</span>'


def current_tests():
    return st.session_state.get("tests", [])


def go(page):
    st.session_state.page = page
    st.rerun()


def logo():
    st.markdown("""<div class="brand"><div class="brand-mark">⌕</div>
      <div>Med<span style="color:#e6bd52">Lens</span> <em>AI</em>
      <small>Your personal lab report assistant</small></div></div>""", unsafe_allow_html=True)


def header(page_title):
    st.markdown('<div class="brandbar">', unsafe_allow_html=True)
    left, right = st.columns([7, 2])
    with left:
        st.markdown(f"<div class='page-context'>{page_title}</div>", unsafe_allow_html=True)
    with right:
        if st.button("＋  New analysis", key="header_new", use_container_width=True):
            go("New analysis")
    st.markdown('</div>', unsafe_allow_html=True)


def nav_button(p, icon):
    active = st.session_state.page == p
    st.markdown('<div class="sidebar-active">' if active else '<div>', unsafe_allow_html=True)
    if st.button(f"{icon}   {p}", key="nav_" + p, use_container_width=True,
                 type="primary" if active else "secondary"):
        go(p)
    st.markdown("</div>", unsafe_allow_html=True)


def sidebar():
    with st.sidebar:
        logo()
        st.markdown("<div class='sidebar-section-label'>WORKSPACE</div>", unsafe_allow_html=True)
        st.markdown("<div class='sidebar-nav'>", unsafe_allow_html=True)
        for p, ic in [("Dashboard", "⌂"), ("New analysis", "＋"), ("My reports", "▤"), ("AI agents", "✧")]:
            nav_button(p, ic)
        if st.session_state.tests or st.session_state.reports:
            st.markdown("<div class='sidebar-divider'></div><div class='sidebar-section-label'>REPORT TOOLS</div>",
                        unsafe_allow_html=True)
            for p, ic in [("Check what was read", "▧"), ("Your results", "◈"),
                          ("Explain this test", "◎"), ("Doctor preparation", "♡")]:
                nav_button(p, ic)
        st.markdown("<div class='sidebar-divider'></div><div class='sidebar-section-label'>ACCOUNT</div>",
                    unsafe_allow_html=True)
        nav_button("Profile & settings", "⚙")
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("""<div class="sidebar-foot"><div class="sidebar-foot-title">MEDLENS AI · PRIVATE WORKSPACE</div>
          <div class="sidebar-foot-copy">Your reports and helpful tools, together in one calm space.</div>
          <div style="font-size:10px;color:#87988b;margin-top:8px">Education only · Not a diagnosis</div></div>""",
                    unsafe_allow_html=True)


def footer():
    st.markdown("""<div class="footer"><div class="footer-cols">
      <div><b>⌕ &nbsp; MedLens <span class="gold">AI</span></b><span>Helping you walk into your doctor's visit prepared.</span></div>
      <div><b>Explore</b><span>Dashboard</span><span>New analysis</span><span>My reports</span></div>
      <div><b>Help and privacy</b><span>How the agents work</span><span>Privacy and settings</span></div>
      <div><b>Safety first</b><span>Education only. No diagnosis or medicine advice. Discuss every result with a qualified healthcare professional.</span></div>
      </div><div class="big-brand">Med<span style="color:rgba(196,145,16,.24)">Lens</span></div>
      <hr><div class="small-caption">© 2026 MedLens AI. Educational support, not a diagnosis.</div></div>""",
                unsafe_allow_html=True)


def analysis_progress(active_step):
    labels = ["Add report", "Review data", "Analyze", "Results"]
    html = '<div class="progress-wrap">'
    for idx, label in enumerate(labels, 1):
        state = 'done' if idx < active_step else ('active' if idx == active_step else '')
        status = '✓ Completed' if idx < active_step else ('● Current step' if idx == active_step else '○ Upcoming')
        html += (f'<div class="progress-step {state}"><div class="progress-num">STEP {idx}</div>'
                 f'<div class="progress-name">{label}</div><div class="progress-status">{status}</div></div>')
    st.markdown(html + '</div>', unsafe_allow_html=True)


def empty_workspace(title, description):
    st.markdown(f"""<div class="card" style="text-align:center;padding:42px 24px;margin:22px 0">
      <div style="font-size:38px;color:#d7ad42;margin-bottom:8px">✧</div><h3 style="margin:8px 0 10px">{title}</h3>
      <p style="max-width:560px;margin:0 auto;color:#b8c5bb;line-height:1.7">{description}</p></div>""",
                unsafe_allow_html=True)
    if st.button("＋ Add a lab report", type="primary", use_container_width=True):
        go("New analysis")


def dashboard_welcome():
    st.markdown("""<section class="welcome-hero"><div class="welcome-kicker">MEDLENS AI · PERSONAL HEALTH WORKSPACE</div>
      <div class="welcome-title">Welcome Back!</div><div class="welcome-subtitle">Your health insights, all in one place.</div></section>""",
                unsafe_allow_html=True)


def render_explanation(text, language):
    if language == "Urdu":
        st.markdown(f"<div dir='rtl' style='text-align:right;line-height:2'>\n\n{text}\n\n</div>",
                    unsafe_allow_html=True)
    else:
        st.markdown(text)


def build_pdf(tests, explanations, prep, checked, notes):
    """Full English PDF: results table, doctor summary and questions, notes, detailed explanations."""
    from xml.sax.saxutils import escape
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

    def safe(text):  # the built-in PDF font cannot print Urdu, so unsupported characters become "?"
        return str(text if text is not None else "").encode("cp1252", "replace").decode("cp1252")

    def fmt(text):
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(safe(text)))

    base = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=base["Title"], fontName="Helvetica-Bold", fontSize=20,
                           textColor=colors.HexColor("#1b3429"), alignment=0, spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=13,
                        textColor=colors.HexColor("#73520c"), spaceBefore=14, spaceAfter=6)
    h3 = ParagraphStyle("h3", parent=base["Heading3"], fontName="Helvetica-Bold", fontSize=11,
                        textColor=colors.HexColor("#1b3429"), spaceBefore=8, spaceAfter=3)
    body = ParagraphStyle("b", parent=base["BodyText"], fontName="Helvetica", fontSize=10, leading=14)
    bullet = ParagraphStyle("bl", parent=body, leftIndent=12)
    small = ParagraphStyle("s", parent=body, fontSize=8.5, textColor=colors.HexColor("#555555"))
    cell = ParagraphStyle("c", parent=body, fontSize=9, leading=12)

    story = [Paragraph("MedLens AI - Lab report summary", title),
             Paragraph(f"Generated {datetime.now().strftime('%d %b %Y')}. Educational information only. "
                       "This is not a diagnosis. Please discuss every result with a qualified healthcare professional.", small),
             Paragraph("Your results", h2)]

    rows = [[Paragraph("<b>Test</b>", cell), Paragraph("<b>Result</b>", cell),
             Paragraph("<b>Reference range</b>", cell), Paragraph("<b>Status</b>", cell)]]
    for t in tests:
        rows.append([Paragraph(fmt(t.get("test_name")), cell),
                     Paragraph(fmt(f"{t.get('value')} {t.get('unit') or ''}"), cell),
                     Paragraph(fmt(t.get("reference_range") or "Not provided"), cell),
                     Paragraph(fmt(t.get("status", "Unknown")), cell)])
    table = Table(rows, colWidths=[58 * mm, 38 * mm, 44 * mm, 30 * mm], repeatRows=1)
    style = [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e9e2c8")),
             ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#b9b39a")),
             ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
             ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]
    for i, t in enumerate(tests, 1):
        if t.get("status") in ("Low", "High"):
            style.append(("BACKGROUND", (3, i), (3, i), colors.HexColor("#f6d9d3")))
        elif t.get("status") == "Normal":
            style.append(("BACKGROUND", (3, i), (3, i), colors.HexColor("#d7ecdf")))
    table.setStyle(TableStyle(style))
    story.append(table)

    prep = prep or {}
    if prep.get("summary"):
        story += [Paragraph("Appointment summary", h2), Paragraph(fmt(prep["summary"]), body)]
    if prep.get("questions"):
        story.append(Paragraph("Questions to ask your doctor", h2))
        for q in prep["questions"]:
            mark = "[x]" if (checked or {}).get(q) else "[ ]"
            story.append(Paragraph(fmt(f"{mark} {q}"), bullet))
    if (notes or "").strip():
        story += [Paragraph("Your appointment notes", h2),
                  Paragraph("<br/>".join(fmt(line) for line in notes.splitlines()), body)]

    english = {x["test_name"]: x["explanation"] for x in (explanations or []) if x.get("language") == "English"}
    if english:
        story.append(Paragraph("Detailed explanations (English)", h2))
        for t in tests:
            text = english.get(t.get("test_name"))
            if not text:
                continue
            story.append(Paragraph(fmt(f"{t.get('test_name')}: {t.get('value')} {t.get('unit') or ''}"), h3))
            for line in text.splitlines():
                line = line.strip()
                if not line:
                    continue
                if line.startswith("#"):
                    story.append(Paragraph(f"<b>{fmt(line.lstrip('# ').strip())}</b>", ParagraphStyle(
                        "hh", parent=body, spaceBefore=5, textColor=colors.HexColor("#73520c"))))
                elif line[:2] in ("- ", "* "):
                    story.append(Paragraph("&bull; " + fmt(line[2:]), bullet))
                else:
                    story.append(Paragraph(fmt(line), body))
        story += [Spacer(1, 6), Paragraph("Urdu explanations are available inside the MedLens AI app.", small)]

    def footer_fn(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#777777"))
        canvas.drawString(18 * mm, 10 * mm, "MedLens AI - educational support, not a diagnosis")
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
        canvas.restoreState()

    buff = BytesIO()
    SimpleDocTemplate(buff, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                      bottomMargin=18 * mm, title="MedLens AI report").build(
        story, onFirstPage=footer_fn, onLaterPages=footer_fn)
    return buff.getvalue()


def pdf_download_button(label, key):
    try:
        data = build_pdf(current_tests(), st.session_state.explanations, st.session_state.doctor_preparation,
                         st.session_state.checked_questions, st.session_state.notes)
        st.download_button(label, data=data, file_name="MedLens_report.pdf", mime="application/pdf",
                           use_container_width=True, key=key)
    except Exception as exc:
        st.warning(f"PDF export unavailable: {exc}")


# ----------------------------- Session initialization -----------------------------
DEFAULTS = {"page": "Dashboard", "lab_text": "", "file_name": None, "last_uploaded": None, "tests": [],
            "explanations": [], "doctor_preparation": {}, "reports": [], "active_report": None,
            "display_name": "Guest", "language": "English", "checked_questions": {},
            "notes": "", "explain_test": "", "flash": None, "auth_error": None}
for _key, _value in DEFAULTS.items():
    if _key not in st.session_state:
        st.session_state[_key] = _value

# Anonymous Supabase identity is created automatically; no login/signup screen.
try:
    get_supabase()
    st.session_state.auth_error = None
    if "reports_loaded" not in st.session_state:
        st.session_state.reports = load_user_reports()
        st.session_state.reports_loaded = True
except Exception as auth_exc:
    st.session_state.auth_error = str(auth_exc)

page = st.session_state.page
TITLES = {"Dashboard": "Dashboard", "New analysis": "Add your lab report",
          "Check what was read": "Check what was read", "AI agents": "AI agents at work",
          "Your results": "Your results", "Explain this test": "Explain this test",
          "Doctor preparation": "Doctor preparation", "My reports": "My reports",
          "Profile & settings": "Profile and settings"}
header(TITLES.get(page, page))
sidebar()

if st.session_state.auth_error:
    st.warning("Supabase anonymous session is not ready. Check your Supabase URL/key and that Anonymous "
               "Sign-Ins are enabled. Saving and report history are unavailable until connected.")
    with st.expander("Connection details"):
        st.code(st.session_state.auth_error)

# ----------------------------- Pages -----------------------------
if page == "Dashboard":
    dashboard_welcome()
    tests = current_tests()
    if not tests:
        st.markdown("""<div class="card" style="text-align:center;padding:36px 24px;margin-top:14px">
          <div style="font-size:34px;color:#c69a2c;margin-bottom:10px">＋</div><h3>No reports added</h3>
          <p style="max-width:520px;margin:0 auto;color:#c1cec3;line-height:1.75">Upload a lab report to unlock your extracted values, explanations and report tools.</p></div>""",
                    unsafe_allow_html=True)
        if st.button("＋  Add lab report", type="primary", use_container_width=True):
            go("New analysis")
    else:
        total = len(tests)
        normal = sum(t.get("status") == "Normal" for t in tests)
        metrics = [("▤", str(len(st.session_state.reports)), "Reports"), ("▦", str(total), "Tests in latest"),
                   ("✓", str(normal), "Within range"), ("▱", str(total - normal), "To discuss")]
        for c, (ic, number, label) in zip(st.columns(4), metrics):
            with c:
                st.markdown(f'<div class="metric"><div class="muted">{ic}</div><div class="num">{number}</div><div>{label}</div></div>',
                            unsafe_allow_html=True)
        st.markdown(f'<div class="card tight"><b>Latest report at a glance</b><div class="muted">{normal} of {total} tests within supplied range</div></div>',
                    unsafe_allow_html=True)
        st.markdown("**Latest report values**")
        for t in tests:
            st.markdown(f'<div class="card tight"><b>{t.get("test_name")}</b> &nbsp; {t.get("value")} {t.get("unit") or ""} &nbsp; {status_html(t.get("status", "Unknown"))}<div class="muted">Reference range: {t.get("reference_range") or "Not provided"}</div></div>',
                        unsafe_allow_html=True)
        st.markdown("## Your AI team")
        agents = [("▣", "Reader", "Extracts test names, values and ranges"),
                  ("▱", "Explainer", "Explains in simple English and Urdu"),
                  ("⚑", "Risk Flagger", "Compares values with supplied ranges"),
                  ("♧", "Doctor-Prep", "Writes questions and a summary")]
        for c, (ic, name, desc) in zip(st.columns(4), agents):
            with c:
                st.markdown(f'<div class="card tight"><div class="gold">{ic}</div><b>{name}</b><p class="muted">{desc}</p></div>',
                            unsafe_allow_html=True)
        if st.button("View results", type="primary"):
            go("Your results")
    st.markdown("## Recent reports")
    if not st.session_state.reports:
        st.markdown('<div class="card tight">No saved reports yet.</div>', unsafe_allow_html=True)
    for i, report in enumerate(st.session_state.reports[:4]):
        a, b = st.columns([5, 1])
        with a:
            st.markdown(f'<div class="card tight"><b>{report.get("report_name", "Medical report")}</b> &nbsp; <span class="muted">{format_date(report.get("uploaded_at"))}</span></div>',
                        unsafe_allow_html=True)
        with b:
            if st.button("Open", key=f"dash_open_{i}"):
                try:
                    load_report_into_session(report)
                    go("Your results")
                except Exception as exc:
                    st.error(f"Could not open report: {exc}")

elif page == "New analysis":
    analysis_progress(1)
    st.title("New analysis")
    st.markdown("Add your lab report to begin. We will extract the values so you can review them before viewing results.")
    st.markdown('<div class="card" style="border:1px dashed rgba(198,154,44,.62);text-align:center;padding:22px">**Upload a PDF or TXT report, or paste the report text below.**<div class="muted">Text-based PDFs are supported. Scanned/image-only PDFs may need OCR.</div></div>',
                unsafe_allow_html=True)

    # The text area's own state lives in "lab_text_input". Streamlit deletes a widget's state when you
    # leave the page, so we restore it from the permanent "lab_text" before drawing the widget.
    if "lab_text_input" not in st.session_state:
        st.session_state["lab_text_input"] = st.session_state.lab_text

    uploaded = st.file_uploader("Choose a PDF or TXT file", type=["pdf", "txt"], label_visibility="collapsed")
    upload_id = f"{uploaded.name}:{uploaded.size}" if uploaded else None
    if uploaded and st.session_state.last_uploaded != upload_id:
        try:
            st.session_state["lab_text_input"] = extract_report_text(uploaded)  # set BEFORE the text area is drawn
            st.session_state.file_name = uploaded.name
            st.session_state.last_uploaded = upload_id
            st.success("Report text extracted. Please review it below.")
        except Exception as exc:
            st.session_state.last_uploaded = None
            st.error(f"Could not read this file: {exc}")

    st.write("Or paste the report text below.")
    st.text_area("Lab report text", height=205, label_visibility="collapsed", key="lab_text_input")
    st.session_state.lab_text = st.session_state["lab_text_input"]  # keep a permanent copy
    st.caption("Privacy: use demo or de-identified reports. Anonymous Supabase authentication is used; no account form is required.")

    a, b = st.columns([1, 2])
    with a:
        if st.button("← Back to dashboard", use_container_width=True):
            go("Dashboard")
    with b:
        if st.button("Continue · Review extracted data", type="primary", use_container_width=True):
            if not st.session_state.lab_text.strip():
                st.error("Please upload or paste a report first.")
            else:
                try:
                    with st.spinner("Reader Agent is extracting the laboratory results..."):
                        reader_data = read_report(st.session_state.lab_text)
                    st.session_state.tests = reader_data["tests"]
                    st.session_state.explanations = []
                    st.session_state.doctor_preparation = {}
                    st.session_state.checked_questions = {}
                    st.session_state.active_report = None
                    if not st.session_state.tests:
                        st.error("No laboratory tests could be extracted. Check the report text.")
                    else:
                        go("Check what was read")
                except Exception as exc:
                    st.error(f"Reader Agent could not process this report: {exc}")

elif page == "Check what was read":
    analysis_progress(2)
    st.title("Check what was read")
    if not current_tests():
        empty_workspace("Nothing to review yet", "Upload or paste your own report first. Extracted test names and values will appear here.")
    else:
        st.markdown('<div class="card"><span class="muted">Extracted report text</span></div>', unsafe_allow_html=True)
        st.code(st.session_state.lab_text, language=None)
        st.markdown("**Review extracted values** (you can edit, add or delete rows)")
        editor_rows = [{"Test": t.get("test_name", ""), "Value": str(t.get("value", "")),
                        "Unit": t.get("unit") or "", "Reference range": t.get("reference_range") or ""}
                       for t in st.session_state.tests]
        edited = st.data_editor(editor_rows, num_rows="dynamic", use_container_width=True,
                                hide_index=True, key="review_editor")
        if st.button("Continue · Analyze report", type="primary", use_container_width=True):
            cleaned = []
            for r in edited:
                test_name, value = str(r.get("Test") or "").strip(), str(r.get("Value") or "").strip()
                if test_name and value:
                    cleaned.append({"test_name": test_name, "value": value,
                                    "unit": (r.get("Unit") or "").strip() or None,
                                    "reference_range": (r.get("Reference range") or "").strip() or None})
            if cleaned:
                st.session_state.tests = cleaned
                go("AI agents")
            else:
                st.error("Add at least one test first.")

elif page == "AI agents":
    analysis_progress(3)
    st.title("Your agent team")
    st.write("Your report is processed by four agents. Range checks use only the reference intervals supplied in your report.")
    agents = [("▣", "Reader", "Extracts report values"), ("▱", "Explainer", "Explains each result"),
              ("⚑", "Risk Flagger", "Checks supplied ranges"), ("♧", "Doctor-Prep", "Prepares doctor questions")]
    for c, (ic, name, desc) in zip(st.columns(4), agents):
        with c:
            st.markdown(f'<div class="card" style="min-height:175px"><div class="gold">{ic}</div><b>{name}</b><p class="muted">{desc}</p><small>Ready</small></div>',
                        unsafe_allow_html=True)
    st.markdown('<div class="card"><b>Processing overview</b><p class="muted">The agents work from the values you reviewed. Missing reference ranges are marked Unknown; the system does not diagnose.</p></div>',
                unsafe_allow_html=True)
    if not current_tests():
        empty_workspace("Nothing to analyze yet", "Add a report and review its values first.")
    else:
        st.markdown('<div class="notice">The Explainer writes detailed explanations in <b>English and Urdu</b>. Doctor preparation is written in <b>English</b>. This can take a minute or two.</div>', unsafe_allow_html=True)
        report_name = st.text_input("Report name", value=f"Lab report · {datetime.now().strftime('%d %b %Y')}", max_chars=100)
        if st.button("Run all agents · Save report", type="primary", use_container_width=True):
            try:
                bar = st.progress(0.0, text="Starting the agents...")
                analysis = run_analysis_pipeline(current_tests(), lambda frac, text: bar.progress(frac, text=text))
                bar.empty()
                st.session_state.tests = analysis["tests"]
                st.session_state.explanations = analysis["explanations"]
                st.session_state.doctor_preparation = analysis["doctor_preparation"]
                st.session_state.checked_questions = {}
                try:
                    with st.spinner("Saving your report..."):
                        saved = save_report_to_database(report_name.strip() or "Medical report",
                                                        st.session_state.lab_text, st.session_state.file_name, analysis)
                    st.session_state.active_report = saved
                    st.session_state.reports = load_user_reports()
                    st.session_state.flash = ("success", "Analysis completed and report saved securely.")
                except Exception as save_exc:
                    st.session_state.flash = ("warning", f"Analysis finished, but the report could not be saved: {save_exc}")
                go("Your results")
            except Exception as exc:
                st.error(f"Analysis failed: {exc}")

elif page == "Your results":
    analysis_progress(4)
    st.title("Your results")
    if st.session_state.flash:
        kind, message = st.session_state.flash
        getattr(st, kind)(message)
        st.session_state.flash = None
    tests = current_tests()
    if not tests:
        empty_workspace("No results to display", "Your results will appear here after you upload a report and review its extracted values.")
    elif not any("status" in t for t in tests):
        empty_workspace("Report not analyzed yet", "Run the agents first to see results and statuses.")
    else:
        counts = {s: sum(t.get("status", "Unknown") == s for t in tests) for s in ["Low", "Normal", "High", "Unknown"]}
        for c, (label, count) in zip(st.columns(4), counts.items()):
            with c:
                st.markdown(f'<div class="metric"><div class="num">{count}</div><div>{label}</div></div>', unsafe_allow_html=True)
        for i, test in enumerate(tests):
            st.markdown(f'<div class="card"><b>{test.get("test_name")}</b><h3>{test.get("value")} {test.get("unit") or ""}</h3><p class="muted">Lab range: {test.get("reference_range") or "Not provided"}</p>{status_html(test.get("status", "Unknown"))}<p class="muted">{test.get("status_reason", "")}</p></div>',
                        unsafe_allow_html=True)
            if st.button("Explain this", key=f"explain_{i}", use_container_width=True):
                st.session_state.explain_test = test.get("test_name")
                go("Explain this test")
        a, b = st.columns(2)
        with a:
            if st.button("Prepare for doctor", type="primary", use_container_width=True):
                go("Doctor preparation")
        with b:
            pdf_download_button("Download PDF report", "pdf_results")

elif page == "Explain this test":
    tests = current_tests()
    if not tests:
        st.title("Explain this test")
        empty_workspace("No test selected", "Add a lab report first.")
    else:
        names = [t.get("test_name") for t in tests]
        chosen = st.session_state.explain_test if st.session_state.explain_test in names else names[0]
        chosen = st.selectbox("Choose a test", names, index=names.index(chosen))
        st.session_state.explain_test = chosen
        row = next(t for t in tests if t.get("test_name") == chosen)
        st.title(chosen)
        c1, c2, c3 = st.columns([1, 1, 2])
        with c1:
            if st.button("English"):
                st.session_state.language = "English"
                st.rerun()
        with c2:
            if st.button("اردو"):
                st.session_state.language = "Urdu"
                st.rerun()
        with c3:
            st.markdown(status_html(row.get("status", "Unknown")), unsafe_allow_html=True)
        language = st.session_state.language
        explanation = next((x for x in st.session_state.explanations
                            if x.get("test_name") == chosen and x.get("language") == language), None)
        if explanation:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            render_explanation(explanation.get("explanation", ""), language)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info(f"No {language} explanation yet for this test.")
            if st.button(f"Generate {language} explanation", type="primary"):
                try:
                    with st.spinner("Explainer Agent is preparing a clear explanation..."):
                        new_item = explain_test(row, language)
                    st.session_state.explanations.append(new_item)
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not generate explanation: {exc}")
        st.caption("Educational information only. Laboratory results must be interpreted with your clinical context by a qualified healthcare professional.")
        if st.button("Back to results"):
            go("Your results")

elif page == "Doctor preparation":
    tests = current_tests()
    if not tests:
        st.title("Doctor preparation")
        empty_workspace("Doctor preparation is empty", "After you add a report, this page will help prepare questions and appointment notes based on your own results.")
    else:
        st.markdown('<div class="notice">Take this page with you and tick each question as you ask it.</div>', unsafe_allow_html=True)
        st.title("Doctor preparation")
        prep = st.session_state.doctor_preparation or {}
        questions = prep.get("questions", []) or []
        if not questions:
            if st.button("Generate doctor questions", type="primary"):
                try:
                    with st.spinner("Doctor Preparation Agent is preparing your appointment notes..."):
                        st.session_state.doctor_preparation = prepare_doctor_visit(flag_all_tests(tests), "English")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not prepare doctor questions: {exc}")
        else:
            st.markdown("**Questions to ask**")
            for i, question in enumerate(questions):
                st.session_state.checked_questions[question] = st.checkbox(
                    question, value=st.session_state.checked_questions.get(question, False), key=f"doctor_q_{i}")
            st.markdown("**Appointment summary**")
            st.write(prep.get("summary", ""))
        st.markdown("**Observations**")
        for t in tests:
            st.markdown(f"• {t.get('test_name')}: {t.get('value')} {t.get('unit') or ''} (range {t.get('reference_range') or 'not provided'}) &nbsp; {status_html(t.get('status', 'Unknown'))}",
                        unsafe_allow_html=True)
        st.write("Your appointment notes")
        if "notes_input" not in st.session_state:
            st.session_state["notes_input"] = st.session_state.notes
        st.text_area("Appointment notes", height=110, label_visibility="collapsed", key="notes_input")
        st.session_state.notes = st.session_state["notes_input"]
        st.caption("The PDF is in English and includes your results, doctor summary, questions, notes and the detailed explanations.")
        pdf_download_button("Download PDF", "pdf_doctor")

elif page == "My reports":
    st.markdown('<div class="notice">Keep old reports to show your doctor what changed.</div>', unsafe_allow_html=True)
    st.title("My reports")
    search = st.text_input("Search name or date", placeholder="Search name or date")
    reports = st.session_state.reports
    if not reports:
        empty_workspace("No saved reports yet", "Reports you add and save will appear here. Nothing has been preloaded.")
    for i, report in enumerate(reports):
        name = report.get("report_name", "Medical report")
        date = format_date(report.get("uploaded_at"))
        if search and search.lower() not in f"{name} {date}".lower():
            continue
        a, b, c = st.columns([4, 2, 1])
        with a:
            st.markdown(f'<div class="card tight"><b>{name}</b></div>', unsafe_allow_html=True)
        with b:
            st.markdown(f'<div style="padding-top:14px;color:#bac5bb">{date}</div>', unsafe_allow_html=True)
        with c:
            if st.button("Open", key=f"report_open_{i}"):
                try:
                    load_report_into_session(report)
                    go("Your results")
                except Exception as exc:
                    st.error(f"Could not open report: {exc}")

elif page == "Profile & settings":
    st.markdown('<div class="notice">Choose your name and explanation language.</div>', unsafe_allow_html=True)
    st.title("Profile and settings")
    st.write("Display name")
    st.session_state.display_name = st.text_input("Display name", value=st.session_state.display_name, label_visibility="collapsed")
    st.write("Explanation language")
    st.session_state.language = st.selectbox("Explanation language", LANGUAGES,
                                             index=LANGUAGES.index(st.session_state.language),
                                             label_visibility="collapsed", key="settings_language")
    st.caption("Your workspace uses an anonymous Supabase session. No email/password login or signup is required.")
    if st.button("Refresh my reports"):
        try:
            st.session_state.reports = load_user_reports()
            st.success("Reports refreshed from Supabase.")
        except Exception as exc:
            st.error(f"Could not refresh reports: {exc}")

footer()
