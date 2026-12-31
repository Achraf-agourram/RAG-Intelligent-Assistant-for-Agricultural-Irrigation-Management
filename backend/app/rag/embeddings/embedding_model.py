import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "BAAI/bge-m3"


def load_embedding_model() -> SentenceTransformer:
    return SentenceTransformer(MODEL_NAME)


def generate_embeddings(
    model: SentenceTransformer,
    texts: list[str]
) -> np.ndarray:
    return model.encode(
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=True
    )


def main():
    model = load_embedding_model()

    texts = [
        "Proper irrigation scheduling reduces water losses.",
        "Farmers should monitor soil moisture to optimize irrigation.",
        "Python is a programming language."
    ]

    embeddings = generate_embeddings(model, texts)

    print("Number of texts:", len(texts))
    print("Embeddings shape:", embeddings.shape)
    print("Vector dimensions:", embeddings.shape[1])

    similarities = embeddings @ embeddings.T

    print("Similarity matrix:")
    print(similarities)


if __name__ == "__main__":
    main()
