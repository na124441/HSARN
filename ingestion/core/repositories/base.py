# D:/HSARN/hsarn_inputv1/ingestion/core/repositories/base.py

import json, os
from typing import Dict, Any
from pathlib import Path  # Ensure Path is imported
from abc import ABC, abstractmethod


class BaseRepository(ABC):
    """Abstract basr class for all repositorties
    Provides common functionalities for data persistence"""

    def __init__(self, db_path: str, auto_save: bool = True):
        """Initialize the repository
        Args :
        db_path : Path to the data storage
        auto_save : Whether to automatically save changes"""

        self.db_path = Path(db_path)  # <--- CHANGE THIS LINE: Convert db_path to a Path object
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.auto_save = auto_save
        self.data = {}
        self._load_data()  # Changed from self.load_data() to self._load_data() for consistency with internal method naming

    def _load_data(self):
        """Load the data from the storage"""
        if self.db_path.exists():
            try:
                with open(self.db_path, "r") as f:
                    self.data = json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning : Failed to load data from {self.db_path}: {e}")
                self.data = {}
        else:  # Added this else block to ensure self.data is always initialized
            self.data = {}

    def _save_data(self):
        """Save the data to the storage"""
        try:
            # Ensure the directory exists before attempting to save
            self.db_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure parent directory exists

            if self.db_path.exists():
                backup_path = self.db_path.with_suffix('.bak')
                try:
                    # Only create backup if the file is not empty
                    if os.path.getsize(self.db_path) > 0:
                        with open(self.db_path, "rb") as src, open(backup_path, 'wb') as dst:
                            dst.write(src.read())
                except Exception as e:
                    print(f"Warning : Could not create backup : {e}")
            with open(self.db_path, "w") as f:
                json.dump(self.data, f, indent=2, default=str)
        except IOError as e:
            raise Exception(f"Failed to save data : {e}")

    @abstractmethod
    def save(self, item):
        """save the data to the storage"""
        pass

    @abstractmethod
    def get_by_id(self, item_id):
        """Get an item by ID"""
        pass

    def clear(self):
        """Clear all the data"""
        self.data = {}
        if self.auto_save:
            self._save_data()

    def count(self) -> int:
        return len(self.data)

    def all(self):
        return list(self.data.values())
