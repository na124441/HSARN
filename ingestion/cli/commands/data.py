# ingestion/hsarn/cli/commands/data.py

import typer
from hsarn_inputv1.ingestion.cli.output.tables import data_record_table
from hsarn_inputv1.ingestion.cli.output.panels import error_panel
from hsarn_inputv1.ingestion.core.services.data_service import DataService
from hsarn_inputv1.ingestion.cli.config import get_config
from hsarn_inputv1.ingestion.cli.logger import get_logger

app = typer.Typer(help="Manage data records.")

logger = get_logger(__name__)

@app.command()
def ingest(ctx: typer.Context, connector: str, source: str):
    """Ingest data from a source."""
    try:
        config = get_config(ctx)
        service = DataService(config)
        service.ingest_from_source(connector, source)
        typer.echo("✅ Data ingestion completed.")
    except Exception as e:
        logger.exception("Data ingest failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def list(ctx: typer.Context, sensor_id: str = None):
    """List data records."""
    try:
        config = get_config(ctx)
        service = DataService(config)
        records = service.list_records(sensor_id=sensor_id)
        typer.echo(data_record_table(records))
    except Exception as e:
        logger.exception("Data list failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def export(ctx: typer.Context, path: str, sensor_id: str = None):
    """Export data to a file."""
    try:
        config = get_config(ctx)
        service = DataService(config)
        service.export_records(path, sensor_id=sensor_id)
        typer.echo(f"✅ Data exported to {path}.")
    except Exception as e:
        logger.exception("Data export failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)
