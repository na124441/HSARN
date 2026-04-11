# ingestion/hsarn/cli/helpers/confirm.py

import typer

def confirm_action(prompt: str = "Are you sure?") -> bool:
    """
    Prompt user for confirmation.

    :param prompt: Question to ask
    :return: True if user confirms, False otherwise
    """
    return typer.confirm(prompt)
