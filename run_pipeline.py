"""
Master Execution Pipeline for Bluestock MF Capstone.
This script orchestrates the entire data processing, analysis, and metric generation pipeline.
"""
import os
import subprocess
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def run_script(script_name):
    """Executes a python script and logs its completion."""
    script_path = Path("scripts") / script_name
    if not script_path.exists():
        logging.error(f"Script {script_path} not found.")
        return False
    
    logging.info(f"Starting execution of: {script_name}")
    try:
        subprocess.run(["python", str(script_path)], check=True)
        logging.info(f"Successfully completed: {script_name}")
        return True
    except subprocess.CalledProcessError as e:
        logging.error(f"Error executing {script_name}. Exit code: {e.returncode}")
        return False

def main():
    """Main pipeline execution."""
    logging.info("--- Bluestock MF Data Pipeline Started ---")
    
    scripts_to_run = [
        "etl_pipeline.py",
        "performance_metrics.py",
        "advanced_analytics.py"
    ]
    
    for script in scripts_to_run:
        success = run_script(script)
        if not success:
            logging.error("Pipeline aborted due to script failure.")
            return

    logging.info("--- All Data Pipelines Executed Successfully ---")
    logging.info("To view the dashboard, run: streamlit run dashboard/app.py")

if __name__ == "__main__":
    main()
