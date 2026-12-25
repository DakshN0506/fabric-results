import json
from checker import check_draft
from drafter import Draft, Sentence

with open("data/patient_a.json", encoding="utf-8") as file:
    record = json.load(file)

both = ["a1c-2026-02", "a1c-2026-12"]
tests = {
    "Good sentence": Sentence(text="Your HbA1c went down by 0.9 over 10 months.", cited_ids=both),
    "Made-up number": Sentence(text="Your HbA1c is 6.4 percent.", cited_ids=["a1c-2026-12"]),
    "No source": Sentence(text="Your HbA1c is 7.2 percent.", cited_ids=[]),
    "Fake source": Sentence(text="Your HbA1c is 7.2 percent.", cited_ids=["a1c-2030"]),
    "Wrong direction": Sentence(text="Your HbA1c went up by 0.9.", cited_ids=both),
    "Claims a cause": Sentence(text="Your HbA1c went down because of metformin.", cited_ids=both),
}

for name, sentence in tests.items():
    errors, warnings = check_draft(Draft(sentences=[sentence]), record)
    print(name, "-> errors:", errors, "warnings:", warnings)
