
"""
Dynamic Multi-Source RAG Chatbot using LangChain, FAISS, Ollama and Gradio.

This single-file application upgrades the earlier static PDF chatbot into a dynamic,
user-friendly RAG chatbot where users can upload files, add website URLs, paste raw
text, build/rebuild a vector index, and chat with context-aware history.

Key features:
- Dynamic inputs: PDF, DOCX, TXT, Markdown, CSV, Excel, images with optional OCR,
  website URLs, and pasted text.
- RAG pipeline: loading, cleaning, metadata enrichment, chunking, embeddings,
  FAISS indexing, MMR retrieval, score filtering, lightweight reranking, and grounded
  response generation.
- Conversation memory: history-aware query rewriting and contextual chat.
- Loop engineering: retrieve -> answer -> self-check/refine loop for more accurate,
  grounded answers.
- User-friendly Gradio UI with upload panel, build status, parameter controls, chat,
  source preview, and clear/reset actions.
- Rich logging with visual icons and properly documented classes/functions.

Create Virtual Environment:
    python -m venv .venv
    source .venv/bin/activate  # Linux/macOS
    .venv\Scripts\activate     # Windows

Recommended install:
    pip install gradio python-dotenv requests beautifulsoup4 pandas openpyxl pypdf python-docx pillow langchain langchain-community langchain-core langchain-text-splitters langchain-ollama faiss-cpu

Optional OCR support:
    pip install pytesseract
    # Also install the Tesseract binary separately if OCR is required.

Ollama setup:
    ollama pull granite-embedding:latest
    ollama pull llama3

Create .env file with your LangSmith API key and Ollama settings (see .env.example).
    LANGSMITH_TRACING=true
    LANGSMITH_API_KEY=your_langsmith_api_key_here
    LANGSMITH_PROJECT=personal-local-chatbot
    LANGSMITH_ENDPOINT=https://api.smith.langchain.com

    OLLAMA_BASE_URL=http://localhost:11434
    OLLAMA_EMBEDDING_MODEL=granite-embedding:latest
    OLLAMA_LLM_MODEL=llama3
    
Run:
    python chatbot.py

Author: Shravendra Kumar Singh
"""

from __future__ import annotations

import csv
import hashlib
import json
import logging
import os
import re
import shutil
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple
from urllib.parse import urlparse

import gradio as gr
import pandas as pd
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from PIL import Image

from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import PromptTemplate
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

try:
    import pytesseract  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    pytesseract = None


# =============================================================================
# Logging Configuration
# =============================================================================

LOGGER = logging.getLogger("dynamic-rag-chatbot")


class IconFormatter(logging.Formatter):
    """Custom log formatter that adds visual icons based on log level."""

    ICONS = {
        logging.DEBUG: "🔍",
        logging.INFO: "✅",
        logging.WARNING: "⚠️",
        logging.ERROR: "❌",
        logging.CRITICAL: "🚨",
    }

    def format(self, record: logging.LogRecord) -> str:
        record.icon = self.ICONS.get(record.levelno, "ℹ️")
        return super().format(record)


