# Contributing to Personal Local Chatbot

Thank you for your interest in contributing to this project! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Welcome diverse perspectives
- Focus on constructive feedback
- Help others succeed

## Getting Started

### 1. Fork and Clone
```bash
git clone https://github.com/yourusername/personal-local-chatbot.git
cd personal-local-chatbot
```

### 2. Set Up Development Environment
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # macOS/Linux

pip install -r requirements.txt
pip install pytest pytest-cov pylint black
```

### 3. Create Feature Branch
```bash
git checkout -b feature/your-feature-name
```

## Development Guidelines

### Code Style

- **Format**: Follow PEP 8
- **Linting**: Use `pylint` or `flake8`
- **Formatting**: Use `black` for consistent code style
  ```bash
  black chatbot.py
  ```

### Type Hints

All functions must have type hints:
```python
def process_documents(
    file_paths: List[str],
    chunk_size: int = 1000
) -> Dict[str, Any]:
    """Process documents and return indexed results."""
    pass
```

### Docstrings

Use Google-style docstrings:
```python
def retrieve_context(query: str, top_k: int = 5) -> List[Document]:
    """Retrieve relevant context for a query.
    
    Args:
        query: The user query to process
        top_k: Number of documents to retrieve
        
    Returns:
        List of relevant documents
        
    Raises:
        ValueError: If query is empty
    """
    pass
```

### Logging

Use the application logger with visual icons:
```python
from chatbot import LOGGER

LOGGER.info("Processing started")
LOGGER.warning("Potential issue detected")
LOGGER.error("Operation failed", exc_info=True)
```

### Comments

Explain the "why", not the "what":
```python
# ❌ Bad: Just states what the code does
# Iterate through documents
for doc in documents:
    # Process each document
    process(doc)

# ✅ Good: Explains the intention
# Process documents in batches to avoid memory overflow
# on systems with limited RAM
for doc in documents:
    process(doc)
```

## Git Workflow

### Commit Messages

Follow conventional commits format:
```
feat: add feature description
fix: bug fix description
docs: documentation update
style: code style changes (formatting, etc.)
refactor: code refactoring without feature changes
perf: performance improvements
test: add or update tests
chore: build, dependencies, tooling
```

Examples:
```bash
git commit -m "feat: add MMR retrieval with custom diversity parameter"
git commit -m "fix: handle empty documents in indexing pipeline"
git commit -m "docs: update RAG configuration section in README"
```

### Pull Request Process

1. **Update Documentation**
   - Update README.md if adding features
   - Document new environment variables
   - Add docstrings to new functions

2. **Create Pull Request**
   ```bash
   git push origin feature/your-feature-name
   ```
   - Provide clear description of changes
   - Reference related issues
   - Include any breaking changes

3. **PR Title Format**
   ```
   [Type] Brief description
   ```
   Examples:
   - `[Feature] Add custom reranking algorithm`
   - `[Fix] Resolve FAISS index corruption issue`
   - `[Docs] Improve setup instructions`

### PR Description Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement

## Testing
Describe how you tested the changes

## Checklist
- [ ] Code follows style guidelines
- [ ] Documentation is updated
- [ ] No new warnings generated
- [ ] Tests pass locally
- [ ] Changes are working as intended
```

## Testing

### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=chatbot

# Run specific test file
pytest test_chatbot.py
```

### Writing Tests
```python
import pytest
from chatbot import RAGChatbot

def test_document_loading():
    """Test document loading functionality."""
    chatbot = RAGChatbot()
    # Test implementation
    assert result is not None

def test_embedding_generation():
    """Test vector embedding generation."""
    # Test implementation
    pass
```

## Filing Issues

### Bug Reports

Include:
- Clear description of the bug
- Steps to reproduce
- Expected vs actual behavior
- System information (OS, Python version, etc.)
- Relevant logs

**Example:**
```
Title: FAISS index fails with large document sets

Description:
When uploading more than 100 documents, the index building fails.

Steps to reproduce:
1. Upload 150+ PDF files
2. Click "Build RAG Index"
3. Wait for indexing to complete

Expected: Index builds successfully
Actual: Process crashes with MemoryError

System: Windows 11, Python 3.10, 8GB RAM
```

### Feature Requests

Include:
- Clear use case
- Proposed solution
- Alternative approaches
- Potential impact

**Example:**
```
Title: Support for batch URL processing

Description:
Currently, users can only add one URL at a time. 
Bulk URL processing would improve workflow for users 
managing content from multiple sources.

Proposed Solution:
Add a text area for pasting multiple URLs (one per line),
then process them in parallel.

Impact:
- Improved productivity
- Better UX for content managers
- Minimal performance overhead
```

## Documentation

### Updating README

- Keep structure consistent
- Use clear, concise language
- Add examples for new features
- Update table of contents if adding sections
- Test all code examples

### Adding Docstrings

Every public function/class needs:
```python
def main_function(param1: str, param2: int) -> bool:
    """Brief one-line description.
    
    Longer description if needed, explaining the purpose,
    behavior, and any important details.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When param1 is empty
        TypeError: When param2 is not an integer
        
    Example:
        >>> result = main_function("test", 42)
        >>> print(result)
        True
    """
    pass
```

## Performance Considerations

- Profile code before optimizing
- Consider memory usage for large document sets
- Test with various model sizes
- Document any known limitations

## Maintenance

### Updating Dependencies

```bash
# Check for outdated packages
pip list --outdated

# Update requirements.txt
pip freeze > requirements.txt

# Test thoroughly after updates
pytest
```

## Questions?

- Check existing documentation
- Review closed issues/PRs for similar topics
- Open a discussion issue
- Reach out to maintainers

## Recognition

Contributors will be recognized in:
- README.md Contributors section
- Release notes
- GitHub contributor graph

---

Thank you for contributing to making this project better! 🚀
