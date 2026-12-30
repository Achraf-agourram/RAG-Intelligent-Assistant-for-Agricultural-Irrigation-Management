from pathlib import Path
import json
import requests
import fitz


PROJECT_ROOT = Path(__file__).resolve().parents[4]

RAW_DIR = PROJECT_ROOT / "data" / "documents" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "data" / "documents" / "processed" / "extracted"

DOCUMENTS = {
    "small_acreage_guide": {
        "title": "Small Acreage Irrigation Guide",
        "url": "https://extension.usu.edu/smallfarms/files/smallfarm-irr-guide.pdf",
        "filename": "smallfarm-irr-guide.pdf"
    },
    "4rs_irrigation_management": {
        "title": "4R's of Irrigation Management",
        "url": "https://extension.usu.edu/crops/research/4rs-of-irrigation-management.pdf",
        "filename": "4rs-of-irrigation-management.pdf"
    }
}


def download_pdf(url: str, destination: Path):
    destination.parent.mkdir(parents=True, exist_ok=True)

    if not destination.exists():
        response = requests.get(
            url,
            timeout=60,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()
        destination.write_bytes(response.content)

    if not destination.read_bytes().startswith(b"%PDF"):
        raise ValueError(f"Invalid PDF file: {destination.name}")


def extract_pdf(document_id: str, document: dict):
    pdf_path = RAW_DIR / document["filename"]
    output_path = OUTPUT_DIR / f"{document_id}.json"

    download_pdf(document["url"], pdf_path)

    pages = []
    empty_pages = []

    with fitz.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text", sort=True).strip()

            if not text:
                empty_pages.append(page_number)

            pages.append({
                "page_number": page_number,
                "text": text
            })

        extracted_data = {
            "document_id": document_id,
            "document_title": document["title"],
            "source_url": document["url"],
            "page_count": len(pdf),
            "pages_without_text": empty_pages,
            "pages": pages
        }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        json.dumps(extracted_data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"{document['title']}: {len(pages)} pages extracted")
    print(f"Pages without text: {empty_pages}")
    print(f"Saved to: {output_path}")


def main():
    for document_id, document in DOCUMENTS.items():
        extract_pdf(document_id, document)


if __name__ == "__main__":
    main()