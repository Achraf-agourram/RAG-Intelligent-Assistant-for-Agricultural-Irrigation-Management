from pathlib import Path
import json
import tiktoken

from langchain_text_splitters import RecursiveCharacterTextSplitter


PROJECT_ROOT = Path(__file__).resolve().parents[4]

INPUT_DIR = PROJECT_ROOT / "data" / "documents" / "processed" / "cleaned"
OUTPUT_DIR = PROJECT_ROOT / "data" / "documents" / "processed" / "chunks"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 120

ENCODING = tiktoken.get_encoding("cl100k_base")

SPLITTER = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    encoding_name="cl100k_base",
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP
)


def chunk_document(input_path: Path):
    data = json.loads(input_path.read_text(encoding="utf-8"))

    chunks = []

    for page in data["pages"]:
        page_text = page["text"].strip()

        if not page_text:
            continue

        page_chunks = SPLITTER.split_text(page_text)

        for page_chunk_index, chunk_text in enumerate(page_chunks, start=1):
            chunk_index = len(chunks) + 1

            chunks.append({
                "page_content": chunk_text,
                "metadata": {
                    "document_id": data["document_id"],
                    "document_title": data["document_title"],
                    "source_url": data["source_url"],
                    "page_number": page["page_number"],
                    "chunk_id": f"{data['document_id']}_{page['page_number']:03d}_{page_chunk_index:03d}",
                    "chunk_index": chunk_index,
                    "token_count": len(ENCODING.encode(chunk_text))
                }
            })

    output_data = {
        "document_id": data["document_id"],
        "document_title": data["document_title"],
        "source_url": data["source_url"],
        "chunk_count": len(chunks),
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "chunks": chunks
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / input_path.name

    output_path.write_text(
        json.dumps(output_data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"Document: {data['document_title']}")
    print(f"Total chunks: {len(chunks)}")
    print(f"Average tokens: {sum(c['metadata']['token_count'] for c in chunks) / max(len(chunks), 1):.2f}")
    print(f"Saved to: {output_path}")


def main():
    for input_path in INPUT_DIR.glob("*.json"):
        chunk_document(input_path)


if __name__ == "__main__":
    main()