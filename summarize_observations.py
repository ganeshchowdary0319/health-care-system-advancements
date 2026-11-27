import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description="Summarize numeric measurements and repeat measurement days."
    )
    parser.add_argument("csv_file", type=Path)
    args = parser.parse_args()
    counts = Counter()
    labels = {}
    patient_days = defaultdict(lambda: defaultdict(set))

    with args.csv_file.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["value_type"] != "quantity" or not row["code"]:
                continue

            key = (row["code_system"], row["code"], row["unit"])
            counts[key] += 1
            labels.setdefault(key, row["display"])
            subject = row["subject_reference"]
            day = row["effective_datetime"][:10]
            if subject and day:
                patient_days[key][subject].add(day)

    print("Most frequently recorded numeric measurements")
    print(f"{'Code':<10} {'Measurement':<34} {'Unit':<10} {'Results':>8} {'Patients':>9} {'Repeat days':>12}")
    for key, count in counts.most_common(12):
        days_by_patient = patient_days[key].values()
        repeated = sum(len(days) > 1 for days in days_by_patient)
        _, code, unit = key
        label = labels[key] or code
        print(f"{code:<10} {label[:34]:<34} {unit:<10} {count:>8,} "
              f"{len(patient_days[key]):>9,} {repeated:>12,}")


if __name__ == "__main__":
    main()
