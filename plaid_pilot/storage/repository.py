from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from typing import Any

from plaid_pilot.domain.models import Job


@dataclass(frozen=True, slots=True)
class IngestionResult:
    job_id: int
    is_duplicate: bool


class Repository:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with self._connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id INTEGER PRIMARY KEY, source TEXT NOT NULL, external_id TEXT,
                    canonical_url TEXT NOT NULL, fingerprint TEXT NOT NULL,
                    title TEXT NOT NULL, company TEXT NOT NULL, location TEXT NOT NULL,
                    description TEXT NOT NULL, description_hash TEXT NOT NULL,
                    metadata_json TEXT NOT NULL, discovered_at TEXT NOT NULL
                );
                CREATE UNIQUE INDEX IF NOT EXISTS jobs_source_external
                    ON jobs(source, external_id) WHERE external_id IS NOT NULL;
                CREATE UNIQUE INDEX IF NOT EXISTS jobs_url ON jobs(canonical_url);
                CREATE UNIQUE INDEX IF NOT EXISTS jobs_fingerprint ON jobs(fingerprint);
                CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY, job_id INTEGER NOT NULL REFERENCES jobs(id),
                    idempotency_key TEXT NOT NULL UNIQUE, status TEXT NOT NULL,
                    created_at TEXT NOT NULL, updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS artifacts (
                    id INTEGER PRIMARY KEY, application_id INTEGER NOT NULL REFERENCES applications(id),
                    kind TEXT NOT NULL, content_hash TEXT NOT NULL, path TEXT NOT NULL,
                    provenance_json TEXT NOT NULL, created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS audit_events (
                    id INTEGER PRIMARY KEY, event_type TEXT NOT NULL, application_id INTEGER,
                    details_json TEXT NOT NULL, created_at TEXT NOT NULL
                );
            """)

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    def ingest_job(self, job: Job) -> IngestionResult:
        with self._connect() as db:
            row = db.execute(
                "SELECT id FROM jobs WHERE fingerprint=? OR canonical_url=? OR (source=? AND external_id=?) LIMIT 1",
                (job.fingerprint, job.canonical_url, job.source, job.external_id),
            ).fetchone()
            if row:
                return IngestionResult(int(row["id"]), True)
            cursor = db.execute(
                "INSERT INTO jobs(source,external_id,canonical_url,fingerprint,title,company,location,description,description_hash,metadata_json,discovered_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (job.source, job.external_id, job.canonical_url, job.fingerprint, job.title,
                 job.company, job.location, job.description, job.description_hash,
                 json.dumps(job.metadata, sort_keys=True), self._now()),
            )
            return IngestionResult(int(cursor.lastrowid), False)

    def create_application(self, job_id: int, idempotency_key: str, status: str) -> int:
        now = self._now()
        with self._connect() as db:
            cursor = db.execute(
                "INSERT INTO applications(job_id,idempotency_key,status,created_at,updated_at) VALUES(?,?,?,?,?)",
                (job_id, idempotency_key, status, now, now),
            )
            return int(cursor.lastrowid)

    def update_application(self, application_id: int, status: str) -> None:
        with self._connect() as db:
            db.execute("UPDATE applications SET status=?, updated_at=? WHERE id=?", (status, self._now(), application_id))

    def save_artifact(self, application_id: int, kind: str, content_hash: str, path: str, provenance_json: str) -> None:
        with self._connect() as db:
            db.execute(
                "INSERT INTO artifacts(application_id,kind,content_hash,path,provenance_json,created_at) VALUES(?,?,?,?,?,?)",
                (application_id, kind, content_hash, path, provenance_json, self._now()),
            )

    def audit(self, event_type: str, *, application_id: int | None = None, details: dict[str, Any] | None = None) -> None:
        with self._connect() as db:
            db.execute(
                "INSERT INTO audit_events(event_type,application_id,details_json,created_at) VALUES(?,?,?,?)",
                (event_type, application_id, json.dumps(details or {}, sort_keys=True), self._now()),
            )

    def application_history(self, application_id: int) -> dict[str, Any]:
        with self._connect() as db:
            app = dict(db.execute("SELECT * FROM applications WHERE id=?", (application_id,)).fetchone())
            artifacts = [dict(x) for x in db.execute("SELECT * FROM artifacts WHERE application_id=? ORDER BY id", (application_id,))]
            events = [dict(x) for x in db.execute("SELECT * FROM audit_events WHERE application_id=? ORDER BY id", (application_id,))]
        return {"application": app, "artifacts": artifacts, "events": events}

    def counts(self) -> dict[str, int]:
        with self._connect() as db:
            return {
                table: int(db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
                for table in ("jobs", "applications", "artifacts", "audit_events")
            }

    def analytics(self) -> dict[str, Any]:
        with self._connect() as db:
            def grouped(query: str) -> dict[str, int]:
                return {str(row[0]): int(row[1]) for row in db.execute(query)}

            return {
                "counts": self.counts(),
                "by_source": grouped("SELECT source, COUNT(*) FROM jobs GROUP BY source ORDER BY source"),
                "by_location": grouped("SELECT location, COUNT(*) FROM jobs GROUP BY location ORDER BY location"),
                "by_status": grouped("SELECT status, COUNT(*) FROM applications GROUP BY status ORDER BY status"),
                "event_types": grouped("SELECT event_type, COUNT(*) FROM audit_events GROUP BY event_type ORDER BY event_type"),
            }
