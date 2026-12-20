
import json
import re

from groq_client import generate_response


READER_SYSTEM_PROMPT = """
You are the Reader Agent of MedLens AI.

Your task is to extract laboratory test information from medical reports.

RULES:
1. Extract only information actually present in the report.
2. Never invent test names, values, units, or reference ranges.
3. Preserve the original numerical values.
4. Preserve the reference range exactly as printed.
5. If a reference range is missing, return null.
6. If a unit is missing, return null.
7. Extract Low, High, or other flags only when explicitly printed.
8. Do not diagnose or explain medical conditions.
9. Ignore patient names, addresses, phone numbers, and other personal details.
10. Return valid JSON only. No Markdown or additional text.

Required JSON structure:

{
  "tests": [
    {
      "test_name": "Hemoglobin",
      "value": "10.2",
      "unit": "g/dL",
      "reference_range": "12.0 - 16.0",
      "reported_flag": "L"
    }
  ]
}

Use null when information is not available.
If no laboratory tests are found, return an empty tests list.
"""


def _extract_json(response_text):
    """Extract JSON safely from the model response."""

    cleaned = response_text.strip()

    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE
    )

    cleaned = re.sub(r"\s*```$", "", cleaned)

    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("Reader Agent did not return valid JSON.")

    return json.loads(cleaned[start:end + 1])


def _normalize_tests(data):
    """Validate and normalize extracted test records."""

    if not isinstance(data, dict):
        raise ValueError("Invalid Reader Agent response.")

    tests = data.get("tests", [])

    if not isinstance(tests, list):
        raise ValueError("Tests must be returned as a list.")

    normalized = []

    for item in tests:

        if not isinstance(item, dict):
            continue

        test_name = item.get("test_name")
        value = item.get("value")

        if test_name is None or value is None:
            continue

        test_name = str(test_name).strip()
        value = str(value).strip()

        if not test_name or not value:
            continue

        unit = item.get("unit")
        reference_range = item.get("reference_range")
        reported_flag = item.get("reported_flag")

        normalized.append({
            "test_name": test_name,
            "value": value,
            "unit": str(unit).strip() if unit is not None else None,
            "reference_range": (
                str(reference_range).strip()
                if reference_range is not None
                else None
            ),
            "reported_flag": (
                str(reported_flag).strip()
                if reported_flag is not None
                else None
            )
        })

    return normalized


def read_report(report_text):

    """
    Read a laboratory report and extract test information.

    Returns:
        {
            "success": True,
            "tests": [...],
            "message": "..."
        }
    """

    if not isinstance(report_text, str) or not report_text.strip():
        raise ValueError("Please provide valid report text.")

    if len(report_text) > 30000:
        raise ValueError(
            "Report is too long. Maximum supported length is 30000 characters."
        )

    user_prompt = f"""
Extract all laboratory test results from the following report.

REPORT TEXT:
{report_text}

Remember:
- Do not invent missing information.
- Preserve the original reference ranges.
- Return JSON only.
"""

    response = generate_response(
        system_prompt=READER_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        temperature=0.1,
        max_tokens=3000
    )

    extracted_data = _extract_json(response)
    tests = _normalize_tests(extracted_data)

    return {
        "success": True,
        "tests": tests,
        "message": (
            f"{len(tests)} laboratory test(s) extracted successfully."
            if tests
            else "No laboratory tests were identified."
        )
    }
