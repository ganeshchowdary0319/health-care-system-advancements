import json
from pathlib import Path

from analyze_blood_pressure import load_measurements, summarize

ROOT = Path(__file__).resolve().parent


def main():
    patients = load_measurements(ROOT / "demo" / "blood_pressure_pairs.csv")
    output = ROOT / "_site"
    output.mkdir(exist_ok=True)
    (output / "cohort.json").write_text(json.dumps(summarize(patients)), encoding="utf-8")
    for number, rows in enumerate(patients.values(), start=1):
        timeline = {
            "patient_number": number,
            "measurements": [
                {
                    "effective_datetime": row["effective_datetime"],
                    "systolic_mm_hg": float(row["systolic_mm_hg"]),
                    "diastolic_mm_hg": float(row["diastolic_mm_hg"]),
                }
                for row in rows
            ],
        }
        (output / f"patient-{number}.json").write_text(json.dumps(timeline), encoding="utf-8")

    dashboard = (ROOT / "dashboard.html").read_text(encoding="utf-8-sig")
    dashboard = dashboard.replace("'/cohort/summary'", "'./cohort.json'")
    dashboard = dashboard.replace("'/patients/' + el('patient').value + '/timeline'",
                                  "'./patient-' + el('patient').value + '.json'")
    dashboard = dashboard.replace('href="/docs">API documentation',
        'href="https://github.com/ganeshchowdary0319/health-care-system-advancements">Source on GitHub')
    dashboard = dashboard.replace("<h1>Blood pressure trends</h1>",
                                  "<h1>Blood pressure trends</h1><p>Synthetic demo data</p>")
    (output / "index.html").write_text(dashboard, encoding="utf-8")


if __name__ == "__main__":
    main()
