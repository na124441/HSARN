# ingestion/hsarn/cli/commands/wizard.py

import typer
from hsarn_inputv1.ingestion.cli.output.panels import wizard_step_panel, error_panel
from hsarn_inputv1.ingestion.core.services.wizard_service import WizardService
from hsarn_inputv1.ingestion.cli.config import get_config
from hsarn_inputv1.ingestion.cli.logger import get_logger

app = typer.Typer(help="Interactive guided workflows.")

logger = get_logger(__name__)

@app.command()
def sensor_setup(ctx: typer.Context):
    """Guided sensor setup wizard."""
    try:
        config = get_config(ctx)
        service = WizardService(config)
        service.run_sensor_setup()
        typer.echo("✅ Sensor setup completed.")
    except Exception as e:
        logger.exception("Wizard sensor setup failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def ingest_run(ctx: typer.Context):
    """Guided data ingestion wizard."""
    try:
        config = get_config(ctx)
        service = WizardService(config)
        service.run_ingest_wizard()
        typer.echo("✅ Ingestion wizard completed.")
    except Exception as e:
        logger.exception("Wizard ingest run failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def quality_audit(ctx: typer.Context):
    """Guided quality audit wizard."""
    try:
        config = get_config(ctx)
        service = WizardService(config)
        service.run_quality_audit()
        typer.echo("✅ Quality audit completed.")
    except Exception as e:
        logger.exception("Wizard quality audit failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)
