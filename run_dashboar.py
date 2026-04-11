# run_dashboard.py

"""
Double-click this file to launch the HSARN Emergency Dashboard.

Requirements:
- Python 3.8+
- Dependencies installed: typer, rich, pyyaml
"""

import sys
import os

# Add the ingestion/ directory to Python path so we can import hsarn.*
project_root = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(project_root, "ingestion")
sys.path.insert(0, src_path)

# Import and run the dashboard
try:
    import asyncio
    from hsarn_inputv1.ingestion.cli.commands.dashboard import run_dashboard
    import typer
    from hsarn_inputv1.ingestion.cli.config import Config
except ImportError as e:
    print("🚨 Import error:", e)
    print("Make sure you have installed the dependencies:")
    print("pip install typer rich pyyaml")
    input("Press Enter to close...")
    sys.exit(1)

if __name__ == "__main__":
    print("🚀 Launching HSARN Emergency Dashboard...")

    # Create a Typer app and register the command
    app = typer.Typer()
    app.command()(run_dashboard)

    try:
        # Run the app with proper context initialization
        app(obj={"config": Config.load()})
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped by user.")
    except Exception as e:
        print(f"🚨 Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to close...")
