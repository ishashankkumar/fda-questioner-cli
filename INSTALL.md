# Installation Guide

## Method 1: Install from Built Package (Recommended)

### On Your Current Mac (Build the package)

```bash
cd /Users/shashank/HobbyProjects/fda-questioner-cli

# Build the distribution packages
uv build

# This creates two files in dist/:
# - fda_questioner_cli-1.0.0-py3-none-any.whl (wheel - recommended)
# - fda_questioner_cli-1.0.0.tar.gz (source distribution)
```

### On Any Mac (Install the package)

**Option A: Using the wheel file (fastest)**

```bash
# Copy the .whl file to the target Mac
# Then install:
pip install fda_questioner_cli-1.0.0-py3-none-any.whl

# Or with uv (faster):
uv pip install fda_questioner_cli-1.0.0-py3-none-any.whl
```

**Option B: Using the source distribution**

```bash
# Copy the .tar.gz file to the target Mac
# Then install:
pip install fda_questioner_cli-1.0.0.tar.gz

# Or with uv:
uv pip install fda_questioner_cli-1.0.0.tar.gz
```

### Verify Installation

```bash
# Check the command is available
fda-questioner --help

# Should show:
# Usage: fda-questioner [OPTIONS] COMMAND [ARGS]...
#   FDA Questioner - Ask questions about your PDF documents
```

---

## Method 2: Install from Source (Development)

### Clone and Install

```bash
# On the target Mac
git clone <your-repo-url>
cd fda-questioner-cli

# Install in development mode
pip install -e .

# Or with uv:
uv pip install -e .
```

---

## Method 3: Share via GitHub/GitLab

### 1. Push to GitHub

```bash
# On your current Mac
cd /Users/shashank/HobbyProjects/fda-questioner-cli
git init
git add .
git commit -m "Initial commit - FDA Questioner CLI v1.0.0"
git branch -M main
git remote add origin https://github.com/ishashankkumar/fda-questioner-cli.git
git push -u origin main
```

### 2. Install from GitHub (on any Mac)

```bash
# Direct install from GitHub
pip install git+https://github.com/ishashankkumar/fda-questioner-cli.git

# Or with uv:
uv pip install git+https://github.com/ishashankkumar/fda-questioner-cli.git
```

---

## Post-Installation Setup

### 1. Install Ollama (for local LLM)

```bash
# On the new Mac
brew install ollama

# Pull the model
ollama pull llama3.2:3b

# Start Ollama (usually auto-starts)
ollama serve
```

### 2. First-Time Usage

```bash
# Put your PDF files in a directory
mkdir ~/Documents/my-pdfs
cp your-documents.pdf ~/Documents/my-pdfs/

# Train the system
fda-questioner train --pdf-dir ~/Documents/my-pdfs

# Start asking questions
fda-questioner ask --use-llm
```

---

## Uninstallation

```bash
pip uninstall fda-questioner-cli

# Or with uv:
uv pip uninstall fda-questioner-cli

# Clean up vector store (optional)
rm -rf ~/.fda-questioner-cli/.vectorstore
```

---

## Distribution Options

### Option 1: Share the Wheel File

**Easiest for end users**

1. Build: `uv build`
2. Share `dist/fda_questioner_cli-1.0.0-py3-none-any.whl` (20KB)
3. Recipient installs: `pip install fda_questioner_cli-1.0.0-py3-none-any.whl`

**Pros:**
- ✅ Small file size (20KB)
- ✅ Fast installation
- ✅ Works on any Mac with Python 3.9+

**Cons:**
- ❌ Requires Python and pip
- ❌ Dependencies downloaded during install

### Option 2: GitHub Repository

**Best for open source / collaboration**

1. Push to GitHub
2. Users install: `pip install git+https://github.com/yourusername/fda-questioner-cli.git`

**Pros:**
- ✅ Easy updates (just git pull)
- ✅ Version control
- ✅ Collaboration friendly

**Cons:**
- ❌ Requires git
- ❌ Requires internet

### Option 3: PyPI (Python Package Index)

**Professional distribution (optional)**

```bash
# Install twine
pip install twine

# Upload to PyPI
twine upload dist/*

# Users can then install:
pip install fda-questioner-cli
```

**Pros:**
- ✅ Install from anywhere: `pip install fda-questioner-cli`
- ✅ Version management
- ✅ Most professional

**Cons:**
- ❌ Requires PyPI account
- ❌ Package name must be unique

---

## System Requirements

### Minimum
- macOS 10.15+ (Catalina or newer)
- Python 3.9 or higher
- 4GB RAM
- 2GB free disk space

### Recommended
- macOS 12+ (Monterey or newer)
- Python 3.11 or higher
- 8GB RAM
- 5GB free disk space (for models)

---

## Troubleshooting Installation

### "Command not found: fda-questioner"

```bash
# Check if installed
pip show fda-questioner-cli

# If installed but command not found, add to PATH:
export PATH="$HOME/.local/bin:$PATH"

# Make permanent (add to ~/.zshrc):
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

### "No module named 'src'"

```bash
# Reinstall the package
pip uninstall fda-questioner-cli
pip install fda_questioner_cli-1.0.0-py3-none-any.whl
```

### Dependency Conflicts

```bash
# Install in a virtual environment
python3 -m venv fda-env
source fda-env/bin/activate
pip install fda_questioner_cli-1.0.0-py3-none-any.whl
```

---

## Quick Start After Installation

```bash
# 1. Download sample FDA PDF
curl -O https://www.fda.gov/media/153781/download -o fda-guidance.pdf

# 2. Train on it
fda-questioner train --pdf-dir .

# 3. Ask questions
fda-questioner ask --use-llm -q "What is software assurance?"

# 4. Interactive mode
fda-questioner ask --use-llm
```

---

## Support

For issues, questions, or contributions:
- GitHub Issues: https://github.com/ishashankkumar/fda-questioner-cli/issues
- Documentation: See README.md and QUICK_REFERENCE.md

---

**Successfully Installed? Run: `fda-questioner --help` to get started!** 🚀
