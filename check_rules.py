import json
from rules import classify, compare_to_last, has_red_flag

for filename in ["data/patient_a.json", "data/patient_b.json"]:
    with open(filename, encoding="utf-8") as file:
        record = json.load(file)

    print(record["patient"]["name"])
    for result in record["results"]:
        if result["is_new"]:
            change = compare_to_last(result, record["results"])
            print(" ", result["test"], result["value"], "->", classify(result))
            print("    ", change["direction"], change["change"],
                  "over", change["months"], "months")

print("Chest pain flagged:", has_red_flag("I have chest pain"))
print("Normal question flagged:", has_red_flag("Is 7.2 good?"))
normal = {"id": "test", "test": "Potassium",
          "value": 4.2, "date": "2026-12-15"}
print("4.2 should be normal:", classify(normal))
print("No earlier result:", compare_to_last(normal, []))

edge = {"id": "test", "test": "Potassium", "value": 6.2, "date": "2026-12-15"}
print("6.2 should be abnormal:", classify(edge))
