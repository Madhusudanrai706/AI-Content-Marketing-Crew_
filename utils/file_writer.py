from config.settings import OUTPUT_DIR

def save(stage: str, filename: str, content: str):
    """Save a stage's output to output/<stage>/<filename>. Returns the Path."""
    folder = OUTPUT_DIR / stage
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / filename
    path.write_text(content or "", encoding="utf-8")
    return path