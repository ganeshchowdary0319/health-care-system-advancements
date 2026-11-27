import asyncio
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from api import app

ROOT = Path(__file__).resolve().parent


class ApiTests(unittest.IsolatedAsyncioTestCase):
    async def get(self, path):
        messages = []

        async def receive():
            await asyncio.Future()

        async def send(message):
            messages.append(message)

        scope = {
            "type": "http", "asgi": {"version": "3.0", "spec_version": "2.4"},
            "method": "GET", "path": path, "query_string": b"",
            "headers": [], "scheme": "http", "root_path": "",
        }
        await asyncio.wait_for(app(scope, receive, send), 5)
        return messages[0]["status"], b"".join(
            message.get("body", b"") for message in messages[1:]
        )

    async def asyncSetUp(self):
        with patch.dict("os.environ"):
            import os
            os.environ.pop("BP_DATA_PATH", None)
            await self.enterAsyncContext(app.router.lifespan_context(app))

    async def test_dashboard_and_summary(self):
        status, body = await self.get("/")
        self.assertEqual(status, 200)
        self.assertIn(b"Blood pressure trends", body)
        status, body = await self.get("/cohort/summary")
        self.assertEqual(status, 200)
        summary = json.loads(body)
        self.assertEqual(summary["patients_analyzed"], 3)
        self.assertEqual(summary["median_systolic_range_mm_hg"], 9)

    async def test_timeline(self):
        status, body = await self.get("/patients/2/timeline")
        self.assertEqual(status, 200)
        rows = json.loads(body)["measurements"]
        self.assertEqual([row["systolic_mm_hg"] for row in rows], [114, 119, 123])
        self.assertNotIn(b"subject_reference", body)
        self.assertEqual((await self.get("/patients/4/timeline"))[0], 404)
        self.assertEqual((await self.get("/patients/0/timeline"))[0], 422)


    async def test_fhir_bundle_through_api(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            extracted = folder / "fhir_observations.csv"
            bundle = ROOT / "demo" / "fhir_blood_pressure_bundle.json"
            await asyncio.to_thread(
                subprocess.run,
                [sys.executable, str(ROOT / "extract_fhir_observations.py"), str(bundle), str(extracted)],
                cwd=folder, check=True,
            )
            await asyncio.to_thread(
                subprocess.run,
                [sys.executable, str(ROOT / "pair_blood_pressure.py")],
                cwd=folder, check=True,
            )

            paired = folder / "blood_pressure_pairs.csv"
            with patch.dict("os.environ", {"BP_DATA_PATH": str(paired)}):
                async with app.router.lifespan_context(app):
                    status, body = await self.get("/patients/1/timeline")
                    self.assertEqual(status, 200)
                    readings = json.loads(body)["measurements"]
                    self.assertEqual(
                        [(row["systolic_mm_hg"], row["diastolic_mm_hg"]) for row in readings],
                        [(118, 79), (126, 76)],
                    )
                    status, body = await self.get("/cohort/summary")
                    self.assertEqual(status, 200)
                    summary = json.loads(body)
                    self.assertEqual(summary["patients_analyzed"], 1)
                    self.assertEqual(summary["median_systolic_change_mm_hg"], 8)
                    self.assertEqual(summary["median_diastolic_change_mm_hg"], -3)
                    self.assertEqual(summary["median_follow_up_days"], 10)


class PairingTests(unittest.TestCase):
    def test_pairs_and_skips_missing_or_duplicate_components(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            with (folder / "fhir_observations.csv").open("w", newline="", encoding="utf-8") as source:
                writer = csv.writer(source)
                writer.writerow(["subject_reference", "observation_id", "effective_datetime", "code", "unit", "value"])
                for observation, code, value in [
                    ("complete", "8462-4", 73), ("complete", "8480-6", 122),
                    ("missing", "8480-6", 118),
                    ("duplicate", "8480-6", 119), ("duplicate", "8462-4", 74),
                    ("duplicate", "8480-6", 120),
                ]:
                    writer.writerow(["Patient/demo", observation, "2025-01-01T00:00:00Z", code, "mm[Hg]", value])
            run = subprocess.run([sys.executable, str(ROOT / "pair_blood_pressure.py")],
                                 cwd=folder, check=True, capture_output=True, text=True)
            self.assertIn("Incomplete observations: 1", run.stdout)
            self.assertIn("Observations with duplicate components: 1", run.stdout)
            with (folder / "blood_pressure_pairs.csv").open(newline="", encoding="utf-8") as output:
                rows = list(csv.DictReader(output))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["observation_id"], "complete")
            self.assertEqual(rows[0]["systolic_mm_hg"], "122")
            self.assertEqual(rows[0]["diastolic_mm_hg"], "73")
