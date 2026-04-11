# ingestion/storage/database/sqlite_db.py
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Tuple

from ..logger import get_logger

log = get_logger(__name__)

class SqliteDB:
    """
    Minimal SQLite wrapper that creates three tables:
        * sensors  – registry of known sensors
        * files    – one entry per stored binary asset
        * events   – processing result linking a sensor, a file and a quality score
    The class works synchronously (SQLite is fast enough for a single‑process demo)
    but we expose async‑compatible methods by using ``run_in_executor`` when needed.
    """

    def __init__(self, db_path: Path | str = Path("data/hsarn.db")):
        self.db_file = Path(db_path).expanduser().resolve()
        self.db_file.parent.mkdir(parents=True, exist_ok=True)

        self.conn = sqlite3.connect(self.db_file, detect_types=sqlite3.PARSE_DECLTYPES)
        self.conn.row_factory = sqlite3.Row
        self._ensure_schema()
        log.info("SQLite DB ready at %s", self.db_file)

    # ------------------------------------------------------------------
    # Schema
    # ------------------------------------------------------------------
    def _ensure_schema(self) -> None:
        cur = self.conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS sensors (
                sensor_id   TEXT PRIMARY KEY,
                sensor_type TEXT NOT NULL,
                trust_score REAL   DEFAULT 0.5,
                last_seen   TIMESTAMP,
                meta_json   TEXT
            );

            CREATE TABLE IF NOT EXISTS files (
                file_id   TEXT PRIMARY KEY,
                uri       TEXT NOT NULL,
                size_bytes INTEGER,
                checksum  TEXT,
                sidecar   TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS events (
                event_id   TEXT PRIMARY KEY,
                sensor_id  TEXT,
                file_id    TEXT,
                event_time TIMESTAMP,
                quality_score REAL,
                priority INT,
                status TEXT DEFAULT 'READY',
                payload_summary TEXT,
                FOREIGN KEY(sensor_id) REFERENCES sensors(sensor_id),
                FOREIGN KEY(file_id)   REFERENCES files(file_id)
            );
            """
        )
        self.conn.commit()

    # ------------------------------------------------------------------
    # Sensors
    # ------------------------------------------------------------------
    def upsert_sensor(
        self,
        sensor_id: str,
        sensor_type: str,
        trust_score: float,
        meta: dict,
    ) -> None:
        now = datetime.now(timezone.utc)
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO sensors (sensor_id, sensor_type, trust_score, last_seen, meta_json)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(sensor_id) DO UPDATE SET
                sensor_type = excluded.sensor_type,
                trust_score = excluded.trust_score,
                last_seen   = excluded.last_seen,
                meta_json   = excluded.meta_json;
            """,
            (
                sensor_id,
                sensor_type,
                trust_score,
                now,
                json.dumps(meta),
            ),
        )
        self.conn.commit()
        log.debug("Upserted sensor %s (%s)", sensor_id, sensor_type)

    # ------------------------------------------------------------------
    # Files
    # ------------------------------------------------------------------
    def insert_file(
        self,
        file_id: str,
        uri: str,
        size: int,
        checksum: str,
        sidecar_json: str,
    ) -> None:
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO files (file_id, uri, size_bytes, checksum, sidecar)
            VALUES (?, ?, ?, ?, ?);
            """,
            (file_id, uri, size, checksum, sidecar_json),
        )
        self.conn.commit()
        log.debug("Inserted file %s (size %d)", file_id, size)

    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------
    def insert_event(
        self,
        event_id: str,
        sensor_id: str,
        file_id: str,
        event_time: datetime,
        quality_score: float,
        priority: int,
        payload_summary: dict,
    ) -> None:
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO events
                (event_id, sensor_id, file_id, event_time,
                 quality_score, priority, payload_summary)
            VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            (
                event_id,
                sensor_id,
                file_id,
                event_time,
                quality_score,
                priority,
                json.dumps(payload_summary),
            ),
        )
        self.conn.commit()
        log.info("Created event %s (sensor=%s, priority=%s)", event_id, sensor_id, priority)

    # ------------------------------------------------------------------
    # Simple getters (optional – you can add more as needed)
    # ------------------------------------------------------------------
    def get_event(self, event_id: str) -> Optional[sqlite3.Row]:
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM events WHERE event_id = ?", (event_id,))
        return cur.fetchone()
