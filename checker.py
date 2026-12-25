import re

import textstat

from drafter import create_draft
from rules import compare_to_last

MAX_GRADE = 8

CAUSE_WORDS = ["because", "due to", "caused by", "thanks to", "as a result of"]
ADVICE_WORDS = ["stop taking", "start taking",
                "increase your dose", "lower your dose", "change your dose"]
OPPOSITE_WORDS = {
    "down": ["went up", "increased by", "increased from", "rose"],
    "up": ["went down", "decreased by", "decreased from", "dropped", "fell"],
    "same": [],
}


def find_numbers(text):
    """Get the numbers in a sentence. Skips the 1 inside names like HbA1c."""
    return [float(n) for n in re.findall(r"(?<![\w.])\d+(?:\.\d+)?", text)]


def check_sentence(sentence, results):
    """Return a list of errors for one sentence. results maps id -> result."""
    if not sentence.cited_ids:
        return ["No source given"]
    for cited_id in sentence.cited_ids:
        if cited_id not in results:
            return ["Unknown source: " + cited_id]

    errors = []
    allowed = [results[cited_id]["value"] for cited_id in sentence.cited_ids]

    for cited_id in sentence.cited_ids:
        change = compare_to_last(results[cited_id], list(results.values()))
        if change and change["old_id"] in sentence.cited_ids:
            allowed += [change["change"], change["months"]]
            for word in OPPOSITE_WORDS[change["direction"]]:
                if word in sentence.text.lower():
                    errors.append("Wrong direction: '" + word + "'")

    for number in find_numbers(sentence.text):
        if number not in allowed:
            errors.append("Number not in the data: " + str(number))
    return errors


def check_draft(draft, record):
    """Errors block the draft. Warnings are shown to the doctor."""
    results = {result["id"]: result for result in record["results"]}
    errors = []
    warnings = []

    if not draft.sentences:
        errors.append("The draft is empty")

    for sentence in draft.sentences:
        errors += check_sentence(sentence, results)
        for word in CAUSE_WORDS + ADVICE_WORDS:
            if word in sentence.text.lower():
                warnings.append("Check this wording: '" + word + "'")

    full_text = " ".join(sentence.text for sentence in draft.sentences)
    grade = textstat.automated_readability_index(full_text)
    if grade > MAX_GRADE:
        warnings.append("Reading level is grade " + str(round(grade)))

    return errors, warnings


def create_checked_draft(record):
    """Make a draft and check it. If there is a problem, try once more."""
    for attempt in range(2):
        answer = create_draft(record)
        if answer["status"] != "ok":
            return {"status": answer["status"], "draft": None, "warnings": []}

        errors, warnings = check_draft(answer["draft"], record)
        if not errors and not warnings:
            break
        print("Checker found:", errors + warnings)

    if errors:
        return {"status": "failed", "draft": None, "warnings": []}
    return {"status": "ok", "draft": answer["draft"], "warnings": warnings}
