# ingestion/hsarn/cli/commands/pipeline.py

import typer
from hsarn_inputv1.ingestion.cli.output.tables import pipeline_status_table
from hsarn_inputv1.ingestion.cli.output.panels import error_panel
from hsarn_inputv1.ingestion.cli.output.progress import generic_progress
from hsarn_inputv1.ingestion.core.services.pipeline_services import PipelineService
from hsarn_inputv1.ingestion.cli.config import get_config
from hsarn_inputv1.ingestion.cli.logger import get_logger

app = typer.Typer(help="Control the ingestion pipeline.")

logger = get_logger(__name__)

@app.command()
def start(ctx: typer.Context, watch: bool = False):
    """Start the ingestion pipeline."""
    try:
        config = get_config(ctx)
        service = PipelineService(config)
        if watch:
            typer.echo("🚀 Starting pipeline in watch mode...")
            service.start_watch()
        else:
            typer.echo("🚀 Starting pipeline...")
            service.start_once()
        typer.echo("✅ Pipeline completed.")
    except Exception as e:
        logger.exception("Pipeline start failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def status(ctx: typer.Context):
    """Show pipeline status."""
    try:
        config = get_config(ctx)
        service = PipelineService(config)
        status_data = service.get_status()
        typer.echo(pipeline_status_table(status_data))
    except Exception as e:
        logger.exception("Pipeline status failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def stop(ctx: typer.Context):
    """Stop the pipeline."""
    try:
        config = get_config(ctx)
        service = PipelineService(config)
        service.stop()
        typer.echo("🛑 Pipeline stopped.")
    except Exception as e:
        logger.exception("Pipeline stop failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)
