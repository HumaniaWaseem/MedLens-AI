
import json
import re

from groq_client import generate_response


DOCTOR_PREP_SYSTEM_PROMPT = """
You are the Doctor Preparation Agent of MedLens AI.

Your task is to help users prepare for a healthcare appointment
using their actual laboratory report results.

STRICT RULES:

1. Generate questions based only on supplied report information.
2. Never diagnose a disease.
3. Never recommend medicines or treatment.
4. Do not invent symptoms, medical history, or test results.
5. Questions should help users discuss their results with a doctor.
6. Explain uncertainty when reference ranges are missing.
7. Keep the appointment summary short and factual.
8. Never claim that a particular condition is confirmed.

Return valid JSON only.

Required format:

{
    "questions": [
        "Question 1",
        "Question 2"
    ],
    "summary": "A short factual summary of the supplied results."
}
"""


def _extract_json(response_text):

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
        raise ValueError("Doctor-Prep Agent returned invalid JSON.")

    return json.loads(cleaned[start:end + 1])


def prepare_doctor_visit(tests, language="English"):

    if not isinstance(tests, list) or not tests:
        raise ValueError("At least one test result is required.")

    if language.lower() not in ["english", "urdu"]:
        raise ValueError("Language must be English or Urdu.")

    report_data = []

    for test in tests:

        report_data.append({
            "test_name": test.get("test_name"),
            "value": test.get("value"),
            "unit": test.get("unit"),
            "reference_range": test.get("reference_range"),
            "status": test.get("status", "Unknown")
        })

    user_prompt = f"""
Prepare a doctor appointment summary using these laboratory results.

Requested language: {language}

LABORATORY RESULTS:
{json.dumps(report_data, ensure_ascii=False, indent=2)}

Generate:

1. Five relevant questions to discuss with a doctor.
2. A short factual appointment summary.

Use only the supplied information.
Do not diagnose or prescribe treatment.

Return JSON only.
"""

    response = generate_response(
        system_prompt=DOCTOR_PREP_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        temperature=0.2,
        max_tokens=1500
    )

    data = _extract_json(response)

    questions = data.get("questions", [])
    summary = data.get("summary", "")

    if not isinstance(questions, list):
        raise ValueError("Questions must be a list.")

    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("Appointment summary is missing.")

    questions = [
        str(question).strip()
        for question in questions
        if isinstance(question, str) and question.strip()
    ]

    if not questions:
        raise ValueError("No doctor questions were generated.")

    return {
        "success": True,
        "language": language,
        "questions": questions[:5],
        "summary": summary.strip()
    }
