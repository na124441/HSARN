# src/cli.py
import random
import click
from pathlib import Path
import sys
import os
import logging
import json

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import the risk predictor
try:
    from hsarn.run_live_prediction import predict_latest_risk_and_confidence

    RISK_PREDICTOR_AVAILABLE = True
    logger.info("Risk predictor module from 'hsarn' package loaded successfully.")
except ImportError as e:
    logger.warning(f"Could not import real risk predictor from 'hsarn', using mock: {e}")
    RISK_PREDICTOR_AVAILABLE = False


    def predict_latest_risk_and_confidence(model_path: str, input_json: str, device: str) -> dict:
        """Fallback mock function"""
        logger.info("Using mock risk predictor")
        risk = random.uniform(0.2, 0.8)
        confidence = random.uniform(0.3, 0.9)
        return {
            "risk": risk,
            "confidence": confidence,
            "latest_sample": {"sample_id": "mock_sample", "timestamp": "2024-01-01T00:00:00Z"}
        }

from .catalog import load_catalogue
from .scoring import autonomy_score
from .splitter import order_and_split
from .utils import filter_by_disaster, pretty_print_tiers


@click.group()
def cli():
    """Adaptive Autonomy Decision Engine CLI"""
    pass


@cli.command()
@click.option('--risk', type=float, help='Risk level (0 to 1) - MANUAL INPUT')
@click.option('--confidence', type=float, help='Confidence level (0 to 1) - MANUAL INPUT')
@click.option('--disaster', required=True, help='Type of disaster')
@click.option('--catalog', default="catalogue/disaster_autonomy_catalogue.json",
              help='Path to the catalogue JSON/YAML')
@click.option('--model-path', type=click.Path(exists=False),
              help='Path to trained model checkpoint (.pt) - for auto risk/confidence')
@click.option('--input-json', type=click.Path(exists=False),
              help='Path to sensor data JSON file - for auto risk/confidence')
@click.option('--device', type=str, default="cpu",
              help='Device for inference (cpu or cuda) - for auto risk/confidence')
def evaluate(risk, confidence, disaster, catalog, model_path, input_json, device):
    """
    Compute autonomy scores and split into tiers.
    """

    # Load catalogue
    try:
        data = load_catalogue(catalog)
    except Exception as e:
        logger.error(f"Failed to load catalogue: {e}")
        raise

    tasks = filter_by_disaster(data["tasks"], disaster)
    resources = filter_by_disaster(data["resources"], disaster)
    authorities = filter_by_disaster(data["authorities"], disaster)

    # Handle risk/confidence input

    # METHOD 1: AI-powered prediction
    if model_path and input_json:
        if RISK_PREDICTOR_AVAILABLE:
            logger.info(f"▶ Using AI model to generate risk/confidence...")
            try:
                result = predict_latest_risk_and_confidence(model_path, input_json, device)
                risk = result["risk"]
                confidence = result["confidence"]
                logger.info(f"  Generated: risk={risk:.3f}, confidence={confidence:.3f}")
            except Exception as e:
                logger.error(f"AI prediction failed: {e}, falling back to random values")
                risk = round(random.uniform(0.1, 0.9), 2)
                confidence = round(random.uniform(0.2, 0.95), 2)
        else:
            logger.warning("Risk predictor not available, using random values")
            risk = round(random.uniform(0.1, 0.9), 2)
            confidence = round(random.uniform(0.2, 0.95), 2)

    # METHOD 2: Manual input or random fallback
    else:
        if risk is None:
            risk = round(random.uniform(0.1, 0.9), 2)
        if confidence is None:
            confidence = round(random.uniform(0.2, 0.95), 2)

        logger.info(f"\n▶ Using risk={risk}, confidence={confidence} for '{disaster}'")

    # Validate ranges
    if not (0 <= risk <= 1):
        raise click.BadParameter("Risk must be between 0 and 1")
    if not (0 <= confidence <= 1):
        raise click.BadParameter("Confidence must be between 0 and 1")

    logger.info(f"▶ Final values: risk={risk}, confidence={confidence} for '{disaster}'")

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

    # Instead of printing to the console, structure the output as JSON
    result_data = {
        "tasks": {
            "human": [item['name'] for item in t_human],
            "assisted": [item['name'] for item in t_assisted],
            "autonomous": [item['name'] for item in t_autonomous],
        },
        "resources": {
            "human": [item['type'] for item in r_human],
            "assisted": [item['type'] for item in r_assisted],
            "autonomous": [item['type'] for item in r_autonomous],
        },
        "authorities": {
            "human": [item['role'] for item in a_human],
            "assisted": [item['role'] for item in a_assisted],
            "autonomous": [item['role'] for item in a_autonomous],
        },
        "inputs": {
            "risk": risk,
            "confidence": confidence,
            "disaster": disaster,
        }
    }

    # Print the result as a JSON string to stdout so the Electron main process can capture it
    print(json.dumps(result_data, indent=4))

if __name__ == "__main__":
    cli()
