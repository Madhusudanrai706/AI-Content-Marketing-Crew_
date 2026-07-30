import sys
from config.logging_setup import setup_logging
setup_logging()

from workflows.content_pipeline import run_pipeline 

if __name__ == "__main__":
    topic = sys.argv[1] if len(sys.argv) > 1 else "The Complete Truth About E20 Fuel in India: Is It Really Safe, Why Petrol Prices Haven't Dropped, Global Oil Economics, Government Policies, Engine Compatibility, Environmental Impact, and Is India Truly Ready?"
    run_pipeline(topic)