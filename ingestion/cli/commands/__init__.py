# ingestion/hsarn/cli/commands/__init__.py

"""
Package that re‑exports the individual Typer *apps* (one per command group).

Each sub‑module (sensor.py, data.py, …) defines a Typer instance named ``app``.
We import that instance and expose it with a clear name (sensor_app, data_app, …)
so the top‑level CLI can add the groups without ever touching the module objects.
"""

# Import the Typer apps from the sub‑modules
from .sensor   import app as sensor_app
from .data     import app as data_app
from .quality  import app as quality_app
from .storage  import app as storage_app
from .pipeline import app as pipeline_app
from .system   import app as system_app
from .wizard   import app as wizard_app

__all__ = [
    "sensor_app",
    "data_app",
    "quality_app",
    "storage_app",
    "pipeline_app",
    "system_app",
    "wizard_app",
]
