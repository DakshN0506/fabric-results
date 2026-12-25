import json

for filename in ["data/patient_a.json", "data/patient_b.json"]:
    with open(filename, encoding="utf-8") as file:
        record = json.load(file)

    print(record["patient"]["name"])
    for result in record["results"]:
        label = "NEW" if result["is_new"] else "old"
        print(" ", label, result["test"], result["value"], result["unit"])
