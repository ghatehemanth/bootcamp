import csv

def normalize(value):
    return " ".join(str(value or "").casefold().split())

def normalize_equipment(value):
    value = normalize(value)

    aliases = {
        "mri": "mri machine",
    }

    return aliases.get(value, value)


for filename in ["accuracy_v1.csv", "accuracy.csv"]:
    with open(filename, encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    rows = [row for row in rows if row["id"] != "OVERALL"]

    print(f"\nResults for {filename}:")

    total_correct = 0

    for field in ["equipment", "urgency", "hospital"]:
        correct = 0

        for row in rows:
            expected = row[f"{field}_expected"]
            predicted = row[f"{field}_predicted"]

            if field == "equipment":
                is_correct = normalize_equipment(expected) == normalize_equipment(predicted)
            else:
                is_correct = normalize(expected) == normalize(predicted)

            if is_correct:
                correct += 1

        total_correct += correct
        print(f"{field}: {correct}/20 ({correct / 20 * 100:.1f}%)")

    print(f"Overall objective accuracy: {total_correct}/60 ({total_correct / 60 * 100:.1f}%)")