def configure_logging(level: str = "INFO") -> None:
    """
    Configure application-wide logging with readable icons and timestamps.

    Args:
        level: Logging level name. Example: INFO, DEBUG, WARNING.
    """
    LOGGER.setLevel(getattr(logging, level.upper(), logging.INFO))
    LOGGER.handlers.clear()

    handler = logging.StreamHandler(sys.stdout)
    formatter = IconFormatter(
        fmt="%(asctime)s | %(icon)s %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    LOGGER.addHandler(handler)
    LOGGER.propagate = False


# =============================================================================
# Configuration
# =============================================================================

@dataclass(frozen=True)
class RAGChatbotConfig:
    """Immutable configuration for the dynamic RAG chatbot."""

    app_title: str = "Multi RAG Assistant"
    app_subtitle: str = "Upload documents, images, URLs, or text — then ask questions with context."

    ollama_base_url: str = field(default_factory=lambda: os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"))
    llm_model: str = field(default_factory=lambda: os.getenv("OLLAMA_LLM_MODEL", "llama3"))
    embedding_model: str = field(default_factory=lambda: os.getenv("OLLAMA_EMBEDDING_MODEL", "granite-embedding:latest"))

    index_dir: Path = field(default_factory=lambda: Path(os.getenv("RAG_INDEX_DIR", "dynamic_rag_index")))
    upload_dir: Path = field(default_factory=lambda: Path(os.getenv("RAG_UPLOAD_DIR", "dynamic_rag_uploads")))

    chunk_size: int = int(os.getenv("RAG_CHUNK_SIZE", "900"))
    chunk_overlap: int = int(os.getenv("RAG_CHUNK_OVERLAP", "150"))
    fetch_k: int = int(os.getenv("RAG_FETCH_K", "24"))
    top_k: int = int(os.getenv("RAG_TOP_K", "6"))
    min_relevance_score: float = float(os.getenv("RAG_MIN_RELEVANCE_SCORE", "0.08"))
    max_context_chars: int = int(os.getenv("RAG_MAX_CONTEXT_CHARS", "9000"))
    request_timeout_seconds: int = int(os.getenv("RAG_REQUEST_TIMEOUT", "20"))

    temperature: float = float(os.getenv("RAG_TEMPERATURE", "0.1"))
    max_generation_loops: int = int(os.getenv("RAG_MAX_GENERATION_LOOPS", "2"))

    langsmith_tracing: str = field(default_factory=lambda: os.getenv("LANGSMITH_TRACING", "false"))
    langsmith_project: str = field(default_factory=lambda: os.getenv("LANGSMITH_PROJECT", "dynamic-rag-chatbot"))


# =============================================================================
# Utility Helpers
# =============================================================================

def configure_langsmith(config: RAGChatbotConfig) -> None:
    """
    Configure LangSmith tracing using environment variables when enabled.

    Args:
        config: Runtime application configuration.
    """
    os.environ["LANGSMITH_TRACING"] = config.langsmith_tracing
    os.environ.setdefault("LANGSMITH_PROJECT", config.langsmith_project)
    if config.langsmith_tracing.lower() == "true":
        LOGGER.info("🧪 LangSmith tracing enabled for project: %s", os.environ.get("LANGSMITH_PROJECT"))
    else:
        LOGGER.info("🧪 LangSmith tracing disabled")


def safe_text(value: Any) -> str:
    """Return clean string text for any value."""
    if value is None:
        return ""
    text = str(value)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def stable_id(text: str) -> str:
    """Generate a stable short hash ID for text/metadata."""
    return hashlib.sha256(text.encode("utf-8", errors="ignore")).hexdigest()[:12]


def ensure_dirs(config: RAGChatbotConfig) -> None:
    """Create required working directories if they do not already exist."""
    config.index_dir.mkdir(parents=True, exist_ok=True)
    config.upload_dir.mkdir(parents=True, exist_ok=True)


# =============================================================================
# Document Loading
# =============================================================================

class MultiSourceDocumentLoader:
    """
    Loads documents from user-uploaded files, website URLs, and pasted text.

    Supported file types:
    - PDF: via PyPDFLoader
    - DOCX: via Docx2txtLoader
    - TXT/MD/PY/JSON/YAML/XML/HTML/CSS/JS: via TextLoader
    - CSV/XLSX: converted to readable text rows
    - PNG/JPG/JPEG/BMP/TIFF/WEBP: optional OCR using pytesseract
    """

    TEXT_EXTENSIONS = {".txt", ".md", ".markdown", ".py", ".json", ".yaml", ".yml", ".xml", ".html", ".css", ".js", ".java", ".log"}
    IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}

    def __init__(self, config: RAGChatbotConfig) -> None:
        self.config = config

    def load_all(self, files: Optional[List[str]], urls_text: str, raw_text: str) -> List[Document]:
        """
        Load all provided user content into LangChain Document objects.

        Args:
            files: List of temporary file paths from Gradio.
            urls_text: Newline/comma separated website URLs.
            raw_text: Direct pasted text.

        Returns:
            List of loaded and metadata-enriched documents.
        """
        start = time.time()
        documents: List[Document] = []

        if files:
            for file_path in files:
                try:
                    documents.extend(self.load_file(Path(file_path)))
                except Exception as exc:
                    LOGGER.exception("❌ Failed to load file %s: %s", file_path, exc)

        urls = self._parse_urls(urls_text)
        for url in urls:
            try:
                documents.extend(self.load_url(url))
            except Exception as exc:
                LOGGER.exception("❌ Failed to load URL %s: %s", url, exc)

        if raw_text and raw_text.strip():
            documents.append(
                Document(
                    page_content=raw_text.strip(),
                    metadata={"source": "pasted_text", "source_type": "text", "doc_id": stable_id(raw_text)},
                )
            )
            LOGGER.info("📝 Loaded pasted text input")

        cleaned = self._clean_documents(documents)
        LOGGER.info("📚 Total loaded documents: %d in %.2fs", len(cleaned), time.time() - start)
        return cleaned

    def load_file(self, file_path: Path) -> List[Document]:
        """
        Load one local file and return extracted documents.

        Args:
            file_path: Path to the uploaded file.

        Returns:
            Documents extracted from the file.
        """
        suffix = file_path.suffix.lower()
        stored_path = self._store_uploaded_file(file_path)
        LOGGER.info("📄 Loading file: %s", stored_path.name)

        if suffix == ".pdf":
            docs = PyPDFLoader(str(stored_path)).load()
        elif suffix == ".docx":
            docs = Docx2txtLoader(str(stored_path)).load()
        elif suffix in self.TEXT_EXTENSIONS:
            docs = TextLoader(str(stored_path), encoding="utf-8", autodetect_encoding=True).load()
        elif suffix == ".csv":
            docs = self._load_csv(stored_path)
        elif suffix in {".xlsx", ".xls"}:
            docs = self._load_excel(stored_path)
        elif suffix in self.IMAGE_EXTENSIONS:
            docs = self._load_image_ocr(stored_path)
        else:
            LOGGER.warning("⚠️ Unsupported file type skipped: %s", stored_path.name)
            return []

        for idx, doc in enumerate(docs):
            doc.metadata.update({
                "source": stored_path.name,
                "source_path": str(stored_path),
                "source_type": suffix.replace(".", "") or "file",
                "doc_id": stable_id(f"{stored_path.name}-{idx}-{doc.page_content[:200]}"),
            })
        LOGGER.info("✅ Loaded %d document section(s) from %s", len(docs), stored_path.name)
        return docs

    def load_url(self, url: str) -> List[Document]:
        """
        Load text content from a website URL using requests and BeautifulSoup.

        Args:
            url: Website URL to fetch.

        Returns:
            A single Document containing cleaned page text.
        """
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"}:
            raise ValueError(f"Invalid URL scheme for {url}")

        LOGGER.info("🌐 Fetching URL: %s", url)
        response = requests.get(
            url,
            timeout=self.config.request_timeout_seconds,
            headers={"User-Agent": "DynamicRAGChatbot/1.0"},
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg", "header", "footer", "nav"]):
            tag.decompose()
        title = safe_text(soup.title.string if soup.title else parsed.netloc)
        text = safe_text(soup.get_text(" "))
        if not text:
            return []
        return [Document(page_content=f"Title: {title}\nURL: {url}\n\n{text}", metadata={"source": url, "title": title, "source_type": "website", "doc_id": stable_id(url)})]

    def _store_uploaded_file(self, file_path: Path) -> Path:
        """Copy uploaded temporary file into the application upload directory."""
        destination = self.config.upload_dir / file_path.name
        if file_path.resolve() != destination.resolve():
            shutil.copy2(file_path, destination)
        return destination

    def _parse_urls(self, urls_text: str) -> List[str]:
        """Parse comma/newline separated URLs and remove duplicates."""
        if not urls_text:
            return []
        raw_urls = re.split(r"[,\n\r\t ]+", urls_text)
        seen, urls = set(), []
        for item in raw_urls:
            item = item.strip()
            if item and item not in seen:
                seen.add(item)
                urls.append(item)
        return urls

    def _load_csv(self, path: Path) -> List[Document]:
        """Load CSV rows as readable text documents."""
        df = pd.read_csv(path)
        text = self._dataframe_to_text(df, source_name=path.name)
        return [Document(page_content=text, metadata={"source": path.name, "source_type": "csv"})]

    def _load_excel(self, path: Path) -> List[Document]:
        """Load Excel sheets as readable text documents."""
        sheets = pd.read_excel(path, sheet_name=None, engine="openpyxl" if path.suffix.lower() == ".xlsx" else None)
        docs: List[Document] = []
        for sheet_name, df in sheets.items():
            text = self._dataframe_to_text(df, source_name=f"{path.name}::{sheet_name}")
            docs.append(Document(page_content=text, metadata={"source": path.name, "sheet": sheet_name, "source_type": "excel"}))
        return docs

    def _dataframe_to_text(self, df: pd.DataFrame, source_name: str) -> str:
        """Convert a dataframe into compact row-wise text for RAG indexing."""
        if df.empty:
            return f"Source: {source_name}\nNo rows found."
        lines = [f"Source: {source_name}", f"Columns: {', '.join(map(str, df.columns))}"]
        for idx, row in df.fillna("").head(1000).iterrows():
            row_text = "; ".join(f"{col}: {safe_text(row[col])}" for col in df.columns)
            lines.append(f"Row {idx + 1}: {row_text}")
        return "\n".join(lines)

    def _load_image_ocr(self, path: Path) -> List[Document]:
        """Extract text from image using pytesseract when available."""
        if pytesseract is None:
            LOGGER.warning("⚠️ OCR skipped for %s because pytesseract is not installed", path.name)
            return [Document(page_content=f"Image uploaded: {path.name}. OCR is not available because pytesseract is not installed.", metadata={"source": path.name, "source_type": "image"})]
        image = Image.open(path)
        text = pytesseract.image_to_string(image)
        if not text.strip():
            text = f"Image uploaded: {path.name}. No readable text detected by OCR."
        return [Document(page_content=text, metadata={"source": path.name, "source_type": "image_ocr"})]

    def _clean_documents(self, docs: List[Document]) -> List[Document]:
        """Normalize whitespace and remove empty/duplicate documents."""
        cleaned: List[Document] = []
        seen = set()
        for doc in docs:
            text = safe_text(doc.page_content)
            if not text:
                continue
            key = stable_id(text[:2000])
            if key in seen:
                continue
            seen.add(key)
            doc.page_content = text
            cleaned.append(doc)
        return cleaned


# =============================================================================
# RAG Engine
# =============================================================================

class DynamicRAGService:
    """
    Senior-engineered RAG service that manages chunking, embedding, indexing,
    retrieval, filtering, reranking, loop-based answer refinement, and memory.
    """

    def __init__(self, config: RAGChatbotConfig) -> None:
        self.config = config
        self.embeddings = OllamaEmbeddings(model=config.embedding_model, base_url=config.ollama_base_url)
        self.llm = ChatOllama(model=config.llm_model, base_url=config.ollama_base_url, temperature=config.temperature)
        self.vectorstore: Optional[FAISS] = None
        self.history: List[Any] = []
        self.last_sources: List[Document] = []
        self.loader = MultiSourceDocumentLoader(config)
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        LOGGER.info("🤖 RAG service initialized with LLM=%s, Embeddings=%s", config.llm_model, config.embedding_model)

    def build_index(self, files: Optional[List[str]], urls_text: str, raw_text: str, reset_index: bool = True) -> str:
        """
        Build or rebuild the FAISS vector index from dynamic user inputs.

        Args:
            files: Uploaded file paths.
            urls_text: Website URL input.
            raw_text: Pasted text input.
            reset_index: If true, creates a fresh index. If false, appends to existing index.

        Returns:
            Human-readable build summary.
        """
        started = time.time()
        documents = self.loader.load_all(files, urls_text, raw_text)
        if not documents:
            msg = "⚠️ No valid content found. Please upload supported files, add URL(s), or paste text."
            LOGGER.warning(msg)
            return msg

        chunks = self._chunk_documents(documents)
        if not chunks:
            msg = "⚠️ Content was loaded, but no chunks were generated. Try larger/cleaner input."
            LOGGER.warning(msg)
            return msg

        if reset_index or self.vectorstore is None:
            LOGGER.info("🧠 Creating fresh FAISS index with %d chunks", len(chunks))
            self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
        else:
            LOGGER.info("➕ Adding %d chunks to existing FAISS index", len(chunks))
            self.vectorstore.add_documents(chunks)

        self._save_index()
        duration = time.time() - started
        source_count = len({doc.metadata.get("source", "unknown") for doc in documents})
        summary = f"✅ Knowledge base ready: {source_count} source(s), {len(documents)} section(s), {len(chunks)} chunk(s). Build time: {duration:.2f}s"
        LOGGER.info(summary)
        return summary

    def load_existing_index(self) -> str:
        """Load an existing FAISS index from disk when available."""
        try:
            if not (self.config.index_dir / "index.faiss").exists():
                return "ℹ️ No saved FAISS index found yet. Build a knowledge base first."
            self.vectorstore = FAISS.load_local(str(self.config.index_dir), self.embeddings, allow_dangerous_deserialization=True)
            LOGGER.info("📦 Existing FAISS index loaded from %s", self.config.index_dir)
            return "✅ Existing knowledge base loaded successfully."
        except Exception as exc:
            LOGGER.exception("❌ Failed to load existing index: %s", exc)
            return f"❌ Failed to load existing index: {exc}"

    def reset(self) -> str:
        """Clear vectorstore, chat history, sources, and persisted index/upload files."""
        self.vectorstore = None
        self.history.clear()
        self.last_sources.clear()
        if self.config.index_dir.exists():
            shutil.rmtree(self.config.index_dir)
        if self.config.upload_dir.exists():
            shutil.rmtree(self.config.upload_dir)
        ensure_dirs(self.config)
        LOGGER.info("🧹 Application state reset")
        return "🧹 Reset completed. Upload content and rebuild the knowledge base."

    def clear_chat(self) -> Tuple[List[Tuple[str, str]], str]:
        """Clear chat memory but keep the built knowledge base."""
        self.history.clear()
        self.last_sources.clear()
        LOGGER.info("💬 Chat history cleared")
        return [], "💬 Chat history cleared. Knowledge base is still available."

    def answer(self, question: str, top_k: int, min_score: float, use_history: bool, use_loop_refinement: bool) -> Tuple[str, str]:
        """
        Answer a user question using history-aware RAG.

        Args:
            question: User question.
            top_k: Number of final context chunks to use.
            min_score: Minimum rerank relevance score.
            use_history: Whether to rewrite question using chat history.
            use_loop_refinement: Whether to run a self-check/refinement loop.

        Returns:
            Tuple of final answer markdown and source preview markdown.
        """
        if not question or not question.strip():
            return "Please enter a question.", ""
        if self.vectorstore is None:
            return "⚠️ Please build or load a knowledge base first.", ""

        LOGGER.info("❓ User question: %s", question)
        standalone_question = self._rewrite_question(question) if use_history and self.history else question.strip()
        LOGGER.info("🔁 Standalone question: %s", standalone_question)

        retrieved = self._retrieve(standalone_question, fetch_k=max(top_k * 4, self.config.fetch_k))
        reranked = self._rerank_and_filter(standalone_question, retrieved, top_k=top_k, min_score=min_score)
        self.last_sources = [doc for doc, _score in reranked]

        if not reranked:
            answer = "I could not find enough relevant context in the uploaded knowledge base to answer this accurately. Please add more relevant content or lower the score threshold."
            self._append_history(question, answer)
            return answer, "No relevant sources found."

        context = self._format_context(reranked)
        final_answer = self._generate_answer(question, standalone_question, context, use_loop_refinement)
        self._append_history(question, final_answer)
        source_md = self._format_sources(reranked)
        return final_answer, source_md

    def _chunk_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into overlapping chunks with rich metadata."""
        LOGGER.info("✂️ Chunking %d document section(s)", len(documents))
        chunks = self.splitter.split_documents(documents)
        for idx, chunk in enumerate(chunks):
            chunk.metadata["chunk_id"] = idx
            chunk.metadata["chunk_hash"] = stable_id(chunk.page_content)
            chunk.metadata["chunk_size"] = len(chunk.page_content)
        LOGGER.info("✅ Generated %d chunks using size=%d overlap=%d", len(chunks), self.config.chunk_size, self.config.chunk_overlap)
        return chunks

    def _save_index(self) -> None:
        """Persist FAISS index to local disk."""
        if self.vectorstore is None:
            return
        self.config.index_dir.mkdir(parents=True, exist_ok=True)
        self.vectorstore.save_local(str(self.config.index_dir))
        LOGGER.info("💾 FAISS index saved to %s", self.config.index_dir)

    def _retrieve(self, query: str, fetch_k: int) -> List[Tuple[Document, float]]:
        """Retrieve candidate chunks using vector similarity search."""
        assert self.vectorstore is not None
        try:
            docs_scores = self.vectorstore.similarity_search_with_score(query, k=fetch_k)
            LOGGER.info("🔎 Retrieved %d candidate chunks", len(docs_scores))
            return docs_scores
        except Exception as exc:
            LOGGER.exception("❌ Retrieval failed: %s", exc)
            return []

    def _rerank_and_filter(self, query: str, candidates: List[Tuple[Document, float]], top_k: int, min_score: float) -> List[Tuple[Document, float]]:
        """
        Lightweight reranking by combining vector distance and lexical overlap.

        FAISS returns distance scores where lower usually means closer. This method
        normalizes vector distance into a similarity-like value and blends it with
        keyword overlap to improve precision without requiring an external reranker.
        """
        if not candidates:
            return []
        query_terms = set(re.findall(r"[a-zA-Z0-9_]+", query.lower()))
        distances = [float(score) for _doc, score in candidates]
        min_dist, max_dist = min(distances), max(distances)

        reranked: List[Tuple[Document, float]] = []
        for doc, distance in candidates:
            if max_dist == min_dist:
                vector_score = 1.0
            else:
                vector_score = 1.0 - ((float(distance) - min_dist) / (max_dist - min_dist))
            doc_terms = set(re.findall(r"[a-zA-Z0-9_]+", doc.page_content.lower()))
            lexical_score = len(query_terms & doc_terms) / max(len(query_terms), 1)
            final_score = (0.75 * vector_score) + (0.25 * lexical_score)
            if final_score >= min_score:
                doc.metadata["rerank_score"] = round(final_score, 4)
                doc.metadata["vector_distance"] = round(float(distance), 4)
                reranked.append((doc, final_score))

        reranked.sort(key=lambda item: item[1], reverse=True)
        selected = reranked[:top_k]
        LOGGER.info("🎯 Reranked/filtered chunks: %d selected from %d candidates", len(selected), len(candidates))
        return selected

    def _format_context(self, docs_scores: List[Tuple[Document, float]]) -> str:
        """Create compact source-tagged context for the LLM prompt."""
        parts: List[str] = []
        total_chars = 0
        for rank, (doc, score) in enumerate(docs_scores, start=1):
            source = doc.metadata.get("source", "unknown")
            page = doc.metadata.get("page", doc.metadata.get("sheet", ""))
            chunk_id = doc.metadata.get("chunk_id", "")
            header = f"[Source {rank}] source={source}; page/sheet={page}; chunk={chunk_id}; relevance={score:.3f}"
            body = doc.page_content.strip()
            item = f"{header}\n{body}"
            if total_chars + len(item) > self.config.max_context_chars:
                break
            parts.append(item)
            total_chars += len(item)
        return "\n\n---\n\n".join(parts)

    def _format_sources(self, docs_scores: List[Tuple[Document, float]]) -> str:
        """Return a readable markdown preview of retrieved sources."""
        lines = ["### Retrieved Sources"]
        for rank, (doc, score) in enumerate(docs_scores, start=1):
            source = doc.metadata.get("source", "unknown")
            page = doc.metadata.get("page", doc.metadata.get("sheet", ""))
            preview = doc.page_content[:350].replace("|", "\\|")
            lines.append(f"**{rank}. {source}** | page/sheet: `{page}` | score: `{score:.3f}`")
            lines.append(f"> {preview}...")
        return "\n\n".join(lines)

    def _rewrite_question(self, question: str) -> str:
        """Rewrite follow-up questions into standalone questions using chat history."""
        history_text = self._history_as_text(max_turns=6)
        prompt = PromptTemplate.from_template(
            """You are a query rewriting assistant for a RAG system.\n"
            "Rewrite the latest user question as a standalone question using the chat history.\n"
            "Keep it concise. Do not answer the question.\n\n"
            "Chat History:\n{history}\n\nLatest Question:\n{question}\n\nStandalone Question:"""
        )
        try:
            response = self.llm.invoke(prompt.format(history=history_text, question=question))
            rewritten = getattr(response, "content", str(response)).strip()
            return rewritten or question.strip()
        except Exception as exc:
            LOGGER.warning("⚠️ Question rewrite failed, using original question: %s", exc)
            return question.strip()

    def _generate_answer(self, original_question: str, standalone_question: str, context: str, use_loop_refinement: bool) -> str:
        """Generate grounded answer, optionally applying loop-based self-check refinement."""
        answer_prompt = PromptTemplate.from_template(
            """You are a precise, senior AI assistant answering only from the provided context.\n\n"
            "Rules:\n"
            "1. Use only the context. If context is insufficient, clearly say what is missing.\n"
            "2. Give direct, structured answers with bullets/steps when helpful.\n"
            "3. Cite source numbers inline like [Source 1], [Source 2].\n"
            "4. Do not hallucinate facts, names, dates, or metrics.\n"
            "5. Preserve important technical terms exactly.\n\n"
            "Original User Question:\n{original_question}\n\n"
            "Standalone Retrieval Question:\n{standalone_question}\n\n"
            "Context:\n{context}\n\n"
            "Answer:"""
        )
        answer = self._invoke_llm(answer_prompt.format(original_question=original_question, standalone_question=standalone_question, context=context))

        if use_loop_refinement:
            loops = max(1, self.config.max_generation_loops)
            for loop_no in range(1, loops + 1):
                LOGGER.info("🔄 Running answer self-check/refinement loop %d/%d", loop_no, loops)
                refine_prompt = PromptTemplate.from_template(
                    """You are validating a RAG answer for grounding and completeness.\n\n"
                    "Question:\n{question}\n\nContext:\n{context}\n\nDraft Answer:\n{answer}\n\n"
                    "Task:\n"
                    "- Remove any claim not supported by context.\n"
                    "- Keep source citations like [Source 1].\n"
                    "- Improve clarity and precision.\n"
                    "- If the answer is already good, return it unchanged.\n\n"
                    "Final Answer:"""
                )
                answer = self._invoke_llm(refine_prompt.format(question=original_question, context=context, answer=answer))
        return answer

    def _invoke_llm(self, prompt: str) -> str:
        """Safely invoke chat LLM and return response content."""
        try:
            response = self.llm.invoke(prompt)
            content = getattr(response, "content", str(response)).strip()
            LOGGER.info("🧾 LLM response generated (%d chars)", len(content))
            return content
        except Exception as exc:
            LOGGER.exception("❌ LLM call failed: %s", exc)
            return f"❌ LLM call failed: {exc}. Please confirm Ollama is running and models are pulled."

    def _append_history(self, user_text: str, ai_text: str) -> None:
        """Append a completed chat turn to memory."""
        self.history.append(HumanMessage(content=user_text))
        self.history.append(AIMessage(content=ai_text))

    def _history_as_text(self, max_turns: int = 6) -> str:
        """Convert recent chat history to compact text."""
        recent = self.history[-max_turns * 2:]
        lines = []
        for msg in recent:
            role = "User" if isinstance(msg, HumanMessage) else "Assistant"
            lines.append(f"{role}: {msg.content}")
        return "\n".join(lines)


# =============================================================================
# Gradio UI
# =============================================================================

class DynamicRAGChatbotUI:
    """Gradio interface wrapper for the Dynamic RAG chatbot."""

    def __init__(self, service: DynamicRAGService, config: RAGChatbotConfig) -> None:
        self.service = service
        self.config = config

    def build(self) -> gr.Blocks:
        """Build and return the Gradio Blocks application."""
        css = """
        .main-title {text-align: center; margin-bottom: 8px;}
        .sub-title {text-align: center; color: #666; margin-bottom: 20px;}
        .status-box textarea {font-weight: 600;}
        .source-box {font-size: 14px;}
        """
        with gr.Blocks(title=self.config.app_title, css=css, theme=gr.themes.Soft()) as demo:
            gr.Markdown(f"<h1 class='main-title'>🤖 {self.config.app_title}</h1>")
            gr.Markdown(f"<div class='sub-title'>{self.config.app_subtitle}</div>")

            with gr.Row():
                with gr.Column(scale=1, min_width=360):
                    gr.Markdown("## 📥 Build Knowledge Base")
                    files = gr.File(
                        label="Upload files: PDF, DOCX, TXT, MD, CSV, XLSX, images",
                        file_count="multiple",
                        type="filepath",
                    )
                    urls = gr.Textbox(
                        label="Website URLs",
                        placeholder="https://example.com/page1\nhttps://example.com/page2",
                        lines=4,
                    )
                    raw_text = gr.Textbox(
                        label="Paste text directly",
                        placeholder="Paste requirements, notes, logs, documentation, etc.",
                        lines=5,
                    )
                    reset_index = gr.Checkbox(label="Rebuild fresh index", value=True)
                    with gr.Row():
                        build_btn = gr.Button("🚀 Build / Rebuild KB", variant="primary")
                        load_btn = gr.Button("📦 Load Saved KB")
                    reset_btn = gr.Button("🧹 Reset All", variant="stop")
                    status = gr.Textbox(label="Status", lines=4, interactive=False, elem_classes=["status-box"])

                    gr.Markdown("## ⚙️ Retrieval Settings")
                    top_k = gr.Slider(2, 12, value=self.config.top_k, step=1, label="Top-K chunks for answer")
                    min_score = gr.Slider(0.0, 1.0, value=self.config.min_relevance_score, step=0.01, label="Minimum rerank relevance score")
                    use_history = gr.Checkbox(label="Use chat history for follow-up questions", value=True)
                    use_loop_refinement = gr.Checkbox(label="Use loop refinement / self-check", value=True)

                with gr.Column(scale=2):
                    gr.Markdown("## 💬 Chat With Your Knowledge Base")
                    chatbot = gr.Chatbot(label="Conversation", height=520)
                    question = gr.Textbox(
                        label="Ask a question",
                        placeholder="Example: Summarize the uploaded document and list key risks.",
                        lines=2,
                    )
                    with gr.Row():
                        ask_btn = gr.Button("💡 Ask", variant="primary")
                        clear_chat_btn = gr.Button("🗑️ Clear Chat")
                    sources = gr.Markdown(label="Sources", elem_classes=["source-box"])

            def build_kb_handler(uploaded_files, url_text, pasted_text, reset_flag):
                return self.service.build_index(uploaded_files, url_text, pasted_text, reset_index=reset_flag)

            def ask_handler(user_question, chat_history, k, threshold, history_flag, loop_flag):
                """
                Handles user question submission from Gradio Chatbot.

                Steps:
                1. Gets answer from RAG service.
                2. Ensures chat_history is initialized.
                3. Adds user message and assistant response in Gradio messages format.
                4. Returns updated chat, clears input box, and shows retrieved sources.
                """
                answer, source_md = self.service.answer(
                    user_question,
                    int(k),
                    float(threshold),
                    bool(history_flag),
                    bool(loop_flag),
                )

                chat_history = chat_history or []

                chat_history.append({"role": "user", "content": user_question})
                chat_history.append({"role": "assistant", "content": answer})

                return chat_history, "", source_md

            build_btn.click(build_kb_handler, inputs=[files, urls, raw_text, reset_index], outputs=[status])
            load_btn.click(lambda: self.service.load_existing_index(), outputs=[status])
            reset_btn.click(lambda: self.service.reset(), outputs=[status])
            ask_btn.click(ask_handler, inputs=[question, chatbot, top_k, min_score, use_history, use_loop_refinement], outputs=[chatbot, question, sources])
            question.submit(ask_handler, inputs=[question, chatbot, top_k, min_score, use_history, use_loop_refinement], outputs=[chatbot, question, sources])
            clear_chat_btn.click(lambda: self.service.clear_chat(), outputs=[chatbot, status])

            gr.Markdown(
                """
                ---
                ### ✅ RAG flow followed by this app
                **Load → Clean → Chunk → Embed → Index → Retrieve → Rerank/Filter → Answer → Self-check → Cite Sources**
                """
            )
        return demo


# =============================================================================
# Application Entry Point
# =============================================================================

def main() -> None:
    """Application entry point."""
    load_dotenv()
    config = RAGChatbotConfig()
    configure_logging(os.getenv("LOG_LEVEL", "INFO"))
    configure_langsmith(config)
    ensure_dirs(config)

    LOGGER.info("🚀 Starting %s", config.app_title)
    service = DynamicRAGService(config)
    ui = DynamicRAGChatbotUI(service, config)
    demo = ui.build()
    demo.launch(server_name=os.getenv("GRADIO_SERVER_NAME", "127.0.0.1"), server_port=int(os.getenv("GRADIO_SERVER_PORT", "7860")), share=False)


if __name__ == "__main__":
    main()
