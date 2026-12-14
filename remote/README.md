# Remote browser access

Run `ask-ai web` or, from the repository root:

    python3 -m remote.server

Copy the printed access token into the browser at http://127.0.0.1:8765.

For access from another computer, enable SSH on the Fedora host (review firewall and SSH authentication settings first):

    sudo dnf install openssh-server
    sudo systemctl enable --now sshd

On the client, create a tunnel (replace USER and HOST with your Fedora login and reachable IP):

    ssh -N -L 8765:127.0.0.1:8765 USER@HOST

Keep the tunnel running and open http://127.0.0.1:8765 on the client. Android requires an SSH client supporting local port forwarding. For access outside the home network, use a private VPN or mesh VPN to reach SSH; do not forward the web server or Ollama ports on your router.

The server is loopback-only and requires a random session token. It uses plain HTTP inside the encrypted SSH tunnel. No browser token persistence or streaming. Concurrent browser requests are supported; generation is limited to one request at a time. All users share the server's search archive. Do not use as a public or multi-tenant service. The token is printed to the terminal; keep it private. Stop with Ctrl+C. Live deployment has not been verified.

## Control panel

Chat, Rules and Formats tabs support engine/model selection and persistent profile creation, editing, duplication and deletion. Local overrides live in data/profiles; deletion markers hide bundled profiles without modifying tracked files. Backups live in backups/profiles. Both CLI and browser read merged profiles. Global rules are protected. Category creation is implicit in category/name. No external frontend assets are required. Initial login does not require a running engine. Rename, import/export and Markdown preview are not yet implemented.

### Browser document processing

The Chat tab accepts one attachment by browse or drag-and-drop (25 MiB maximum; vision images 10 MiB). Choose OCR or Ollama vision for images, enter a question or leave it blank for a summary, and select chat-only, DOCX, PDF or Markdown output. Authenticated JSON upload uses temporary files, removed after processing. Generated exports are returned for browser download, not permanently stored on the server. Web search is skipped for attachments. Install optional document dependencies first. One generation at a time, no progress streaming or cancellation, no multiple files. Only use trusted files; parsers are not sandboxed. Browser integration testing pending.

### Local chat history

The History tab lists successful web chat and attachment requests and interactive CLI questions. Search questions, answers or attachment names, view full answers and metadata, reuse questions, delete individual entries or clear all history. SQLite data/history.sqlite3 is local and gitignored. Attachments and generated files are not retained in history. History is not passed to inference as conversational memory. CLI document commands are not logged yet. No encryption or secure erasure; protect the local database and backups. Browser testing pending.

### Basic conversation memory

Chat memory is enabled by default. The core/memory module uses the existing local SQLite history with conversation IDs, automatically migrating older databases without deleting entries. It injects up to five recent complete question/answer pairs, subject to a conservative UTF-8 byte-based context estimate and output reserve. This is not exact token accounting. CLI /new or browser New chat starts a fresh conversation. Browser memory checkbox disables context injection for a request, not history recording. History Continue conversation resumes the selected conversation with current model/settings; only the selected turn is displayed initially. Attachment analysis itself is standalone, but its saved question/answer can inform later text questions; original files are not retained. Legacy history remains viewable but ungrouped. No cross-conversation retrieval, automatic summaries or model training. Database remains under gitignored data/. Configured inference endpoints receive selected context, so use local endpoints for privacy. Browser and live inference tests pending.

### Execution diagnostics

Default INFO; CLI `ask-ai --verbose`, `ask-ai --debug`, `ask-ai --quiet` (flags before subcommand). Browser Chat has INFO/DEBUG/ERROR/OFF selector and collapsible execution details returned after each request, including failed processing requests. Terminal events appear as stages execute. Shared observability module captures elapsed times, search counts, memory selection, inference stages, numeric generation options in DEBUG (excluding stop strings), actual provider telemetry when supplied, document extraction and exports. No prompt bodies, raw responses, credentials or endpoint URLs in diagnostic events. Diagnostics are transient, not archived. Browser live event streaming, TRACE payload inspection, persistent logs and exact token estimates are deferred. Live testing pending.

## Local-only mode

`ask-ai web --local` (or `python3 -m remote.server --local`) skips token authentication and opens the chat directly. Both modes bind only to 127.0.0.1. Host and Origin checks remain active. Other local processes/users can access unauthenticated mode. Never expose, proxy or SSH-tunnel this mode; restart without `--local` for remote access.

### Browser reliability

The threaded loopback server handles history and profile requests during generation. A second web generation receives HTTP 409 rather than starting another inference. Browser disconnects are handled without duplicate responses; a disconnected generation may still finish and save history. Port conflicts produce a concise error. Locks coordinate web requests within one server process, not separate CLI sessions or server instances.
