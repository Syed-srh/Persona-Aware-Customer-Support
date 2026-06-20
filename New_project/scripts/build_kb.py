"""Build the vector index from knowledge base documents."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.generate_pdf import generate_password_reset_pdf
from src.config import DOCS_DIR
from src.rag import KnowledgeBase


def main() -> None:
    print("Generating PDF knowledge base document...")
    generate_password_reset_pdf()

    print(f"Loading documents from {DOCS_DIR}...")
    kb = KnowledgeBase()
    chunk_count = kb.build_index()
    print(f"Indexed {chunk_count} chunks into vector database.")


if __name__ == "__main__":
    main()
