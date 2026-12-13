#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-documents.txt
echo 'Document dependencies installed. For OCR install tesseract using your system package manager.'
