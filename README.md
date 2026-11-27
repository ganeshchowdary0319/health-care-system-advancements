# FHIR Blood Pressure Analytics

A Python pipeline and FastAPI dashboard for exploring longitudinal blood pressure. The pipeline extracts FHIR STU3 observations, pairs systolic and diastolic components, and calculates cohort statistics.

## Run the demo

From this folder in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Open the [dashboard](http://127.0.0.1:8000/) or [API docs](http://127.0.0.1:8000/docs). The demo includes eight invented readings across three fictional patients. Select patient 2 to see a different timeline.

- `GET /cohort/summary` returns cohort counts and medians.
- `GET /patients/1/timeline` returns date-ordered readings. Patient numbers follow CSV order.

## Run with local FHIR files

Use the following commands from the project folder. Replace the example input with your bundle folder and choose a fresh output path if the extract already exists.

```powershell
.\.venv\Scripts\python.exe .\extract_fhir_observations.py 'D:\path\to\fhir_stu3' .\fhir_observations.csv
.\.venv\Scripts\python.exe .\pair_blood_pressure.py
.\.venv\Scripts\python.exe .\analyze_blood_pressure.py
$env:BP_DATA_PATH = (Resolve-Path .\blood_pressure_pairs.csv).Path
.\.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Run the pairing script with the extract named `fhir_observations.csv`. It regenerates `blood_pressure_pairs.csv`. To return to demo mode, stop Uvicorn, run `Remove-Item Env:BP_DATA_PATH`, and restart it.

Pairing uses the subject reference and parent observation ID and skips groups with missing or repeated components. The cohort analysis compares the earliest and latest readings across different dates. Reading ranges use all recorded measurements for each included patient.

## Run tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

## Publish the source

Use a dedicated Git repository. If this folder sits inside a parent Git repository, copy the source, tests, README, requirements, .gitignore, and demo folder to a separate checkout. Review its staged file list before committing. The public demo uses the invented readings in the demo folder. Keep local FHIR bundles, generated CSVs, and the local patient chart out of the public repository.
