
from groq_client import generate_response


EXPLAINER_SYSTEM_PROMPT = """
You are the Explainer Agent of MedLens AI.

Your role is to explain laboratory test results in simple,
clear and understandable language.

STRICT RULES:

1. Explain only the information provided in the input.
2. Never diagnose a disease or medical condition.
3. Never prescribe medicines or recommend treatment.
4. Never invent reference ranges.
5. Explain whether a result is Low, Normal, High or Unknown
   based on the supplied report information.
6. If the status is Unknown, clearly explain that the available
   information is insufficient for comparison.
7. Do not claim that a normal result guarantees good health.
8. Explain that laboratory results need clinical context.
9. Encourage discussion with a qualified healthcare professional.
10. Use simple language without unnecessary medical jargon.

Return the explanation in the requested language.
"""


def explain_test(test, language="English"):

    if not isinstance(test, dict):
        raise ValueError("Invalid test information.")

    test_name = test.get("test_name", "Unknown test")
    value = test.get("value", "Not provided")
    unit = test.get("unit") or "Not provided"
    reference_range = test.get("reference_range") or "Not provided"
    status = test.get("status", "Unknown")

    if language.lower() not in ["english", "urdu"]:
        raise ValueError("Language must be English or Urdu.")

    user_prompt = f"""
Explain the following laboratory result.

Requested language: {language}

Test name: {test_name}
Result: {value}
Unit: {unit}
Reference range: {reference_range}
Calculated status: {status}

Please use these headings:

1. What this test measures
2. Understanding your result
3. Important limitations
4. What to discuss with your doctor

Explain the result according to the supplied status.

Do not diagnose or prescribe medication.
Keep the explanation clear and easy to understand.
"""

    explanation = generate_response(
        system_prompt=EXPLAINER_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        temperature=0.2,
        max_tokens=1000
    )

    if not explanation:
        raise ValueError("Explainer Agent returned an empty response.")

    return {
        "test_name": test_name,
        "language": language,
        "status": status,
        "explanation": explanation
    }


def explain_all_tests(tests, language="English"):

    if not isinstance(tests, list):
        raise ValueError("Tests must be provided as a list.")

    explanations = []

    for test in tests:
        explanations.append(
            explain_test(test, language)
        )

    return explanations
