# ingestion/hsarn/cli/commands/quality.py

import typer
from hsarn_inputv1.ingestion.cli.output.panels import quality_report_panel
from hsarn_inputv1.ingestion.cli.output.charts import quality_trend_chart
from hsarn_inputv1.ingestion.cli.output.panels import error_panel
from hsarn_inputv1.ingestion.core.services.quality_service import QualityService
from hsarn_inputv1.ingestion.cli.config import get_config
from hsarn_inputv1.ingestion.cli.logger import get_logger

app = typer.Typer(help="Quality assessment and metrics.")

logger = get_logger(__name__)

@app.command()
def assess(ctx: typer.Context, record_id: str):
    """Assess quality of a data record."""
    try:
        config = get_config(ctx)
        service = QualityService(config)
        report = service.assess_record(record_id)
        typer.echo(quality_report_panel(report))
    except Exception as e:
        logger.exception("Quality assess failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def trends(ctx: typer.Context):
    """Show quality trends."""
    try:
        config = get_config(ctx)
        service = QualityService(config)
        trends_data = service.get_quality_trends()
        typer.echo(quality_trend_chart(trends_data))
    except Exception as e:
        logger.exception("Quality trends failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)
