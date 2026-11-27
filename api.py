from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Path, Request

from analyze_blood_pressure import load_measurements, measurement_time, summarize


@asynccontextmanager
async def lifespan(app):
    from os import environ
    from pathlib import Path as FilePath

    demo = FilePath(__file__).with_name("demo") / "blood_pressure_pairs.csv"
    patients = load_measurements(FilePath(environ.get("BP_DATA_PATH", demo)))
    app.state.summary = summarize(patients)
    app.state.timelines = list(patients.values())
    yield


app = FastAPI(title="FHIR Blood Pressure Analytics", lifespan=lifespan)


@app.get("/cohort/summary")
def cohort_summary(request: Request):
    return request.app.state.summary


@app.get("/patients/{patient_number}/timeline")
def patient_timeline(request: Request, patient_number: int = Path(ge=1)):
    """Return measurements for a one-based patient number in CSV order."""
    timelines = request.app.state.timelines
    if patient_number > len(timelines):
        raise HTTPException(status_code=404, detail="Patient number not found")
    return {
        "patient_number": patient_number,
        "measurements": [
            {
                "effective_datetime": measurement_time(row),
                "systolic_mm_hg": float(row["systolic_mm_hg"]),
                "diastolic_mm_hg": float(row["diastolic_mm_hg"]),
            }
            for row in timelines[patient_number - 1]
        ],
    }

@app.get("/", include_in_schema=False)
def dashboard():
    from pathlib import Path as FilePath
    from fastapi.responses import FileResponse

    return FileResponse(FilePath(__file__).with_name("dashboard.html"))
