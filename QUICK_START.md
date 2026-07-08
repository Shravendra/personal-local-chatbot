# Quick Start Guide

Get your Personal Local Chatbot running in 5 minutes!

## Prerequisites

- Python 3.8+ installed
- [Ollama](https://ollama.com) installed and running

## Installation

### 1. Start Ollama (in a separate terminal)
```bash
ollama serve
```

### 2. Pull Models (in another terminal)
```bash
ollama pull granite-embedding:latest
ollama pull llama3
```

### 3. Clone and Setup (in your project directory)
```bash
git clone https://github.com/yourusername/personal-local-chatbot.git
cd personal-local-chatbot
```

### 4. Create Virtual Environment
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # macOS/Linux
```

### 5. Install Dependencies
```bash
pip install -r requirements.txt
```

### 6. Configure (Optional)
Copy and modify the example configuration:
```bash
cp .env.example .env
# Edit .env with your settings if needed
```

### 7. Run the Application
```bash
python chatbot.py
```

### 8. Access the Web Interface
Open your browser and go to:
```
http://localhost:7860
```

## First Steps

1. **Upload a Document**
   - Click the upload area
   - Select a PDF, Word document, or text file
   - Click "Build RAG Index"

2. **Add a Website**
   - Paste a URL in the URL field
   - Click "Build RAG Index"

3. **Ask Questions**
   - Type your question in the chat box
   - The bot will retrieve relevant content and answer

4. **Adjust Parameters** (Advanced)
   - Temperature: Control response creativity
   - Top-K: Number of documents to retrieve
   - Chunk Size: Document splitting size

## Troubleshooting

### ❌ "Connection refused" error
**Solution**: Make sure Ollama is running in a separate terminal
```bash
ollama serve
```

### ❌ "Model not found" error
**Solution**: Pull the required models
```bash
ollama pull granite-embedding:latest
ollama pull llama3
```

### ❌ Out of memory error
**Solution**: Use a smaller model
```bash
ollama pull neural-chat
# Update OLLAMA_LLM_MODEL in .env to: neural-chat
```

### ❌ Slow performance
**Solution**: Reduce retrieval complexity
- Lower RAG_TOP_K in .env (try 3 instead of 5)
- Increase RAG_SCORE_THRESHOLD (try 0.7 instead of 0.5)

## Next Steps

- Read the full [README.md](README.md) for advanced features
- Check [.env.example](.env.example) for all configuration options
- Review [CONTRIBUTING.md](CONTRIBUTING.md) if interested in contributing

## Common Commands

```bash
# Activate virtual environment
.venv\Scripts\activate  # Windows

# Deactivate virtual environment
deactivate

# Update dependencies
pip install --upgrade -r requirements.txt

# Check installed packages
pip list

# Run application
python chatbot.py

# Stop the application
Ctrl+C
```

## Useful Resources

- [Ollama Documentation](https://ollama.com)
- [LangChain Docs](https://python.langchain.com/)
- [Gradio Guide](https://www.gradio.app/guides)

---

**Need Help?** Check [README.md](README.md#troubleshooting) for more troubleshooting tips.
