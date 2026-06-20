from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from langchain_community.document_loaders import Docx2txtLoader, PyPDFLoader, TextLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import DOCS_DIR, load_config


@dataclass
class RetrievedChunk:
    content: str
    source: str
    section: str
    page: int | None
    score: float


@dataclass
class RetrievalResult:
    chunks: list[RetrievedChunk] = field(default_factory=list)
    max_score: float = 0.0
    has_results: bool = False


def _load_document(path: Path) -> list[Document]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        loader = PyPDFLoader(str(path))
    elif suffix == ".md":
        loader = TextLoader(str(path), encoding="utf-8")
    elif suffix == ".docx":
        loader = Docx2txtLoader(str(path))
    elif suffix == ".txt":
        loader = TextLoader(str(path), encoding="utf-8")
    else:
        return []

    docs = loader.load()
    for doc in docs:
        doc.metadata["source"] = path.name
        if "page" not in doc.metadata:
            doc.metadata["page"] = doc.metadata.get("page_number")
    return docs


def load_all_documents(docs_dir: Path | None = None) -> list[Document]:
    docs_dir = docs_dir or DOCS_DIR
    all_docs: list[Document] = []
    for path in sorted(docs_dir.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".pdf", ".md", ".txt", ".docx"}:
            all_docs.extend(_load_document(path))
    return all_docs


def _section_from_metadata(metadata: dict[str, Any]) -> str:
    for key in ("section", "Header 1", "title"):
        if metadata.get(key):
            return str(metadata[key])
    source = metadata.get("source", "unknown")
    page = metadata.get("page")
    if page is not None:
        return f"{source} - Page {page}"
    return str(source)


class KnowledgeBase:
    def __init__(self, persist_directory: str | None = None):
        config = load_config()
        rag_config = config["rag"]
        self.top_k = rag_config["top_k"]
        self.min_score = config["escalation"]["min_retrieval_score"]

        persist_dir = persist_directory or rag_config["persist_directory"]
        self.embeddings = HuggingFaceEmbeddings(
            model_name=rag_config["embedding_model"],
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=rag_config["chunk_size"],
            chunk_overlap=rag_config["chunk_overlap"],
            separators=["\n## ", "\n### ", "\n\n", "\n", " "],
        )
        self.persist_directory = persist_dir
        self.vectorstore: Chroma | None = None

    def build_index(self, docs_dir: Path | None = None) -> int:
        documents = load_all_documents(docs_dir)
        if not documents:
            raise FileNotFoundError(f"No documents found in {docs_dir or DOCS_DIR}")

        chunks: list[Document] = []
        for doc in documents:
            source = doc.metadata.get("source", "unknown")
            page = doc.metadata.get("page")
            for i, chunk in enumerate(self.text_splitter.split_documents([doc])):
                chunk.metadata["source"] = source
                chunk.metadata["section"] = _section_from_metadata(doc.metadata)
                chunk.metadata["chunk_index"] = i
                if page is not None:
                    chunk.metadata["page"] = page
                chunks.append(chunk)

        self.vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            persist_directory=self.persist_directory,
        )
        return len(chunks)

    def load_index(self) -> None:
        self.vectorstore = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=self.embeddings,
        )

    def retrieve(self, query: str) -> RetrievalResult:
        if self.vectorstore is None:
            self.load_index()

        assert self.vectorstore is not None
        results = self.vectorstore.similarity_search_with_score(query, k=self.top_k)

        chunks: list[RetrievedChunk] = []
        max_score = 0.0
        for doc, distance in results:
            score = round(1.0 / (1.0 + float(distance)), 4)
            max_score = max(max_score, score)
            chunks.append(
                RetrievedChunk(
                    content=doc.page_content,
                    source=str(doc.metadata.get("source", "unknown")),
                    section=str(doc.metadata.get("section", "unknown")),
                    page=doc.metadata.get("page"),
                    score=score,
                )
            )

        return RetrievalResult(
            chunks=chunks,
            max_score=max_score,
            has_results=len(chunks) > 0,
        )
