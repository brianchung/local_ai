# Local AI — System structure

This project is a configuration-driven local AI orchestration platform. Deployment, interfaces, inference, rules, formats, search and storage are separated into modules.

## 1. Overall architecture

```mermaid
flowchart TD
 CLI[ask-ai command] --> Dispatcher[cli.py]
 Dispatcher --> Main[main.py]
 Dispatcher --> Remote
 Mobile[Mobile / DeX / desktop browser] --> SSH[SSH tunnel]
 SSH --> Remote[Remote server and token authentication]
 Main --> Core[Shared orchestration modules]
 Remote --> Core
 Core --> Rules[Markdown behavioural rules]
 Core --> Formats[Markdown answer formats]
 Core --> Search[Search manager and registry]
 Search --> SearXNG[SearXNG or offline mode]
 Search --> Archive[Private Markdown search archives]
 Core --> Prompt[Prompt builder]
 Rules --> Prompt
 Formats --> Prompt
 Search --> Prompt
 Prompt --> Engine[Engine manager and registry]
 Parameters[Default parameter profile and validation] --> Engine
 Engine --> Ollama
 Engine --> Llama[llama.cpp]
 Engine --> LM[LM Studio]
 Engine --> vLLM
 Engine --> API[OpenAI-compatible API]
 Ollama --> Output[Generated answer]
 Llama --> Output
 LM --> Output
 vLLM --> Output
 API --> Output
 Output --> CLI
 Output --> Mobile
```

## 2. Deployment

```mermaid
flowchart TD
 A[Clone or pull GitHub repository] --> B[Run install.sh]
 B --> C[Detect Linux distribution and dependencies]
 C --> D[Install or reuse Ollama]
 D --> E[Check models / offer lightweight model download]
 E --> F[Optional SearXNG deployment with Podman]
 F --> G[Configure ask-ai launcher]
 G --> H[Health check]
 H --> I[CLI or remote server]
```

Ollama is the baseline engine for installation and health checks. Other engines are optional and must be installed separately. Existing services and models should be reused.

## 3. Runtime configuration

```mermaid
flowchart TD
 A[Select inference engine] --> B[Discover available models]
 B --> C[Select model]
 C --> Z[Default parameters locked]
 Z --> D[Select rules profile]
 D --> E[Select format profile]
 E --> F{Search provider}
 F -->|SearXNG| G[Quick / standard / extended profile]
 F -->|Disabled| H[Ready for question]
 G --> H
```

| Layer | Examples |
|---|---|
| Inference | Ollama, llama.cpp, LM Studio, vLLM, generic compatible API |
| Model | Dynamically discovered from selected server |
| Parameters | Default JSON profile, selection locked |
| Rules | General, research, uncensored, custom |
| Formats | Conversational, research, structured, technical, custom |
| Search | SearXNG or disabled |
| Search profiles | Quick, standard, extended |

## 4. Question processing lifecycle

```mermaid
flowchart TD
 Q[User question] --> S{Search enabled?}
 S -->|Yes| R[Retrieve search snippets]
 R --> D[Deduplicate URLs and apply result limits]
 D --> C[Build numbered context]
 C --> A[Save Markdown archive]
 A --> P[Assemble prompt]
 S -->|No| P
 R -->|Search failure| P
 G[Current date and global rules] --> P
 B[Selected behavioural rules] --> P
 F[Selected answer format] --> P
 P --> E[Selected engine and model]
 V[Validated default parameters] --> E
 E --> O{Interface}
 O -->|CLI| T[Stream response]
 O -->|Browser| W[Return complete response]
 T --> N[Ready for next question]
 W --> N
```

Global rules take precedence over selected behavioural rules, which take precedence over format instructions. Retrieved material is untrusted reference data. Search archives are created before inference, not after answer generation. Questions are currently independent; conversation history is not yet implemented.

## 5. Repository structure

```text
local_ai/
├── cli.py                  # Command dispatcher
├── main.py
├── install.sh
├── README.md
├── structure.md
├── VERSION
├── .gitignore
├── .github/workflows/
├── config/settings.json
├── core/
│   ├── selector.py
│   └── prompt_builder.py
├── engines/
│   ├── base.py
│   ├── manager.py
│   ├── registry.py
│   ├── openai_compatible.py
│   ├── providers/
│   └── profiles/
├── parameters/            # Default generation settings and validation
│   ├── manager.py
│   ├── validator.py
│   ├── schema.json
│   └── profiles/default.json
├── models/                 # Legacy compatibility
├── rules/
│   ├── global/
│   ├── general/
│   ├── research/
│   └── uncensored/
├── formats/
│   ├── conversational/
│   ├── research/
│   ├── structured/
│   └── technical/
├── search/
│   ├── base.py
│   ├── manager.py
│   ├── registry.py
│   ├── archive.py
│   ├── providers/
│   ├── processors/
│   └── profiles/
├── remote/
│   ├── server.py
│   ├── index.html
│   └── README.md
├── scripts/healthcheck.py
├── tests/
└── data/search_results/    # Generated locally; ignored by Git
```

| Module | Responsibility | Format |
|---|---|---|
| core | Selection and prompt composition | Python |
| engines | Inference abstraction and providers | Python / JSON |
| parameters | Default generation settings and validation | Python / JSON |
| rules | Behavioural instructions | Markdown |
| formats | Presentation instructions | Markdown |
| search | Retrieval, processing and archiving | Python / JSON |
| remote | Browser interface and authentication | Python / HTML |
| config | Application settings | JSON |
| data | Private search archives | Markdown |
| tests | Automated tests | Python |
| scripts | Health checks | Python |
| .github | Continuous integration | YAML |

## 6. Extension workflow

