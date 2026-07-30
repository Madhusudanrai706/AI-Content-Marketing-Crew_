import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    raise RuntimeError("❌ OPENROUTER_API_KEY missing. Copy .env.example -> .env and add your key.")

MODEL = os.getenv("MODEL", "openrouter/qwen/qwen-2.5-72b-instruct")
PROCESS_TYPE = os.getenv("PROCESS_TYPE", "sequential").lower()   # reserved; live pipeline uses the feedback loop
MAX_EDITOR_LOOPS = int(os.getenv("MAX_EDITOR_LOOPS", os.getenv("MAX_REVISIONS", "2")))

OUTPUT_DIR = BASE_DIR / "output"