# local_ai

AI test on local machine. A modular Python application using Ollama, Markdown rules and answer formats, and optional SearXNG web search.

## Status

Initial application source upload is pending. Installation commands require the Deployment Edition source files in this repository.

## 1. Initial upload from Fedora

Extract the Deployment Edition ZIP to `~/local-ai`. Install Git and authenticate:

```bash
sudo dnf install git gh -y
gh auth login
cd ~
git clone https://github.com/brianchung/local_ai.git
cd local_ai
```

Copy the reviewed application files from `~/local-ai` into this clone, preserving `.git` and this README. Before staging, add these exclusions to `.gitignore`:

```gitignore
data/
logs/
backups/
.env
.venv/
__pycache__/
*.pyc
*.db
*.sqlite3
config/settings.local.json
```

This repository is public. Inspect all settings, profiles and staged files for private information and credentials. The ignore list alone does not guarantee privacy.

```bash
git add .
git diff --cached --stat
git diff --cached
git commit -m "Add local AI deployment edition"
git push origin main
```

## 2. Deploy on a new Linux machine

After the source upload is complete, install Git (Fedora: `sudo dnf install git`; Debian/Ubuntu: `sudo apt install git`). Then:

```bash
git clone https://github.com/brianchung/local_ai.git
cd local_ai
bash install.sh
```

Follow installer prompts for dependencies, Ollama, model downloads and optional SearXNG deployment. Review privileged installation steps before approving them.

## 3. Launch

```bash
ask2
```

Alternatively, from the repository directory:

```bash
python3 main.py
```

Select a model, rule profile, answer format and search profile, then enter a question.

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
```

## Limitations

Fedora is the primary target. Fresh-machine deployment has not been verified. Ollama and SearXNG require working services and sufficient hardware/storage. Automated rollback and GPU-specific optimization are not implemented. GitHub distributes source code; inference uses configured service endpoints.
