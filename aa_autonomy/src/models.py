# src/cli.py
import random
import click
from pathlib import Path
from .catalog import load_catalogue
from .scoring import autonomy_score
from .splitter import order_and_split
from .utils import filter_by_disaster, pretty_print_tiers


@click.group()
def cli():
    """Adaptive Autonomy Decision Engine CLI"""
    pass


@cli.command()
@click.option('--risk', type=float, help='Risk level (0 to 1)')
@click.option('--confidence', type=float, help='Confidence level (0 to 1)')
@click.option('--disaster', required=True, help='Type of disaster')
@click.option('--catalog', default="catalogue/disaster_autonomy_catalogue.json",
              help='Path to the catalogue JSON/YAML')
def evaluate(risk, confidence, disaster, catalog):
    # Load catalogue
    data = load_catalogue(catalog)

    tasks = filter_by_disaster(data["tasks"], disaster)
    resources = filter_by_disaster(data["resources"], disaster)
    authorities = filter_by_disaster(data["authorities"], disaster)

    # Auto-generate if missing
    if risk is None:
        risk = round(random.uniform(0.1, 0.9), 2)
    if confidence is None:
        confidence = round(random.uniform(0.2, 0.95), 2)

    print(f"\n▶ Using risk={risk}, confidence={confidence} for '{disaster}'")

    # Score all
    def annotate(items):
        scored = []
        for item in items:
            score = autonomy_score(item["importance"], risk, confidence)
            scored.append({**item, "autonomy_score": score})
        return scored

    scored_tasks = annotate(tasks)
    scored_resources = annotate(resources)
    scored_authorities = annotate(authorities)

    # Split into tiers
    t_human, t_assisted, t_autonomous = order_and_split(scored_tasks)
    r_human, r_assisted, r_autonomous = order_and_split(scored_resources)
    a_human, a_assisted, a_autonomous = order_and_split(scored_authorities)

    # Display
    pretty_print_tiers("Tasks", t_human, t_assisted, t_autonomous)
    pretty_print_tiers("Resources", r_human, r_assisted, r_autonomous)
    pretty_print_tiers("Authorities", a_human, a_assisted, a_autonomous)


if __name__ == "__main__":
    cli()
