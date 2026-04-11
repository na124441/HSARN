# ingestion/hsarn/cli/commands/sensor.py

import typer
from typing import Optional
from hsarn_inputv1.ingestion.cli.output.tables import sensor_table
from hsarn_inputv1.ingestion.cli.output.panels import error_panel
from hsarn_inputv1.ingestion.core.services.sensor_service import SensorService
from hsarn_inputv1.ingestion.cli.config import get_config
from hsarn_inputv1.ingestion.cli.logger import get_logger

app = typer.Typer(help="Manage sensors.")

logger = get_logger(__name__)

@app.command()
def list(ctx: typer.Context, sort: str = "trust"):
    """List all registered sensors."""
    try:
        config = get_config(ctx)
        service = SensorService(config)
        sensors = service.list_all(sort_by=sort)
        typer.echo(sensor_table(sensors))
    except Exception as e:
        logger.exception("Sensor list failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def add(
    ctx: typer.Context,
    sensor_id: str = typer.Option(..., help="Unique sensor identifier."),
    sensor_type: str = typer.Option(..., help="Sensor type (e.g., uav, satellite)."),
    trust_score: float = typer.Option(0.5, help="Initial trust score (0.0 - 1.0)."),
    metadata: Optional[str] = typer.Option(None, help="Optional JSON metadata."),
):
    """Add a new sensor."""
    try:
        config = get_config(ctx)
        service = SensorService(config)
        service.register_sensor(sensor_id, sensor_type, trust_score, metadata)
        typer.echo("✅ Sensor added successfully.")
    except Exception as e:
        logger.exception("Sensor add failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def remove(ctx: typer.Context, sensor_id: str):
    """Remove a sensor."""
    try:
        config = get_config(ctx)
        service = SensorService(config)
        service.remove_sensor(sensor_id)
        typer.echo("✅ Sensor removed.")
    except Exception as e:
        logger.exception("Sensor remove failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)
