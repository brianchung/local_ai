# Inference engines

Select an engine before selecting a model. Ollama remains the default first choice. Install and start alternative servers separately; this project does not install them automatically.

Profiles are JSON files in engines/profiles. Each corresponds to a trusted Python provider in engines/providers. Providers implement BaseEngine. OpenAI-compatible providers share one adapter. Existing config/settings.json ollama settings override the Ollama profile; optional engines.<name> overrides take final precedence. API keys are read from environment variables, never committed.

CLI streams text; remote browser returns a complete response. Engine health depends on a reachable server and available model. Default ports are examples and may require adjustment. Existing installer and healthcheck still target Ollama.