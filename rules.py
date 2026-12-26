from datetime import date

# Normal ranges: OpenStax Clinical Nursing Skills (A1C, LDL), NBME (potassium)
# Critical potassium limits: University of Chicago Medical Center critical value list
# HbA1c and LDL have no critical limits here: they track long-term risk
LIMITS = {
    "HbA1c": {"normal_low": 0, "normal_high": 5.6, "critical_low": None, "critical_high": None},
    "LDL": {"normal_low": 0, "normal_high": 99, "critical_low": None, "critical_high": None},
    "Potassium": {"normal_low": 3.5, "normal_high": 5.0, "critical_low": 2.8, "critical_high": 6.2},
}

RED_FLAGS = [
    "chest pain", "can't breathe", "cannot breathe", "trouble breathing",
    "short of breath", "fainted", "fainting", "passed out", "seizure",
    "suicide", "kill myself",
]


def classify(result):
    """Return 'normal', 'abnormal' or 'critical' for one lab result."""
    limits = LIMITS[result["test"]]
    value = result["value"]

    if limits["critical_low"] is not None and value < limits["critical_low"]:
        return "critical"
    if limits["critical_high"] is not None and value > limits["critical_high"]:
        return "critical"
    if value < limits["normal_low"] or value > limits["normal_high"]:
        return "abnormal"
    return "normal"


def compare_to_last(result, all_results):
    """Find the last result for the same test and work out the change."""
    earlier = [
        r for r in all_results
        if r["test"] == result["test"] and r["date"] < result["date"]
    ]
    if not earlier:
        return None

    last = max(earlier, key=lambda r: r["date"])
    change = round(result["value"] - last["value"], 2)
    days = (date.fromisoformat(result["date"]) -
            date.fromisoformat(last["date"])).days

    if change > 0:
        direction = "up"
    elif change < 0:
        direction = "down"
    else:
        direction = "same"

    return {
        "old_id": last["id"],
        "new_id": result["id"],
        "old_value": last["value"],
        "new_value": result["value"],
        "change": abs(change),
        "direction": direction,
        "months": round(days / 30),
    }


def has_red_flag(text):
    """Return True if the message contains an emergency phrase."""
    text = text.lower().replace("\u2019", "'")
    return any(phrase in text for phrase in RED_FLAGS)


# General facts the AI may use. A clinician should approve these before real use.
TEST_INFO = {
    "HbA1c": {
        "plain_name": "Average blood sugar",
        "measures": "your average blood sugar over the past few months",
        "why_it_matters": "High blood sugar over many years can harm the eyes, kidneys, nerves and heart.",
    },
    "LDL": {
        "plain_name": "Bad cholesterol",
        "measures": "the 'bad' cholesterol in your blood",
        "why_it_matters": "High LDL over many years can build up in blood vessels and raise the risk of heart disease.",
    },
    "Potassium": {
        "plain_name": "Potassium",
        "measures": "a mineral that helps your heart, nerves and muscles work",
        "why_it_matters": "Too much or too little can affect your heartbeat.",
    },
}


def distance_from_range(test, value):
    """How far a value is outside the normal range. 0 means it is inside."""
    limits = LIMITS[test]
    return max(limits["normal_low"] - value, value - limits["normal_high"], 0)


def describe_position(result):
    """Say if a result is above, below or in the usual range."""
    limits = LIMITS[result["test"]]
    if result["value"] > limits["normal_high"]:
        return "above the usual range"
    if result["value"] < limits["normal_low"]:
        return "below the usual range"
    return "in the usual range"


def describe_trend(result, all_results):
    """Say if the result moved closer to the usual range since last time."""
    change = compare_to_last(result, all_results)
    if change is None:
        return "no earlier result to compare"

    before = distance_from_range(result["test"], change["old_value"])
    now = distance_from_range(result["test"], result["value"])
    if now < before:
        return "improving: closer to the usual range than last time"
    if now > before:
        return "worse: further from the usual range than last time"
    return "about the same as last time"
