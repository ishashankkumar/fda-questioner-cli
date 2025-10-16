# Quick Reference Guide

## Essential Commands

### Setup (One-Time)
```bash
# Install dependencies
uv sync

# Install Ollama
brew install ollama
ollama pull llama3.2:3b
```

### Training
```bash
# Train on PDFs in current directory
uv run python cli.py train

# Train on specific directory
uv run python cli.py train --pdf-dir /path/to/pdfs

# Reset and retrain
uv run python cli.py clear
uv run python cli.py train
```

### Asking Questions

```bash
# Interactive mode with LLM (best quality)
uv run python cli.py ask --use-llm

# Single question
uv run python cli.py ask --use-llm -q "Your question here"

# Without LLM (retrieval only)
uv run python cli.py ask

# Use OpenAI instead of Ollama
export OPENAI_API_KEY='sk-...'
uv run python cli.py ask --use-llm --llm-type openai
```

### Management

```bash
# Check status
uv run python cli.py status

# List documents
uv run python cli.py list

# Clear index
uv run python cli.py clear
```

## Configuration Quick Edit

Edit `config.py`:

```python
CHUNK_SIZE = 2000              # Increase for more context per chunk
TOP_K_DOCUMENTS = 5            # Retrieve more/fewer chunks
SIMILARITY_THRESHOLD = 0.5     # Lower = more lenient matching
TEMPERATURE = 0.1              # Higher = more creative answers
```

## Troubleshooting One-Liners

```bash
# Restart Ollama
pkill ollama && ollama serve

# Check Ollama is working
ollama run llama3.2:3b "test"

# Re-import all Python modules
uv run python -c "from src import *; print('OK')"

# Check vector store
uv run python cli.py status

# Full reset
rm -rf .vectorstore && uv run python cli.py train
```

## Tips & Tricks

### Best Answer Quality
- Always use `--use-llm` flag
- Ask specific questions
- Include context in your question

### Performance
- Use `llama3.2:1b` for faster responses
- Reduce `TOP_K_DOCUMENTS` for speed
- Increase `CHUNK_SIZE` for better context

### Memory Management
- Smaller models: `ollama pull llama3.2:1b`
- Process fewer PDFs at once
- Close other applications

## Example Workflows

### New Document Set
```bash
uv run python cli.py clear
uv run python cli.py train --pdf-dir ./new_docs
uv run python cli.py ask --use-llm
```

### Quick Query
```bash
uv run python cli.py ask --use-llm -q "summarize the key points"
```

### Batch Questions
```bash
for q in "What is X?" "How does Y work?" "Why is Z important?"; do
  uv run python cli.py ask --use-llm -q "$q"
done
```

## Common Issues

| Problem | Solution |
|---------|----------|
| Ollama connection error | `ollama serve` |
| No collection found | `uv run python cli.py train` |
| Poor answers | Add `--use-llm` flag |
| Out of memory | Use smaller model or reduce CHUNK_SIZE |
| Slow responses | Use `llama3.2:1b` instead of 3b |

## Interactive Mode Commands

While in interactive mode (`ask --use-llm`):
- Type your question and press Enter
- Type `quit`, `exit`, or `q` to exit
- Press Ctrl+C to interrupt

---

**Quick Help**: `uv run python cli.py --help`
