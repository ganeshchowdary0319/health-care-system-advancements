import argparse
import csv
import json
from pathlib import Path


def coding_for(concept):
    codings = concept.get("coding", [])
    return next(
        (coding for coding in codings if coding.get("system") == "http://loinc.org"),
        codings[0] if codings else {},
    )


def observation_rows(bundle):
    for entry in bundle.get("entry", []):
        observation = entry.get("resource", {})
        if observation.get("resourceType") != "Observation":
            continue

        for result in (observation, *observation.get("component", [])):
            code = result.get("code", {})
            coding = coding_for(code)
            quantity = result.get("valueQuantity", {})
            concept = result.get("valueCodeableConcept", {})
            value_coding = coding_for(concept)
            if "valueQuantity" in result:
                value_type = "quantity"
                value = quantity.get("value")
            elif "valueCodeableConcept" in result:
                value_type = "coded"
                value = concept.get("text") or value_coding.get("display") or value_coding.get("code")
            elif "valueString" in result:
                value_type = "text"
                value = result["valueString"]
            else:
                continue

            yield {
                "observation_id": observation.get("id"),
                "subject_reference": observation.get("subject", {}).get("reference"),
                "effective_datetime": observation.get("effectiveDateTime"),
                "is_component": result is not observation,
                "code_system": coding.get("system"),
                "code": coding.get("code"),
                "display": coding.get("display") or code.get("text"),
                "value_type": value_type,
                "value": value,
                "unit": quantity.get("unit"),
                "value_code_system": value_coding.get("system"),
                "value_code": value_coding.get("code"),
            }


def main():
    parser = argparse.ArgumentParser(description="Export results from FHIR JSON bundles.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    inputs = sorted(args.input.rglob("*.json")) if args.input.is_dir() else [args.input]
    if not inputs:
        parser.error("Input folder contains no JSON files")

    columns = [
        "observation_id", "effective_datetime", "is_component",
        "code_system", "code", "display", "value_type", "value", "unit",
        "value_code_system", "value_code", "subject_reference",
    ]
    with args.output.open("x", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=columns)
        writer.writeheader()
        count = 0
        try:
            for path in inputs:
                with path.open(encoding="utf-8-sig") as source:
                    bundle = json.load(source)
                if not isinstance(bundle, dict) or bundle.get("resourceType") != "Bundle":
                    raise ValueError(f"Expected a FHIR Bundle in {path}")
                for row in observation_rows(bundle):
                    writer.writerow(row)
                    count += 1
        except Exception:
            destination.close()
            args.output.unlink()
            raise
    print(f"Wrote {count} results to {args.output}")


if __name__ == "__main__":
    main()
