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


def clean_document(input_path: Path):
    data = json.loads(input_path.read_text(encoding="utf-8"))

    cleaned_pages = []
    empty_pages = []

    for page in data["pages"]:
        cleaned = clean_text(page["text"])

        if cleaned:
            cleaned_pages.append({
                "page_number": page["page_number"],
                "text": cleaned
            })
        else:
            empty_pages.append(page["page_number"])

    data["pages"] = cleaned_pages
    data["pages_without_text"] = sorted(
        set(data.get("pages_without_text", []) + empty_pages)
    )
    data["pages_with_text"] = len(cleaned_pages)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / input_path.name

    output_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"Processed: {data['document_title']}")
    print(f"Pages with text: {len(cleaned_pages)}")
    print(f"Pages without text: {data['pages_without_text']}")
    print(f"Saved to: {output_path}")


def main():
    for input_path in INPUT_DIR.glob("*.json"):
        clean_document(input_path)


if __name__ == "__main__":
    main()