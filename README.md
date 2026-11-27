# FHIR Blood Pressure Analytics

[![Tests](https://github.com/ganeshchowdary0319/health-care-system-advancements/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ganeshchowdary0319/health-care-system-advancements/actions/workflows/tests.yml)

Explore blood pressure over time with a Python pipeline, FastAPI, and an interactive dashboard. The dashboard shows cohort statistics and lets you switch between patient timelines and inspect exact readings.

![Dashboard showing cohort medians and a blood pressure timeline for a fictional patient](docs/dashboard-demo.png)

**[Open the live synthetic demo](https://ganeshchowdary0319.github.io/health-care-system-advancements/)**

## Quick start

From the repository folder, create a virtual environment and start the demo in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Open the [dashboard](http://127.0.0.1:8000/). It loads eight invented readings across three fictional patients. Enter **2** and select **View timeline**, then expand **View exact readings** to see the values behind the chart. Explore the JSON responses in the [interactive API docs](http://127.0.0.1:8000/docs).

## How the data flows

1. [Extract](extract_fhir_observations.py) observations and their components from FHIR STU3 JSON into a flat CSV.
2. [Pair](pair_blood_pressure.py) systolic and diastolic readings by subject reference and parent observation ID. Skip groups with missing or repeated components.
3. [Analyze](analyze_blood_pressure.py) chronological readings per patient. First-to-last change subtracts the earliest reading from the latest. Reading range subtracts the lowest from the highest across all readings. Cohort medians include patients with measurements on different dates.
4. [Serve](api.py) the cohort summary at `/cohort/summary` and date-ordered readings at `/patients/{patient_number}/timeline`. The dashboard fetches both responses. Patient numbers follow CSV order.

## Run with local FHIR files

Use the following commands from the project folder. Replace the example path with your bundle folder. If `fhir_observations.csv` already exists, move it before rerunning extraction or reuse it starting at the pairing step.

```powershell
.\.venv\Scripts\python.exe .\extract_fhir_observations.py 'D:\path\to\fhir_stu3' .\fhir_observations.csv
.\.venv\Scripts\python.exe .\pair_blood_pressure.py
.\.venv\Scripts\python.exe .\analyze_blood_pressure.py
$env:BP_DATA_PATH = (Resolve-Path .\blood_pressure_pairs.csv).Path
.\.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000
```

The pairing script regenerates `blood_pressure_pairs.csv`. To return to demo mode, stop Uvicorn, run `Remove-Item Env:BP_DATA_PATH`, and restart. The repository includes synthetic fixtures. Keep local FHIR bundles, generated CSVs, and patient charts outside commits.

## Run tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

The tests cover the dashboard route, cohort and timeline responses, incomplete and duplicate pairs, and [a synthetic FHIR bundle](demo/fhir_blood_pressure_bundle.json) from extraction through the API. GitHub Actions runs the suite on pushes and pull requests.
