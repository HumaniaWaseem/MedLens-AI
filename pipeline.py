from agents.reader_agent import read_report
from agents.risk_flagger_agent import flag_all_tests
from agents.explainer_agent import explain_all_tests
from agents.doctor_prep_agent import prepare_doctor_visit


def _retry(fn, *args, tries=3, **kwargs):
    """Agar LLM ka JSON galat aaye (trailing comma wagera) to dobara try karo."""
    last = None
    for _ in range(tries):
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            last = e
    raise last


def run_medlens_pipeline(report_text, language="English"):

    if not isinstance(report_text, str) or not report_text.strip():
        raise ValueError("Please provide valid medical report text.")

    if language.lower() not in ["english", "urdu"]:
        raise ValueError("Language must be English or Urdu.")

    # STEP 1: Reader Agent
    reader_result = _retry(read_report, report_text)

    extracted_tests = reader_result["tests"]

    if not extracted_tests:
        raise ValueError("No laboratory tests could be extracted.")

    # STEP 2: Explainer Agent
    explanations = _retry(
        explain_all_tests,
        extracted_tests,
        language=language
    )

    # STEP 3: Risk Flagger Agent
    flagged_tests = _retry(flag_all_tests, extracted_tests)

    # STEP 4: Doctor-Prep Agent
    doctor_preparation = _retry(
        prepare_doctor_visit,
        flagged_tests,
        language=language
    )

    return {
        "success": True,
        "language": language,
        "total_tests": len(flagged_tests),
        "tests": flagged_tests,
        "explanations": explanations,
        "doctor_preparation": doctor_preparation,
        "message": "MedLens AI analysis completed successfully."
    }
