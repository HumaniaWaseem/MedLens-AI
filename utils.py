
import re
import os
from datetime import datetime, timezone


def validate_report_text(report_text, max_length=30000):
    """Check that the uploaded report contains readable text."""

    if not isinstance(report_text, str):
        raise ValueError("Report must be provided as text.")

    report_text = report_text.strip()

    if not report_text:
        raise ValueError("The report is empty.")

    if len(report_text) > max_length:
        raise ValueError(
            f"Report is too large. Maximum allowed characters: {max_length}."
        )

    return report_text


def safe_filename(filename):
    """Convert a filename into a safe format."""

    filename = os.path.basename(str(filename))
    filename = re.sub(r"[^a-zA-Z0-9._-]", "_", filename)
    filename = filename.strip("._")

    return filename or "medical_report"


def normalize_language(language):
    """Allow only supported explanation languages."""

    supported_languages = ["English", "Urdu"]

    if language not in supported_languages:
        raise ValueError("Language must be English or Urdu.")

    return language


def count_risk_statuses(tests):
    """Count Low, Normal, High and Unknown results."""

    counts = {
        "Low": 0,
        "Normal": 0,
        "High": 0,
        "Unknown": 0
    }

    for test in tests:
        status = test.get("status", "Unknown")

        if status not in counts:
            status = "Unknown"

        counts[status] += 1

    return counts


def format_datetime(value=None):
    """Return a readable date and time."""

    if value is None:
        value = datetime.now(timezone.utc)

    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(
                value.replace("Z", "+00:00")
            )
        except ValueError:
            return value

    return value.strftime("%d %b %Y, %I:%M %p")


def prepare_test_summary(tests):
    """Prepare a simple summary of extracted test results."""

    summary = []

    for test in tests:
        summary.append({
            "test_name": test.get("test_name", "Unknown"),
            "value": test.get("value"),
            "unit": test.get("unit"),
            "reference_range": test.get("reference_range"),
            "status": test.get("status", "Unknown")
        })

    return summary


def validate_report_name(report_name):
    """Validate the report name before saving."""

    if not isinstance(report_name, str):
        raise ValueError("Report name must be text.")

    report_name = report_name.strip()

    if not report_name:
        raise ValueError("Please enter a report name.")

    if len(report_name) > 100:
        raise ValueError("Report name cannot exceed 100 characters.")

    return report_name