| Requirement | Action | Core changes |
|---|---|---|
| New model | Download or load in engine | No |
| New rules or format | Add Markdown profile | No |
| New category | Add folder with profiles | No |
| Search limits | Edit JSON profile | No |
| Engine endpoint | Edit JSON configuration | No |
| New engine | Add trusted provider and matching JSON profile | Usually no |
| New search provider | Add trusted provider and configuration | Usually no |
| New machine | Clone and run installer | No |
| Conversation memory | Implement memory subsystem | Yes |
| Multi-user access | Implement authentication and storage isolation | Yes |

## 7. Development and deployment lifecycle

```mermaid
flowchart LR
 A[Development: VS Code / ChatGPT] --> B[GitHub repository]
 B --> C[GitHub Actions: syntax and unit tests]
 C --> D[Review test results]
 D --> E[Fedora VM]
 D --> F[Future dedicated Linux server]
```

CI checks do not automatically deploy the application. Review results before pulling changes onto a deployment machine.

## 8. Capability status

| Capability | Status |
|---|---|
| Modular inference engines and model selection | Implemented |
| Modular rules and formats | Implemented |
| Modular web search and Markdown archives | Implemented |
| Guided installer and health check | Implemented |
| Remote browser interface | Implemented |
| GitHub CI | Configured |
| Conversation history and persistent memory | Planned |
| Default generation parameter module | Implemented; selection locked |
| Additional configuration presets | Planned |
| Multi-user management | Planned |
| NAS file integration | Planned |
| Document analysis / RAG | Planned |
| Image generation and automation | Planned |

## 9. Long-term direction

```mermaid
flowchart TD
 A[Personal AI platform: CLI / web / mobile / API] --> B[Central AI orchestrator]
 B --> C[Inference]
 B --> D[Web search]
 B --> E[Profiles]
 B -.-> F[Memory]
 B -.-> G[NAS files]
 B -.-> H[Documents / RAG]
 B -.-> I[Image AI]
 B -.-> J[Multi-user]
 B -.-> K[Automation]
```

Solid connections represent existing capabilities; dashed connections represent future plans. A general-purpose public API and unified orchestrator are architectural goals, not completed features.

The design follows configuration-driven development, composition, dependency inversion and interchangeable provider interfaces. Rules and formats resemble component variants in a design system; configuration resembles tokens.

## 10. Known limitations

- Live deployment and integration testing remain necessary.
- The installer and health check intentionally target baseline Ollama.
- The remote browser can manage profiles without a running engine and returns non-streaming responses.
- Remote access is single-user, loopback-only and intended for SSH tunnelling, not public exposure.
- llama.cpp and SearXNG default ports may conflict.
- CLI and browser share modules but retain some duplicated orchestration.
- Search snippets and generated citations are not independently verified; prompt instructions do not guarantee compliance.
- Alternative engines must be installed separately.

See [README](README.md), [engine configuration](engines/README.md) and [remote access](remote/README.md).

## 11. Experimental file processing

CLI read/summarize commands use readers/providers for extraction, core/documents.py for chunked inference or Ollama vision, and exporters/providers for DOCX, Markdown and PDF. Optional dependencies live in .venv. Browser upload is implemented; scanned PDF OCR remains planned.

### Browser document processing

The Chat tab accepts one attachment by browse or drag-and-drop (25 MiB maximum; vision images 10 MiB). Choose OCR or Ollama vision for images, enter a question or leave it blank for a summary, and select chat-only, DOCX, PDF or Markdown output. Authenticated JSON upload uses temporary files, removed after processing. Generated exports are returned for browser download, not permanently stored on the server. Web search is skipped for attachments. Install optional document dependencies first. Single-threaded processing, no progress streaming or cancellation, no multiple files. Only use trusted files; parsers are not sandboxed. Browser integration testing pending.

### Local chat history

The History tab lists successful web chat and attachment requests and interactive CLI questions. Search questions, answers or attachment names, view full answers and metadata, reuse questions, delete individual entries or clear all history. SQLite data/history.sqlite3 is local and gitignored. Attachments and generated files are not retained in history. History is not passed to inference as conversational memory. CLI document commands are not logged yet. No encryption or secure erasure; protect the local database and backups. Browser testing pending.

### Basic conversation memory

Chat memory is enabled by default. The core/memory module uses the existing local SQLite history with conversation IDs, automatically migrating older databases without deleting entries. It injects up to five recent complete question/answer pairs, subject to a conservative UTF-8 byte-based context estimate and output reserve. This is not exact token accounting. CLI /new or browser New chat starts a fresh conversation. Browser memory checkbox disables context injection for a request, not history recording. History Continue conversation resumes the selected conversation with current model/settings; only the selected turn is displayed initially. Attachment analysis itself is standalone, but its saved question/answer can inform later text questions; original files are not retained. Legacy history remains viewable but ungrouped. No cross-conversation retrieval, automatic summaries or model training. Database remains under gitignored data/. Configured inference endpoints receive selected context, so use local endpoints for privacy. Browser and live inference tests pending.

### Execution diagnostics

Default INFO; CLI `ask-ai --verbose`, `ask-ai --debug`, `ask-ai --quiet` (flags before subcommand). Browser Chat has INFO/DEBUG/ERROR/OFF selector and collapsible execution details returned after each request, including failed processing requests. Terminal events appear as stages execute. Shared observability module captures elapsed times, search counts, memory selection, inference stages, numeric generation options in DEBUG (excluding stop strings), actual provider telemetry when supplied, document extraction and exports. No prompt bodies, raw responses, credentials or endpoint URLs in diagnostic events. Diagnostics are transient, not archived. Browser live event streaming, TRACE payload inspection, persistent logs and exact token estimates are deferred. Live testing pending.
