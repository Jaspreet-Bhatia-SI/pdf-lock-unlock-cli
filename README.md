# PDF Lock & Unlock (CLI)

Command-line utility to password-protect (encrypt) and unlock (decrypt) PDF files using `pypdf`, supporting both CLI subcommands and interactive batch mode.

## Installation
```bash
pip install -r requirements.txt
```

## Usage
```bash
# Lock a PDF
python3 main.py lock document.pdf -p mysecret -o document_locked.pdf

# Unlock a PDF
python3 main.py unlock document_locked.pdf -p mysecret -o document_unlocked.pdf

# Interactive mode
python3 main.py
```
