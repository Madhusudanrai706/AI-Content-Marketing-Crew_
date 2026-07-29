import sys
from config.logging_setup import setup_logging
setup_logging()

from workflows.content_pipeline import run_pipeline 

if __name__ == "__main__":
    topic = sys.argv[1] if len(sys.argv) > 1 else "Future of Ai in 2027-2030"
    run_pipeline(topic)