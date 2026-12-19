
import re


def extract_numeric_value(value):
    """Extract the first numeric value from text."""

    if value is None:
        return None

    match = re.search(r"-?\d+(?:\.\d+)?", str(value).replace(",", ""))

    if not match:
        return None

    return float(match.group())


def extract_reference_range(reference_range):
    """Read supported reference range formats."""

    if not reference_range:
        return None

    text = str(reference_range).strip().lower()
    text = text.replace(",", "")

    # Format: 12.0 - 16.0 or 12.0 to 16.0
    match = re.search(
        r"(-?\d+(?:\.\d+)?)\s*(?:-|–|—|to)\s*(-?\d+(?:\.\d+)?)",
        text
    )

    if match:
        low = float(match.group(1))
        high = float(match.group(2))

        if low > high:
            return None

        return {"low": low, "high": high}

    # Format: Less than 200 or < 200
    match = re.search(
        r"(?:less than|below|<)\s*(-?\d+(?:\.\d+)?)",
        text
    )

    if match:
        return {"low": None, "high": float(match.group(1)),
                "exclusive_high": True}

    # Format: Greater than 40 or > 40
    match = re.search(
        r"(?:greater than|above|>)\s*(-?\d+(?:\.\d+)?)",
        text
    )

    if match:
        return {"low": float(match.group(1)), "high": None,
                "exclusive_low": True}

    return None


def flag_test(test):

    value = extract_numeric_value(test.get("value"))
    reference = extract_reference_range(
        test.get("reference_range")
    )

    if value is None or reference is None:
        return {
            **test,
            "status": "Unknown",
            "status_reason": "Value or supported reference range unavailable."
        }

    low = reference.get("low")
    high = reference.get("high")

    if low is not None and value < low:
        status = "Low"

    elif high is not None and (
        value > high or (
            reference.get("exclusive_high") and value == high
        )
    ):
        status = "High"

    elif low is not None and (
        value < low or (
            reference.get("exclusive_low") and value == low
        )
    ):
        status = "Low"

    else:
        status = "Normal"

    return {
        **test,
        "status": status,
        "status_reason": "Compared with the reference range provided in the report."
    }


def flag_all_tests(tests):

    if not isinstance(tests, list):
        raise ValueError("Tests must be provided as a list.")

    return [flag_test(test) for test in tests]
