# OpenAI API Configuration Guide

## Quick Start - Using OpenAI Instead of Ollama

### Method 1: Environment Variable (Recommended)

**Temporary (current session only):**
```bash
export OPENAI_API_KEY='sk-your-actual-key-here'

# Then use the tool
fda-questioner ask --use-llm --llm-type openai -q "Your question"
```

**Permanent (add to your shell profile):**
```bash
# Add to ~/.zshrc (for zsh) or ~/.bash_profile (for bash)
echo 'export OPENAI_API_KEY="sk-your-actual-key-here"' >> ~/.zshrc

# Reload your shell
source ~/.zshrc

# Now you can use it anytime
fda-questioner ask --use-llm --llm-type openai
```

---

### Method 2: .env File (Project-Specific)

Create a `.env` file in your working directory:

```bash
# Navigate to where you want to use the tool
cd ~/Documents/my-pdfs

# Create .env file
cat > .env << 'EOF'
OPENAI_API_KEY=sk-your-actual-key-here
OPENAI_MODEL=gpt-3.5-turbo
EOF

# Make sure it's not accidentally shared
echo ".env" >> .gitignore

# Use the tool (it will automatically load from .env)
fda-questioner ask --use-llm --llm-type openai
```

---

### Method 3: Global .env File

Create a global config file:

```bash
# Create config directory
mkdir -p ~/.fda-questioner-cli

# Create .env file
cat > ~/.fda-questioner-cli/.env << 'EOF'
OPENAI_API_KEY=sk-your-actual-key-here
OPENAI_MODEL=gpt-4
EOF

# Secure the file (only you can read it)
chmod 600 ~/.fda-questioner-cli/.env
```

Then update `config.py` to load from this location (see below).

---

## Getting Your OpenAI API Key

1. **Go to OpenAI Platform**: https://platform.openai.com/api-keys
2. **Sign in** or create an account
3. **Click "Create new secret key"**
4. **Copy the key** (starts with `sk-`)
5. **Store it securely** - you won't be able to see it again!

---

## Usage Examples

### Basic Usage
```bash
# Set your key
export OPENAI_API_KEY='sk-...'

# Ask a single question
fda-questioner ask --use-llm --llm-type openai -q "What is software assurance?"

# Interactive mode
fda-questioner ask --use-llm --llm-type openai
```

### Choose Different Models
```bash
# Use GPT-4 (better quality, more expensive)
export OPENAI_MODEL="gpt-4"
fda-questioner ask --use-llm --llm-type openai

# Use GPT-3.5-turbo (faster, cheaper - default)
export OPENAI_MODEL="gpt-3.5-turbo"
fda-questioner ask --use-llm --llm-type openai

# Use GPT-4 Turbo (balanced)
export OPENAI_MODEL="gpt-4-turbo-preview"
fda-questioner ask --use-llm --llm-type openai
```

---

## Cost Estimates

### GPT-3.5-turbo (Recommended for most use)
- **Input**: $0.0005 per 1K tokens (~750 words)
- **Output**: $0.0015 per 1K tokens
- **Typical Q&A**: ~$0.001-0.005 per question
- **100 questions**: ~$0.10-0.50

### GPT-4
- **Input**: $0.03 per 1K tokens
- **Output**: $0.06 per 1K tokens
- **Typical Q&A**: ~$0.05-0.15 per question
- **100 questions**: ~$5-15

### GPT-4 Turbo
- **Input**: $0.01 per 1K tokens
- **Output**: $0.03 per 1K tokens
- **Typical Q&A**: ~$0.02-0.06 per question
- **100 questions**: ~$2-6

---

## Security Best Practices

### ✅ DO:
- Store API key in environment variables
- Use `.env` files (and add to `.gitignore`)
- Set file permissions: `chmod 600 .env`
- Rotate keys periodically
- Use separate keys for different projects

### ❌ DON'T:
- Commit API keys to git
- Share keys in Slack/email
- Hardcode keys in source code
- Use the same key everywhere
- Post keys in screenshots

---

## Troubleshooting

### "OpenAI API key not found"

```bash
# Check if key is set
echo $OPENAI_API_KEY

# If empty, set it:
export OPENAI_API_KEY='sk-your-key'

# Verify it's set
echo $OPENAI_API_KEY | cut -c1-10
# Should show: sk-proj-X
```

### "Incorrect API key provided"

```bash
# Check your key at: https://platform.openai.com/api-keys
# Make sure it's active and has not expired

# Test it directly:
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY" | jq -r '.data[0].id'
```

### "Rate limit exceeded"

```bash
# You've hit OpenAI's rate limit
# Wait a few minutes, or upgrade your plan at:
# https://platform.openai.com/account/billing/overview
```

### "Insufficient quota"

```bash
# Add billing information at:
# https://platform.openai.com/account/billing/overview

# Check usage:
# https://platform.openai.com/usage
```

---

## Comparing OpenAI vs Ollama

| Feature | OpenAI | Ollama (Local) |
|---------|--------|----------------|
| **Cost** | ~$0.001-0.15/question | Free |
| **Speed** | 1-3 seconds | 2-5 seconds |
| **Quality** | Excellent (GPT-4) | Good (llama3.2) |
| **Privacy** | Data sent to OpenAI | 100% local |
| **Setup** | API key only | Install Ollama + model |
| **Internet** | Required | Not required |
| **Models** | GPT-3.5, GPT-4, etc | llama3.2, mistral, etc |

---

## Advanced Configuration

### Custom Model Selection

Edit `config.py` or set environment variable:

```bash
# In config.py:
LLM_MODEL = "gpt-4-turbo-preview"

# Or via environment:
export OPENAI_MODEL="gpt-4-turbo-preview"
```

### Adjust Temperature (Creativity)

```bash
# In config.py:
TEMPERATURE = 0.1  # More focused, factual (default)
TEMPERATURE = 0.7  # More creative, varied
```

### Increase Context Length

```bash
# In config.py:
MAX_CONTEXT_LENGTH = 4000   # Default
MAX_CONTEXT_LENGTH = 8000   # More context (costs more)
```

---

## Quick Test

```bash
# 1. Set your API key
export OPENAI_API_KEY='sk-your-key-here'

# 2. Test with a simple question
fda-questioner ask --use-llm --llm-type openai -q "Test question"

# 3. If it works, you're good to go!
```

---

## Example .zshrc Setup

Add this to your `~/.zshrc` for permanent configuration:

```bash
# OpenAI Configuration for FDA Questioner
export OPENAI_API_KEY="sk-your-actual-key-here"
export OPENAI_MODEL="gpt-3.5-turbo"  # or gpt-4

# Optional: Create an alias for convenience
alias fda-ask="fda-questioner ask --use-llm --llm-type openai"
alias fda-train="fda-questioner train"

# Usage:
# fda-ask -q "Your question"
# fda-train --pdf-dir ./my-docs
```

After editing, reload:
```bash
source ~/.zshrc
```

---

## Getting Help

- **OpenAI Documentation**: https://platform.openai.com/docs
- **API Keys**: https://platform.openai.com/api-keys
- **Usage Dashboard**: https://platform.openai.com/usage
- **Pricing**: https://openai.com/pricing

---

**Ready to use OpenAI? Set your key and run: `fda-questioner ask --use-llm --llm-type openai`** 🚀
