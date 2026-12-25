import json
from drafter import create_draft

for filename in ["data/patient_a.json", "data/patient_b.json"]:
    with open(filename, encoding="utf-8") as file:
        record = json.load(file)

    answer = create_draft(record)
    print(record["patient"]["name"], "->", answer["status"])
    if answer["draft"]:
        for sentence in answer["draft"].sentences:
            print("  -", sentence.text, sentence.cited_ids)
