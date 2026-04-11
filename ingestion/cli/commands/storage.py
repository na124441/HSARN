# ingestion/hsarn/cli/commands/storage.py

import typer
from hsarn_inputv1.ingestion.cli.output.tables import file_table
from hsarn_inputv1.ingestion.core.services.storage_service import StorageService
from hsarn_inputv1.ingestion.cli.config import get_config
from hsarn_inputv1.ingestion.cli.logger import get_logger
from hsarn_inputv1.ingestion.cli.output.panels import error_panel
app = typer.Typer(help="Manage storage repositories.")

logger = get_logger(__name__)

@app.command()
def files_list(ctx: typer.Context):
    """List stored files."""
    try:
        config = get_config(ctx)
        service = StorageService(config)
        files = service.list_files()
        typer.echo(file_table(files))
    except Exception as e:
        logger.exception("Storage files list failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def files_delete(ctx: typer.Context, uri: str):
    """Delete a stored file."""
    try:
        config = get_config(ctx)
        service = StorageService(config)
        service.delete_file(uri)
        typer.echo("✅ File deleted.")
    except Exception as e:
        logger.exception("Storage file delete failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)

@app.command()
def db_backup(ctx: typer.Context, dest: str):
    """Backup the database."""
    try:
        config = get_config(ctx)
        service = StorageService(config)
        service.backup_database(dest)
        typer.echo(f"✅ Database backed up to {dest}.")
    except Exception as e:
        logger.exception("Storage db backup failed")
        typer.echo(error_panel(e))
        raise typer.Exit(code=1)
