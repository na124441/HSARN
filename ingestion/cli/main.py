# ingestion/hsarn/cli/main.py

import typer
from pathlib import Path
from typing import Optional

from hsarn_inputv1.ingestion.cli.config import Config, get_config
from hsarn_inputv1.ingestion.cli.logger import configure_logger
from hsarn_inputv1.ingestion.cli.exceptions import CLIError
from hsarn_inputv1.ingestion.cli.output.panels import error_panel

# --------------------------------------------------------------
# Import the *Typer* apps (the objects defined in each command module)
# --------------------------------------------------------------
from hsarn_inputv1.ingestion.cli.commands import (
    sensor_app,
    data_app,
    quality_app,
    storage_app,
    pipeline_app,
    system_app,
    wizard_app,
)

# --------------------------------------------------------------
# Root Typer application
# --------------------------------------------------------------
app = typer.Typer(help="HSARN command‑line interface")

# Register sub‑command groups
app.add_typer(sensor_app,   name="sensor")
app.add_typer(data_app,     name="data")
app.add_typer(quality_app,  name="quality")
app.add_typer(storage_app,  name="storage")
app.add_typer(pipeline_app, name="pipeline")
app.add_typer(system_app,   name="system")
app.add_typer(wizard_app,   name="wizard")

# --------------------------------------------------------------
# Global options (executed before any sub‑command)
# --------------------------------------------------------------
@app.callback()
def main(
    ctx: typer.Context,
    config: Optional[Path] = typer.Option(
        None,
        "--config",
        "-c",
        help="Path to a YAML/JSON configuration file (default: ~/.hsarn/config.yml)",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help="Enable DEBUG‑level logging",
    ),
    version: bool = typer.Option(
        False,
        "--version",
        help="Show HSARN version and exit",
    ),
):
    """
    Global CLI options – executed before any sub‑command.
    """
    if version:
        typer.echo("HSARN CLI v1.0.0")
        raise typer.Exit()

    # Initialise logger according to the ``--verbose`` flag
    configure_logger(verbose)

    # Load configuration (fallback to default location if ``config`` is None)
    conf_path = config if config is not None else None
    ctx.obj = {"config": Config.load(conf_path)}


# --------------------------------------------------------------
# Helper – render a CLIError as a Rich error panel
# --------------------------------------------------------------
def _handle_cli_error(exc: CLIError) -> None:
    """Print the error panel and exit with the error's exit code."""
    typer.echo(error_panel(exc))
    raise typer.Exit(code=exc.exit_code)


# --------------------------------------------------------------
# Entry point – wrap the Typer call in a try/except so we can catch
# CLIError (or any subclass) and render a rich error panel.
# --------------------------------------------------------------
def _run() -> None:
    try:
        app()
    except CLIError as exc:               # our own domain‑specific errors
        _handle_cli_error(exc)
    except Exception as exc:               # any unexpected exception
        # Fallback – render a generic error panel with exit code 1
        typer.echo(error_panel(exc))
        raise typer.Exit(code=1)


if __name__ == "__main__":
    _run()
