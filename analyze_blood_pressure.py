import csv
from datetime import datetime
from pathlib import Path
from statistics import median

DATA_PATH = Path(__file__).with_name("blood_pressure_pairs.csv")


def measurement_time(row):
    return datetime.fromisoformat(row["effective_datetime"])


def load_measurements(path=DATA_PATH):
    patients = {}
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            patients.setdefault(row["subject_reference"], []).append(row)

    for readings in patients.values():
        readings.sort(key=measurement_time)
    return patients


def summarize(patients):
    systolic_changes = []
    diastolic_changes = []
    systolic_ranges = []
    diastolic_ranges = []
    follow_up_days = []

    for readings in patients.values():
        first = measurement_time(readings[0])
        last = measurement_time(readings[-1])
        if first.date() == last.date():
            continue

        systolic = [float(row["systolic_mm_hg"]) for row in readings]
        diastolic = [float(row["diastolic_mm_hg"]) for row in readings]
        systolic_changes.append(systolic[-1] - systolic[0])
        diastolic_changes.append(diastolic[-1] - diastolic[0])
        systolic_ranges.append(max(systolic) - min(systolic))
        diastolic_ranges.append(max(diastolic) - min(diastolic))
        follow_up_days.append((last - first).days)

    return {
        "patients_grouped": len(patients),
        "patients_analyzed": len(systolic_changes),
        "median_systolic_change_mm_hg": median(systolic_changes) if systolic_changes else None,
        "median_diastolic_change_mm_hg": median(diastolic_changes) if diastolic_changes else None,
        "median_systolic_range_mm_hg": median(systolic_ranges) if systolic_ranges else None,
        "median_diastolic_range_mm_hg": median(diastolic_ranges) if diastolic_ranges else None,
        "systolic_higher": sum(change > 0 for change in systolic_changes),
        "systolic_lower": sum(change < 0 for change in systolic_changes),
        "systolic_unchanged": sum(change == 0 for change in systolic_changes),
        "median_follow_up_days": median(follow_up_days) if follow_up_days else None,
    }


def main():
    summary = summarize(load_measurements())
    print(f"Patients grouped: {summary['patients_grouped']:,}")
    print(f"Patients analyzed: {summary['patients_analyzed']:,}")
    if summary["patients_analyzed"]:
        for measure in ("systolic", "diastolic"):
            print(f"Median {measure} change: {summary[f'median_{measure}_change_mm_hg']:+g} mm[Hg]")
            print(f"Median {measure} range: {summary[f'median_{measure}_range_mm_hg']:g} mm[Hg]")
    for direction in ("higher", "lower", "unchanged"):
        print(f"Systolic {direction}: {summary[f'systolic_{direction}']:,}")
    if summary["median_follow_up_days"] is not None:
        print(f"Median time between first and last: {summary['median_follow_up_days']:,g} days")


if __name__ == "__main__":
    main()
