# ingestion/storage/file_storage/local_file_storage.py
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Tuple, Dict

from ..logger import get_logger

log = get_logger(__name__)


class LocalFileStorage:
    """
    Very small wrapper around the local filesystem.
    Files are stored under a configurable root (default: ./src/datasets/).
    The class also writes a side‑car JSON file that contains the same
    metadata that the ingestion pipeline attached to the raw payload.
    """

    def __init__(self, root_dir: Path | str = Path("src/datasets")):
        self.root = Path(root_dir).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.batch_counters: Dict[str, int] = defaultdict(int)
        log.info("LocalFileStorage rooted at %s", self.root)

    async def _ensure_dir(self, sub_path: Path) -> None:
        (self.root / sub_path).mkdir(parents=True, exist_ok=True)

    async def _write_json_sidecar(
        self,
        sub_path: Path,
        sidecar: dict,
    ) -> None:
        sidecar_path = (self.root / sub_path).with_suffix(".json")
        sidecar_path.write_text(json.dumps(sidecar, indent=2))
        log.debug("Wrote side‑car %s", sidecar_path)

    def _get_storage_folder(self, sensor_type: str) -> str:
        if sensor_type == "seismic":
            return "Seismic Time series"
        elif sensor_type == "lidar":
            return "lidar"
        elif sensor_type in ["iot", "crowd", "text"]:
            return "text"
        return sensor_type

    async def save(
        self,
        payload: bytes,
        sensor_type: str,
        filename: str,
        metadata: dict,
    ) -> Tuple[str, str]:
        """
        Store *payload* under <root>/<sensor_folder>/<batch_number>
        and a matching JSON side‑car.

        Returns:
            (file_uri, sidecar_uri) – both are simple file URLs (e.g. file:///…)
        """
        now = datetime.now(timezone.utc)

        storage_folder = self._get_storage_folder(sensor_type)
        batch_number = self.batch_counters[storage_folder]
        self.batch_counters[storage_folder] += 1

        new_filename = str(batch_number)

        sub_path = Path(storage_folder, new_filename)
        await self._ensure_dir(sub_path.parent)

        full_path = self.root / sub_path
        full_path.write_bytes(payload)

        # Side‑car contains everything the core might need later
        sidecar = {
            "sensor_type": sensor_type,
            "metadata": metadata,
            "checksum_sha256": hashlib.sha256(payload).hexdigest(),
            "saved_at": now.isoformat(),
        }
        await self._write_json_sidecar(sub_path, sidecar)

        uri = f"file://{full_path}"
        sidecar_uri = f"file://{full_path.with_suffix('.json')}"
        log.info("Saved %s (size %d B)", uri, len(payload))
        return uri, sidecar_uri
