import csv

systolic_code = "8480-6"
diastolic_code = "8462-4"
readings_by_observation = {}
duplicate_keys = set()

with open("fhir_observations.csv", encoding="utf-8", newline="") as source:
    for row in csv.DictReader(source):
        code = row["code"]
        if code not in (systolic_code, diastolic_code) or row["unit"] != "mm[Hg]":
            continue

        key = (row["subject_reference"], row["observation_id"])
        readings = readings_by_observation.setdefault(key, {})
        
        if code in readings:
            duplicate_keys.add(key)
            continue

        readings[code] = row["value"]
        readings["effective_datetime"] = row["effective_datetime"]
        
complete_pairs = 0
incomplete_pairs = 0

for key, readings in readings_by_observation.items():
    if key in duplicate_keys:
        continue

    if systolic_code in readings and diastolic_code in readings:
        complete_pairs += 1
    else:
        incomplete_pairs += 1

print(f"Complete pairs: {complete_pairs:,}")
print(f"Incomplete observations: {incomplete_pairs:,}")
print(f"Observations with duplicate components: {len(duplicate_keys):,}")

columns = [
    "subject_reference",
    "observation_id",
    "effective_datetime",
    "systolic_mm_hg",
    "diastolic_mm_hg",
]

with open("blood_pressure_pairs.csv", "w", encoding="utf-8", newline="") as output:
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()

    for key, readings in readings_by_observation.items():
        if key in duplicate_keys or systolic_code not in readings or diastolic_code not in readings:
            continue

        subject_reference, observation_id = key
        writer.writerow({
            "subject_reference": subject_reference,
            "observation_id": observation_id,
            "effective_datetime": readings["effective_datetime"],
            "systolic_mm_hg": readings[systolic_code],
            "diastolic_mm_hg": readings[diastolic_code],
        })