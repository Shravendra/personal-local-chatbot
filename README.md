# Personal Local Chatbot

A **Dynamic Multi-Source RAG (Retrieval-Augmented Generation) Chatbot** built with LangChain, FAISS, Ollama, and Gradio. This application enables users to upload documents, add website URLs, paste text, build vector indexes, and chat with context-aware responses—all locally on your machine.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![LangChain](https://img.shields.io/badge/langchain-latest-orange.svg)

---

## 📋 Table of Contents

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Architecture](#architecture)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License & Author](#license--author)

---

## ✨ Features

### Dynamic Multi-Source Input
- **Documents**: PDF, DOCX, TXT, Markdown files
- **Images**: PNG, JPG, JPEG, WebP with optional OCR support
- **Data Files**: CSV and Excel spreadsheets
- **Web Content**: Extract and process content from website URLs
- **Raw Text**: Paste or input text directly into the application

### RAG Pipeline
- **Smart Document Loading**: Automatic detection and parsing of multiple file formats
- **Text Preprocessing**: Cleaning, metadata enrichment, and normalization
- **Intelligent Chunking**: RecursiveCharacterTextSplitter for better context preservation
- **Vector Embeddings**: GPU-accelerated or CPU-based embeddings using Ollama
- **FAISS Indexing**: Fast similarity search with Maximal Marginal Relevance (MMR) retrieval
- **Adaptive Filtering**: Score-based filtering for relevant results
- **Lightweight Reranking**: Quality-aware result ranking
- **Grounded Answers**: Context-aware response generation with source attribution

### Conversation Management
- **History-Aware Queries**: Automatic query rewriting using conversation history
- **Contextual Memory**: Multi-turn conversation support with relevant history tracking
- **Self-Check Loop**: Retrieve → Answer → Self-Check/Refine cycle for accurate, grounded answers

### User Interface
- **Intuitive Gradio UI** with:
  - Document upload panel
  - Index build status and progress monitoring
  - Adjustable RAG parameters (temperature, top-k retrieval, chunk size)
  - Interactive chat interface
  - Source preview and attribution
  - Clear and reset actions for conversation history
  
### Developer-Friendly
- **Rich Logging**: Visual icons and detailed logs for debugging
- **Well-Documented**: Type hints, docstrings, and inline comments
- **Environment Configuration**: Easy setup via `.env` file
- **LangSmith Integration**: Optional tracing for monitoring and debugging

---

## 📦 Prerequisites

### System Requirements
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum (8GB+ recommended for larger models)
- **Disk Space**: 5-10GB for models and dependencies

### Software Dependencies
- **Ollama**: Local LLM and embedding model server
- **Git**: For version control (optional but recommended)

### Local Models
This application uses Ollama to run models locally. You'll need:
- **Embedding Model**: `granite-embedding:latest` (default, ~50MB)
- **LLM Model**: `llama3` (default, ~4GB) or another compatible model

---

## 🚀 Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/personal-local-chatbot.git
cd personal-local-chatbot
```

### Step 2: Create a Virtual Environment

**On Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Ollama

Download and install Ollama from [ollama.com](https://ollama.com)

Verify installation:
```bash
ollama --version
```

### Step 4: Pull Required Models

**Embedding Model:**
```bash
ollama pull granite-embedding:latest
```

**LLM Model:**
```bash
ollama pull llama3
```

Or choose an alternative model:
```bash
ollama pull mistral
ollama pull neural-chat
```

### Step 5: Install Python Dependencies

**Core Dependencies:**
```bash
pip install gradio python-dotenv requests beautifulsoup4 pandas openpyxl pypdf python-docx pillow langchain langchain-community langchain-core langchain-text-splitters langchain-ollama faiss-cpu
```

**Optional OCR Support** (for image text extraction):
```bash
pip install pytesseract
```

Then install Tesseract separately:
- **Windows**: Download from [UB Mannheim Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)
- **macOS**: `brew install tesseract`
- **Linux**: `sudo apt-get install tesseract-ocr`

### Step 6: Verify Installation

```bash
python -c "import gradio; import langchain; import faiss; print('✅ All dependencies installed successfully!')"
```

---

## ⚙️ Configuration

### 1. Create Environment File

Create a `.env` file in the project root directory. You can copy from the provided template:

```bash
cp .env .env.backup
```

### 2. Configure `.env` File

Edit `.env` with your settings:

```bash
# LangSmith Integration (Optional)
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT=personal-local-chatbot
LANGSMITH_ENDPOINT=https://api.smith.langchain.com

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_EMBEDDING_MODEL=granite-embedding:latest
OLLAMA_LLM_MODEL=llama3

# RAG Configuration (Optional)
# RAG_INDEX_DIR=dynamic_rag_index      # Directory to store vector indexes
# RAG_UPLOADS_DIR=dynamic_rag_uploads   # Directory to store uploaded files
# RAG_CHUNK_SIZE=1000                 # Document chunk size in characters
# RAG_CHUNK_OVERLAP=200                # Overlap between chunks
# RAG_TOP_K=5                          # Number of retrieved documents
# RAG_SCORE_THRESHOLD=0.5              # Minimum similarity score
```

### 3. LangSmith Setup (Optional)

To enable LangSmith tracing:
1. Create an account at [LangSmith](https://smith.langchain.com/)
2. Generate an API key from your LangSmith dashboard
3. Add the key to your `.env` file
4. Set `LANGSMITH_TRACING=true`

---

## 🎮 Usage

### Starting the Application

**Ensure Ollama is Running:**
```bash
ollama serve
```

(Open a new terminal window and continue)

**Start the Chatbot:**
```bash
python chatbot.py
```

**Access the Web Interface:**
Open your browser and navigate to:
```
http://localhost:7860
```

### Using the Chatbot

#### 1. **Upload Documents**
   - Click the upload panel
   - Select files (PDF, DOCX, TXT, Markdown, CSV, Excel, images)
   - Files are automatically processed and indexed

#### 2. **Add Website URLs**
   - Paste website URLs in the URL input field
   - Content is automatically extracted and indexed

#### 3. **Paste Text**
   - Enter or paste raw text directly
   - Text is added to the knowledge base

#### 4. **Build/Rebuild Index**
   - Click "Build RAG Index"
   - Wait for the index to complete (status shown in UI)
   - This creates a FAISS vector index for similarity search

#### 5. **Chat with Your Data**
   - Type your question in the chat input
   - The chatbot retrieves relevant context and generates answers
   - View source citations and retrieved documents

#### 6. **Adjust Parameters**
   - **Temperature**: Control response creativity (0.0-1.0)
   - **Top-K Retrieval**: Number of documents to retrieve (1-20)
   - **Chunk Size**: Document chunk size for indexing
   - **Score Threshold**: Minimum similarity score for filtering

---

## 📁 Project Structure

```
personal-local-chatbot/
├── chatbot.py                      # Main application file
├── .env                            # Environment variables (create from template)
├── .env.example                    # Example environment configuration
├── README.md                       # This file
├── requirements.txt                # Python dependencies (generated)
│
├── .venv/                          # Virtual environment (after setup)
│
├── dynamic_rag_index/              # FAISS vector index storage
│   ├── index.faiss                 # FAISS index file
│   └── docstore.pkl                # Document metadata storage
│
└── dynamic_rag_uploads/            # Uploaded files temporary storage
    ├── pdfs/                       # PDF files
    ├── documents/                  # Word/Text documents
    ├── spreadsheets/               # CSV/Excel files
    ├── images/                     # Image files
    └── urls/                       # Web content cache
```

---

## 🏗️ Architecture

### Data Flow Pipeline

```
User Input
    ↓
├─→ File Upload → Document Loader → Text Extractor
├─→ URL → Web Scraper → HTML Parser → Text Extractor
└─→ Raw Text → Direct Input

    ↓
Text Preprocessing
    ├─ Cleaning
    ├─ Metadata Enrichment
    └─ Normalization

    ↓
Text Chunking (RecursiveCharacterTextSplitter)
    ↓
Vector Embeddings (Ollama - granite-embedding)
    ↓
FAISS Vector Index
    ↓
Query Processing
    ├─ Query Embedding
    ├─ MMR Retrieval
    ├─ Score Filtering
    ├─ Lightweight Reranking
    └─ Conversation History Integration

    ↓
LLM Processing (Ollama - llama3)
    ├─ Context Assembly
    ├─ Prompt Construction
    ├─ Response Generation
    └─ Self-Check Loop

    ↓
User Response + Source Attribution
```

### Key Components

| Component | Purpose | Technology |
|-----------|---------|-----------|
| **Document Loader** | Extract text from various formats | PyPDF, python-docx, Pillow |
| **Web Scraper** | Extract content from URLs | BeautifulSoup, requests |
| **Text Splitter** | Chunk documents for embedding | LangChain RecursiveCharacterTextSplitter |
| **Embedding Model** | Convert text to vectors | Ollama (granite-embedding) |
| **Vector Store** | Store and retrieve vectors | FAISS |
| **LLM** | Generate responses | Ollama (llama3 or alternative) |
| **UI Framework** | Web interface | Gradio |
| **Orchestration** | Manage RAG pipeline | LangChain |

---

## 🐛 Troubleshooting

### Common Issues

#### **1. "Connection refused" when starting the app**
```
ERROR: Could not connect to Ollama at http://localhost:11434
```
**Solution:**
```bash
# Ensure Ollama is running
ollama serve

# Check Ollama status
ollama list
```

#### **2. Model not found errors**
```
ERROR: Model 'granite-embedding:latest' not found
```
**Solution:**
```bash
# Pull the required model
ollama pull granite-embedding:latest
ollama pull llama3

# List available models
ollama list
```

#### **3. Out of Memory errors**
```
ERROR: CUDA out of memory or CPU memory exhausted
```
**Solution:**
- Use smaller models (e.g., `neural-chat` instead of `llama3`)
- Reduce chunk size in `.env`: `RAG_CHUNK_SIZE=500`
- Close other applications
- Increase system RAM or use GPU-accelerated Ollama

#### **4. Import errors for optional dependencies**
```
ERROR: No module named 'pytesseract'
```
**Solution:**
```bash
# Install optional dependencies
pip install pytesseract

# Verify Tesseract binary is installed (separate from Python package)
```

#### **5. FAISS index corrupted**
```
ERROR: Corrupted FAISS index
```
**Solution:**
```bash
# Delete and rebuild the index
rm -rf dynamic_rag_index/
# Rebuild index through UI or restart application
```

#### **6. Slow embedding/retrieval**
- Check `RAG_TOP_K` setting (reduce if retrieving too many documents)
- Increase `RAG_SCORE_THRESHOLD` to filter low-quality results
- Use smaller LLM model
- Ensure sufficient RAM available

### Getting Help

- Check logs for detailed error messages (app displays visual icons for each log level)
- Review LangSmith traces if enabled (traces are logged at `LANGSMITH_PROJECT`)
- Open an issue on GitHub with error logs and system information

---

## 🤝 Contributing

Contributions are welcome! Here's how to get started:

### Setting Up Development Environment

```bash
git clone https://github.com/yourusername/personal-local-chatbot.git
cd personal-local-chatbot
python -m venv .venv
.venv\Scripts\activate  # Windows or source .venv/bin/activate for Mac/Linux
pip install -r requirements.txt
pip install -e .
```

### Development Workflow

1. **Create a feature branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes:**
   - Follow PEP 8 style guide
   - Add type hints to functions
   - Include docstrings for classes and functions
   - Test your changes locally

3. **Commit your changes:**
   ```bash
   git add .
   git commit -m "feat: add your feature description"
   ```

4. **Push and create a Pull Request:**
   ```bash
   git push origin feature/your-feature-name
   ```

### Code Style

- **Type Hints**: Required for all function parameters and returns
- **Docstrings**: Use Google-style docstrings
- **Logging**: Use the application logger with visual icons
- **Comments**: Explain the "why", not the "what"

---

## 📄 License & Author

**Author**: Shravendra Kumar Singh

**License**: MIT License

This project is open-source and available for personal and commercial use. See the [LICENSE](LICENSE) file for more details.

---

## 📚 Resources & References

### Official Documentation
- [LangChain Documentation](https://python.langchain.com/)
- [Ollama Documentation](https://ollama.com)
- [FAISS Documentation](https://github.com/facebookresearch/faiss)
- [Gradio Documentation](https://www.gradio.app/)

### Useful Articles
- [Retrieval-Augmented Generation (RAG)](https://arxiv.org/abs/2005.11401)
- [Chunking Strategies for LLMs](https://www.anthropic.com/research)
- [Vector Databases for ML](https://www.datasciencewithmartin.com/)

### Local Model Options
- [Ollama Model Library](https://ollama.com/library)
- [HuggingFace Model Hub](https://huggingface.co/models)

---

## 🎯 Roadmap

- [ ] Advanced reranking algorithms
- [ ] Multi-language support
- [ ] GraphQL API
- [ ] Docker containerization
- [ ] Web-based deployment options
- [ ] Advanced analytics and metrics
- [ ] Custom prompt templates
- [ ] Database backend options (PostgreSQL, MongoDB)

---

## 📞 Support

For questions, issues, or suggestions:
1. Check this README and troubleshooting section
2. Review application logs for detailed error information
3. Open an issue on GitHub
4. Check existing issues for similar problems

---

## 🙏 Acknowledgments

- LangChain team for the powerful LLM orchestration framework
- Meta for FAISS vector database
- Ollama team for easy local LLM management
- Gradio team for the intuitive UI framework
- Open-source community for amazing tools and libraries

---

**Last Updated**: 2026-07-08  
**Version**: 1.0.0
