"""Default-only runtime; named presets are reserved for future interfaces."""
import json
from pathlib import Path
from parameters.validator import SCHEMA, validate

ROOT=Path(__file__).parent/'profiles'

def load_default():
    return validate(json.loads((ROOT/'default.json').read_text(encoding='utf-8')))

def resolve(config):
    # Existing engine settings retain precedence for backwards compatibility.
    values=load_default()
    values.update({k:v for k,v in config.items() if k in SCHEMA})
    return validate(values)

OLLAMA_MAP={'temperature':'temperature','context_window':'num_ctx','max_tokens':'num_predict',
            'top_p':'top_p','top_k':'top_k','min_p':'min_p','repeat_penalty':'repeat_penalty',
            'seed':'seed','stop':'stop'}
COMPATIBLE_MAP={k:k for k in ('temperature','top_p','max_tokens','stop')}

def mapped(config, mapping):
    return {target:config[key] for key,target in mapping.items() if config.get(key) is not None}
