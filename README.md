# local_ai

AI test on local machine. A modular Python application using Ollama, Markdown rules and answer formats, and optional SearXNG web search.

## Status

Application source is available on the main branch (v0.5.0 development release). Fresh-machine deployment is not yet verified.

## 1. Requirements

Linux (Fedora preferred), Python 3.10+, Git, Ollama and an installed model. SearXNG is optional. The guided installer can install missing dependencies. No pip packages are required.

Personal search archives and generated deployment secrets are excluded by `.gitignore`. Review tracked settings and profiles before pushing changes to this public repository.

## 2. Deploy on a new Linux machine

Install Git (Fedora: `sudo dnf install git`; Debian/Ubuntu: `sudo apt install git`). Then:

```bash
git clone https://github.com/brianchung/local_ai.git
cd local_ai
bash install.sh
```

Follow installer prompts for dependencies, Ollama, model downloads and optional SearXNG deployment. Review privileged installation steps before approving them.

## 3. Launch

```bash
ask-ai
```

Alternatively, from the repository directory:

```bash
python3 main.py
```

Select an engine, model, rule profile, answer format and search profile, then enter a question.

### CLI commands

| Command | Purpose |
|---|---|
| `ask-ai` or `ask-ai chat` | Interactive AI session |
| `ask-ai web` | Start authenticated browser interface (optional `--port`) |
| `ask-ai web --local` | Start browser interface without token (trusted local use only) |
| `ask-ai status` | Health check |
| `ask-ai models --engine ollama` | List models for an engine |
| `ask-ai config` | Show configuration paths |
| `ask-ai config validate` | Validate engine and parameter configuration |
| `ask-ai update` | Pull fast-forward changes on clean main and run tests |
| `ask-ai version` | Installed version |
| `ask-ai --help` | Command help |

Existing installations must rerun `bash install.sh` once to point the launcher at cli.py. Until then, use `python3 cli.py --help` from the repository root. Update does not install dependencies, restart services or roll back failed tests. Configuration editing remains manual.

## 4. Customize without code changes

Add Markdown files to `rules/<category>/` and `formats/<category>/`. New profiles are discovered on launch. Search profiles use JSON under `search/profiles/`. Keep private profiles out of public commits.

## 5. Health checks and tests

```bash
bash install.sh --check
python3 -m unittest discover -s tests
```

## 6. Update an existing installation

Back up personal profiles, settings and search archives first. Check for local modifications and resolve them safely before pulling:

```bash
git status
git pull --ff-only
python3 -m unittest discover -s tests
bash install.sh
```

The installer now creates the `ask-ai` launcher and removes the old `ask2` launcher only if it is managed by this project. Unrelated launchers are preserved.

## Limitations

Fedora is the primary target. Fresh-machine deployment has not been verified. Ollama and SearXNG require working services and sufficient hardware/storage. Automated rollback and GPU-specific optimization are not implemented. GitHub distributes source code; inference uses configured service endpoints.

## Remote browser access

Run `ask-ai web` or `python3 -m remote.server` from the repository root. Open `http://127.0.0.1:8765` and enter the generated access token. For another device, use SSH local port forwarding. See [remote access setup](remote/README.md). This is a single-user development server, not a public web service.

## Modular inference engines

Choose Ollama, llama.cpp, LM Studio, vLLM or a generic OpenAI-compatible server. See [engine configuration](engines/README.md). Alternative servers must be installed and started separately. The installer still provisions Ollama.

## System structure

See [Structure — architecture and application flows](structure.md) for the complete system diagrams, module responsibilities, deployment lifecycle and roadmap.

## Generation parameters

The shared [parameters module](parameters/README.md) loads the default profile automatically. CLI and browser selection are locked for now. Existing engine settings retain precedence; optional unset values use server defaults.

## Experimental document processing

