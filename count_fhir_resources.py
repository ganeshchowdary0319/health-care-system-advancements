import json
from collections import Counter
from pathlib import Path
import sys

dataset = Path(sys.argv[1])
sample = min(dataset.glob("*.json"), default=None)
if sample is None:
    raise SystemExit(f"No JSON files found in {dataset}")

with sample.open(encoding="utf-8-sig") as file:
    bundle = json.load(file)

if bundle.get("resourceType") != "Bundle":
    raise SystemExit("Expected a FHIR Bundle")

counts = Counter(
    entry["resource"]["resourceType"]
    for entry in bundle.get("entry", [])
    if entry.get("resource")
)
print(f"Total resources: {sum(counts.values())}")
for resource_type, count in sorted(counts.items()):
    print(f"{resource_type}: {count}")
