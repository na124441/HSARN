"""
Simple storage service.
"""
import os
from typing import Optional
from pathlib import Path


class StorageService:
    """
    Service for basic file storage operations.
    """

    def __init__(self, base_path: str = "./data_storage"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def store_file(self, file_content: bytes, sensor_id: str, file_extension: str) -> str:
        """Store a file and return its path."""
        # Simple directory structure
        storage_path = self.base_path / sensor_id
        storage_path.mkdir(exist_ok=True)

        # Generate unique filename
        filename = f"{os.urandom(8).hex()}{file_extension}"
        file_path = storage_path / filename

        # Write file
        with open(file_path, 'wb') as f:
            f.write(file_content)

        return str(file_path.relative_to(self.base_path))

    def get_file(self, file_path: str) -> bytes:
        """Retrieve file content."""
        full_path = self.base_path / file_path
        if not os.path.exists(full_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        with open(full_path, 'rb') as f:
            return f.read()

    def delete_file(self, file_path: str) -> bool:
        """Delete a file."""
        full_path = self.base_path / file_path
        if os.path.exists(full_path):
            os.remove(full_path)
            return True
        return False