Run `bash install-documents.sh` to install optional libraries into .venv, then rerun `bash install.sh` to refresh the launcher. Alternatively invoke `.venv/bin/python cli.py` directly. Fedora OCR: `sudo dnf install tesseract`.

    ask-ai read report.pdf
    ask-ai summarize report.pdf --output docx
    ask-ai summarize screenshot.png --vision --model YOUR_VISION_MODEL
    ask-ai summarize notes.txt --output md --question "Extract key findings"

Supports text PDF, DOCX, XLSX, PPTX, TXT, MD, CSV and OCR images; vision uses Ollama with an installed vision-capable model. Exports DOCX, Markdown and basic PDF to data/exports by default. Use --destination for an explicit new output path. Files are not overwritten. Relative input paths are resolved from the invoking directory. No web search is used. Configured inference endpoints receive extracted text or images; use local endpoints for privacy. Large text is summarized in chunks with possible loss of detail. Scanned PDF OCR, layout analysis, multilingual PDF fonts and template selection are not implemented. Treat untrusted files cautiously; parsers are not sandboxed. Live integration testing pending.

### Browser document processing

The Chat tab accepts one attachment by browse or drag-and-drop (25 MiB maximum; vision images 10 MiB). Choose OCR or Ollama vision for images, enter a question or leave it blank for a summary, and select chat-only, DOCX, PDF or Markdown output. Authenticated JSON upload uses temporary files, removed after processing. Generated exports are returned for browser download, not permanently stored on the server. Web search is skipped for attachments. Install optional document dependencies first. One generation at a time, no progress streaming or cancellation, no multiple files. Only use trusted files; parsers are not sandboxed. Browser integration testing pending.

### Local chat history

The History tab lists successful web chat and attachment requests and interactive CLI questions. Search questions, answers or attachment names, view full answers and metadata, reuse questions, delete individual entries or clear all history. SQLite data/history.sqlite3 is local and gitignored. Attachments and generated files are not retained in history. History is not passed to inference as conversational memory. CLI document commands are not logged yet. No encryption or secure erasure; protect the local database and backups. Browser testing pending.

### Basic conversation memory

Chat memory is enabled by default. The core/memory module uses the existing local SQLite history with conversation IDs, automatically migrating older databases without deleting entries. It injects up to five recent complete question/answer pairs, subject to a conservative UTF-8 byte-based context estimate and output reserve. This is not exact token accounting. CLI /new or browser New chat starts a fresh conversation. Browser memory checkbox disables context injection for a request, not history recording. History Continue conversation resumes the selected conversation with current model/settings; only the selected turn is displayed initially. Attachment analysis itself is standalone, but its saved question/answer can inform later text questions; original files are not retained. Legacy history remains viewable but ungrouped. No cross-conversation retrieval, automatic summaries or model training. Database remains under gitignored data/. Configured inference endpoints receive selected context, so use local endpoints for privacy. Browser and live inference tests pending.

### Execution diagnostics

Default INFO; CLI `ask-ai --verbose`, `ask-ai --debug`, `ask-ai --quiet` (flags before subcommand). Browser Chat has INFO/DEBUG/ERROR/OFF selector and collapsible execution details returned after each request, including failed processing requests. Terminal events appear as stages execute. Shared observability module captures elapsed times, search counts, memory selection, inference stages, numeric generation options in DEBUG (excluding stop strings), actual provider telemetry when supplied, document extraction and exports. No prompt bodies, raw responses, credentials or endpoint URLs in diagnostic events. Diagnostics are transient, not archived. Browser live event streaming, TRACE payload inspection, persistent logs and exact token estimates are deferred. Live testing pending.

### Local browser mode

Run `ask-ai web --local` to skip the token screen. The server remains bound to 127.0.0.1 and validates Host and browser Origin. Other local processes/users can access it; never tunnel or proxy this mode. Use `ask-ai web` for authenticated remote access.

### Browser reliability

The threaded loopback server handles history and profile requests during generation. A second web generation receives HTTP 409 rather than starting another inference. Browser disconnects are handled without duplicate responses; a disconnected generation may still finish and save history. Port conflicts produce a concise error. Locks coordinate web requests within one server process, not separate CLI sessions or server instances.
