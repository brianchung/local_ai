# Generation parameters

The runtime always loads profiles/default.json. CLI selection is locked and the browser selector is disabled. No client-supplied parameters are accepted. Existing engine configuration values override the default profile for backwards compatibility. Null values are omitted from API payloads so the inference server retains its own defaults. Timeout is a transport setting.

Ollama maps context_window to num_ctx and max_tokens to num_predict. The generic OpenAI-compatible adapter sends only temperature, top_p, max_tokens and stop; other settings are omitted because support varies. Model-specific constraints are not detected. Profile selection, CRUD, model-specific presets and advanced UI controls are deferred.

The default profile preserves the previous temperature (0.3), Ollama context (4096) and timeout (300 seconds). Restart the browser server or CLI after manual configuration changes.
