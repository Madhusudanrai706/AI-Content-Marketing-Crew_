import sys
import warnings
from config.logging_setup import setup_logging
setup_logging()

from workflows.content_pipeline import run_pipeline
from utils.file_writer import final_path_for

warnings.filterwarnings("ignore", category=ResourceWarning)
warnings.filterwarnings("ignore", message=r"(?i).*unclosed.*")
warnings.filterwarnings("ignore", message=r"(?i).*Enable tracemalloc.*")

DEFAULT_TOPIC = ("The Complete Truth About E20 Fuel in India: Is It Really Safe, Why Petrol Prices Haven't Dropped, "
                 "Global Oil Economics, Government Policies, Engine Compatibility, Environmental Impact, and Is India Truly Ready?")

if __name__ == "__main__":
    reuse = "--reuse" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--reuse"]
    topic = args[0] if args else DEFAULT_TOPIC

    if reuse:
        p = final_path_for(topic)
        if p.exists():
            print(f"\n  REUSE: saved article already exists for this topic -> {p}")
            print("   Open it directly in your editor. (Run WITHOUT --reuse to regenerate/overwrite.)")
            sys.exit(0)

    run_pipeline(topic)