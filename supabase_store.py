import streamlit as st
from supabase import create_client
from config import SUPABASE_URL, SUPABASE_KEY


def get_client():
    """One anonymous-signed-in client per browser session."""
    if "sb_client" not in st.session_state:
        c = create_client(SUPABASE_URL, SUPABASE_KEY)
        r = c.auth.sign_in_anonymously()
        st.session_state.sb_client = c
        st.session_state.sb_user_id = r.user.id
    return st.session_state.sb_client


class _ClientProxy:
    """Lets the old `supabase.table(...)` calls keep working unchanged."""
    def __getattr__(self, name):
        return getattr(get_client(), name)


supabase = _ClientProxy()


def get_current_user_id():
    get_client()
    return st.session_state.sb_user_id


def save_report(
    report_name,
    report_text,
    original_file_name=None
):
    """Save report text and metadata."""

    user_id = get_current_user_id()

    result = supabase.table("reports").insert({
        "user_id": user_id,
        "report_name": report_name,
        "report_text": report_text,
        "original_file_name": original_file_name
    }).execute()

    if not result.data:
        raise ValueError("Report could not be saved.")

    return result.data[0]


def save_test_results(report_id, tests):
    """Save extracted and checked test results."""

    rows = []

    for test in tests:
        rows.append({
            "report_id": report_id,
            "test_name": test.get("test_name"),
            "value": test.get("value"),
            "unit": test.get("unit"),
            "reference_range": test.get("reference_range"),
            "status": test.get("status", "Unknown")
        })

    if not rows:
        return []

    result = supabase.table("test_results").insert(
        rows
    ).execute()

    return result.data


def save_explanation(report_id, language, explanations):
    """Save generated explanations."""

    if not explanations:
        return []

    combined_text = "\n\n".join(
        f"{item.get('test_name', 'Unknown Test')}\n"
        f"{item.get('explanation', '')}"
        for item in explanations
    )

    result = supabase.table("explanations").insert({
        "report_id": report_id,
        "language": language,
        "explanation": combined_text
    }).execute()

    return result.data


def save_doctor_prep(report_id, doctor_preparation):
    """Save doctor questions and appointment summary."""

    if not doctor_preparation:
        return []

    questions = doctor_preparation.get("questions", [])
    summary = doctor_preparation.get("summary", "")

    result = supabase.table("doctor_prep").insert({
        "report_id": report_id,
        "questions": questions,
        "summary": summary
    }).execute()

    return result.data


def get_user_reports():
    """Retrieve reports belonging to the authenticated user."""

    user_id = get_current_user_id()

    result = (
        supabase.table("reports")
        .select("*")
        .eq("user_id", user_id)
        .order("uploaded_at", desc=True)
        .execute()
    )

    return result.data


def get_report_details(report_id):
    """Retrieve a report and all of its saved analysis."""

    user_id = get_current_user_id()

    # Get report
    report_result = (
        supabase.table("reports")
        .select("*")
        .eq("id", report_id)
        .eq("user_id", user_id)
        .single()
        .execute()
    )

    # Get test results
    tests_result = (
        supabase.table("test_results")
        .select("*")
        .eq("report_id", report_id)
        .execute()
    )

    # Get explanations
    explanations_result = (
        supabase.table("explanations")
        .select("*")
        .eq("report_id", report_id)
        .execute()
    )

    # Get doctor preparation
    doctor_prep_result = (
        supabase.table("doctor_prep")
        .select("*")
        .eq("report_id", report_id)
        .execute()
    )

    return {
        "report": report_result.data,
        "tests": tests_result.data,
        "explanations": explanations_result.data,
        "doctor_prep": doctor_prep_result.data
    }
