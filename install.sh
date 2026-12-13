#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd "$ROOT"
if [[ ${1:-} == --check ]]; then exec python3 scripts/healthcheck.py; fi
[[ $(uname -s) == Linux && $EUID != 0 ]] || { echo 'Run as a normal Linux user'; exit 1; }
source /etc/os-release
install_packages() {
 case "$ID" in
 fedora) sudo dnf install -y "$@";;
 ubuntu|debian|linuxmint) sudo apt-get update; sudo apt-get install -y "$@";;
 *) echo 'Install prerequisites manually'; return 1;;
 esac
}
ask() { local reply; read -r -p "$1 [y/N] " reply; [[ $reply == [yY] || $reply == [yY][eE][sS] ]]; }
packages=()
command -v python3 >/dev/null || packages+=(python3)
command -v curl >/dev/null || packages+=(curl)
if (("${#packages[@]}")); then install_packages "${packages[@]}"; fi
python3 -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ required"'
python3 -m unittest discover -s tests
free -h; df -h "$ROOT"
endpoint() { python3 -c 'import json,sys; c=json.load(open("config/settings.json")); print(c["ollama"]["url"] if sys.argv[1]=="ollama" else c["search"]["searxng"]["url"])' "$1"; }
OLLAMA=$(endpoint ollama); SEARCH=$(endpoint search)
if ! curl -fsS --max-time 5 "${OLLAMA%/}/api/tags" >/dev/null; then
 if [[ $OLLAMA == http://localhost:11434 || $OLLAMA == http://127.0.0.1:11434 ]]; then
  if ! command -v ollama >/dev/null && ask 'Install Ollama using its official online installer?'; then
   tmp=$(mktemp); trap 'rm -f "$tmp"' EXIT
   curl -fsSL https://ollama.com/install.sh -o "$tmp"; bash "$tmp"
  fi
  if command -v ollama >/dev/null; then sudo systemctl start ollama || echo 'Start Ollama manually: ollama serve'; fi
 fi
fi
if ! curl -fsS --max-time 5 "${OLLAMA%/}/api/tags" | python3 -c 'import json,sys; sys.exit(not bool(json.load(sys.stdin).get("models")))'; then
 if command -v ollama >/dev/null && [[ $OLLAMA == http://localhost:11434 || $OLLAMA == http://127.0.0.1:11434 ]] && ask 'Download qwen2.5:3b?'; then OLLAMA_HOST="$OLLAMA" ollama pull qwen2.5:3b; fi
fi
if ! curl -fsSG --max-time 15 --data-urlencode q=Linux --data-urlencode format=json "${SEARCH%/}/search" >/dev/null; then
 if [[ $SEARCH == http://localhost:8080 || $SEARCH == http://127.0.0.1:8080 ]] && ask 'Deploy SearXNG with Podman?'; then
  command -v podman >/dev/null || install_packages podman
  mkdir -p deployment/searxng
  if [[ ! -f deployment/searxng/settings.yml ]]; then
   secret=$(python3 -c 'import secrets; print(secrets.token_hex(32))')
   (umask 077; printf 'use_default_settings: true\nserver:\n  secret_key: "%s"\n  limiter: false\nsearch:\n  formats:\n    - html\n    - json\n' "$secret" > deployment/searxng/settings.yml)
  fi
  if podman container exists local-ai-searxng; then podman start local-ai-searxng; else
   podman run -d --name local-ai-searxng -p 127.0.0.1:8080:8080 -v "$ROOT/deployment/searxng:/etc/searxng:Z" docker.io/searxng/searxng:latest
  fi
  for i in {1..20}; do curl -fsSG --max-time 3 --data-urlencode q=Linux --data-urlencode format=json "${SEARCH%/}/search" >/dev/null 2>&1 && break; sleep 2; done
 fi
fi
mkdir -p "$HOME/.local/bin"
launcher="$HOME/.local/bin/ask-ai"
if [[ -e $launcher ]] && ! grep -q '^# local-ai managed launcher$' "$launcher"; then echo "Existing launcher preserved: $launcher"; else
 printf '#!/usr/bin/env bash\n# local-ai managed launcher\nexec python3 %q "$@"\n' "$ROOT/main.py" > "$launcher"; chmod +x "$launcher"
fi
# Remove only the old launcher managed by this project, after installing the new one.
legacy="$HOME/.local/bin/ask2"
if [[ -f $launcher && ! -L $launcher ]] && grep -q '^# local-ai managed launcher with $launcher (ensure ~/.local/bin is on PATH)"
 "$launcher" && [[ -f $legacy && ! -L $legacy ]] && grep -q '^# local-ai managed launcher with $launcher (ensure ~/.local/bin is on PATH)"
 "$legacy"; then
 rm -- "$legacy"
fi
python3 scripts/healthcheck.py
echo "Launch with $launcher (ensure ~/.local/bin is on PATH)"
