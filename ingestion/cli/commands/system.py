# ingestion/hsarn/cli/commands/system.py

import typer
from hsarn_inputv1.ingestion.cli.output.panels import health_panel
from hsarn_inputv1.ingestion.cli.output.panels import error_panel
from hsarn_inputv1.ingestion.core.services.system_service import SystemService
from hsarn_inputv1.ingestion.cli.config import get_config
from hsarn_inputv1.ingestion.cli.logger import get_logger

app = typer.Typer(help="System diagnostics and health.")

logger = get_logger(__name__)

@app.command()
def health(ctx: typer.Context):
    """Run system health check."""
    try:
        config = get_config(ctx)
        service = SystemService(config)
        health_data = service.check_health()
        typer.echo(health_panel(health_data))
    except Exception as e:
        logger.exception("System health check failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def logs(ctx: typer.Context, tail: int = 10):
    """Tail the system logs."""
    try:
        config = get_config(ctx)
        service = SystemService(config)
        logs_data = service.tail_logs(lines=tail)
        for line in logs_data:
            typer.echo(line)
    except Exception as e:
        logger.exception("System logs failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def config_edit(ctx: typer.Context):
    """Edit the configuration file."""
    try:
        config = get_config(ctx)
        service = SystemService(config)
        service.edit_config()
        typer.echo("✅ Configuration file opened.")
    except Exception as e:
        logger.exception("Config edit failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)
