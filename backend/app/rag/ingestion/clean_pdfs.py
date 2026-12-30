from pathlib import Path
import json
import re
import unicodedata


PROJECT_ROOT = Path(__file__).resolve().parents[4]

INPUT_DIR = PROJECT_ROOT / "data" / "documents" / "processed" / "extracted"
OUTPUT_DIR = PROJECT_ROOT / "data" / "documents" / "processed" / "cleaned"


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    text = re.sub(r"[ \t]+", " ", text)

    lines = [line.strip() for line in text.splitlines()]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()

