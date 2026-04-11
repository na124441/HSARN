# ingestion/storage/facade/storage_facade.py
import hashlib
import json
import uuid
from datetime import datetime, timezone
from typing import Dict

from ..file_storage.local_file_storage import LocalFileStorage
from ..database.sqlite_db import SqliteDB
from ..cache.simple_cache import SimpleCache
from ..logger import get_logger

log = get_logger(__name__)

class StorageFacade:
    """
    Public API used by the core / ingestion layer.

    Typical usage:

        await facade.persist(
            sensor_id="sat-001",
            sensor_type="satellite",
            payload=bytes,
            filename="image_20260307_001.tif",
            raw_metadata={...},
            quality={"score":0.93,"confidence":93,"priority":8}
        )
    """

    def __init__(
        self,
        *,
        file_root: str = "src/datasets",
        db_path: str = "data/hsarn.db",
        cache_maxsize: int = 1024,
    ):
        self.file_store = LocalFileStorage(file_root)
        self.db = SqliteDB(db_path)
        self.cache = SimpleCache(maxsize=cache_maxsize)

    # ------------------------------------------------------------------
    # Helper to turn a dict → JSON string (used for side‑car & DB columns)
    # ------------------------------------------------------------------
    @staticmethod
    def _to_json(value: dict) -> str:
        return json.dumps(value, separators=(",", ":"), ensure_ascii=False)

    # ------------------------------------------------------------------
    # Main entry point – stores the binary, registers sensor & event,
    # and puts a short‑lived cache entry for instant look‑ups.
    # ------------------------------------------------------------------
    async def persist(
        self,
        *,
        sensor_id: str,
        sensor_type: str,
        payload: bytes,
        filename: str,
        raw_metadata: Dict,
        quality: Dict,
    ) -> str:
        """
        Persist a processed record.

        Returns:
            event_id (a UUID string) – callers can store it or query later.
        """
        # ---- 1️⃣  Store the raw file + side‑car ------------------------
        file_uri, sidecar_uri = await self.file_store.save(
            payload=payload,
            sensor_type=sensor_type,
            filename=filename,
            metadata=raw_metadata,
        )
        file_id = str(uuid.uuid4())
        file_size = len(payload)
        sidecar_json = self._to_json(
            {
                "uri": file_uri,
                "metadata": raw_metadata,
                "saved_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        self.db.insert_file(
            file_id=file_id,
            uri=file_uri,
            size=file_size,
            checksum=hashlib.sha256(payload).hexdigest(),
            sidecar_json=sidecar_json,
        )

        # ---- 2️⃣  Upsert sensor record ---------------------------------
        trust = quality.get("confidence", 50) / 100.0
        self.db.upsert_sensor(
            sensor_id=sensor_id,
            sensor_type=sensor_type,
            trust_score=trust,
            meta=raw_metadata,
        )

        # ---- 3️⃣  Insert event (ties sensor ↔ file ↔ quality) -------
        event_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        self.db.insert_event(
            event_id=event_id,
            sensor_id=sensor_id,
            file_id=file_id,
            event_time=now,
            quality_score=quality.get("score", 0.0),
            priority=int(quality.get("priority", 0)),
            payload_summary={"filename": filename, "size": file_size},
        )

        # ---- 4️⃣  Warm cache (optional, very fast) -------------------
        cache_key = f"event:{event_id}"
        await self.cache.set(
            cache_key,
            {
                "event_id": event_id,
                "sensor_id": sensor_id,
                "file_uri": file_uri,
                "quality_score": quality.get("score", 0.0),
                "priority": quality.get("priority", 0),
            },
            ttl=30,                     # keep for 30 seconds (adjust as you wish)
        )
        log.info("Persisted event %s (file %s)", event_id, file_uri)
        return event_id

    # ------------------------------------------------------------------
    # Convenience read‑through: try cache first, fall back to DB if needed.
    # ------------------------------------------------------------------
    async def get_event(self, event_id: str) -> dict | None:
        cache_key = f"event:{event_id}"
        cached = await self.cache.get(cache_key)
        if cached is not None:
            log.debug("Cache hit for %s", event_id)
            return cached

        row = self.db.get_event(event_id)
        if row is None:
            log.warning("Event %s not found in DB", event_id)
            return None

        payload = dict(row)
        await self.cache.set(cache_key, payload, ttl=30)
        log.debug("Cache miss – loaded %s from DB", event_id)
        return payload
