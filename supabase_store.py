
from supabase import create_client
from config import SUPABASE_URL, SUPABASE_KEY


supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


def get_current_user_id():
    """Return authenticated Supabase user ID."""

    session = supabase.auth.get_session()

    if not session or not session.user:
        raise ValueError("Supabase user is not authenticated.")

    return session.user.id


def save_report(
    report_name,
    report_text,
    original_file_name=None
):
    """Save report text and metadata."""

    supabase = get_supabase_client()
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

    supabase = get_supabase_client()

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
    """Save combined explanations."""

    supabase = get_supabase_client()

    combined_text = "\n\n".join(
        f"{item['test_name']}\n{item['explanation']}"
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

    supabase = get_supabase_client()

    result = supabase.table("doctor_prep").insert({
        "report_id": report_id,
        "questions": doctor_preparation["questions"],
        "summary": doctor_preparation["summary"]
    }).execute()

    return result.data


def get_user_reports():
    """Retrieve reports belonging to the authenticated user."""

    supabase = get_supabase_client()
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
    """Retrieve a report and its saved analysis."""

    supabase = get_supabase_client()
    user_id = get_current_user_id()

    report = (
        supabase.table("reports")
        .select("*")
        .eq("id", report_id)
        .eq("user_id", user_id)
        .single()
        .execute()
    )

    tests = (
        supabase.table("test_results")
        .select("*")
        .eq("report_id", report_id)
        .execute()
    )

    explanations = (
        supabase.table("explanations")
        .select("*")
        .eq("report_id", report_id)
        .execute()
    )

    doctor_prep = (
        supabase.table("doctor_prep")
        .select("*")
        .eq("report_id", report_id)
        .execute()
    )

    return {
        "report": report.data,
        "tests": tests.data,
        "explanations": explanations.data,
        "doctor_prep": doctor_prep.data
    }
