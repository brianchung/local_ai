from importlib import import_module
from pathlib import Path
from search.base import SearchProvider
def available():
    return sorted(p.stem for p in (Path(__file__).parent/'providers').glob('*.py') if not p.name.startswith('_'))
def load(name, config):
    if name not in available(): raise ValueError('Unknown search provider')
    cls = import_module('search.providers.'+name).Provider
    if not issubclass(cls, SearchProvider): raise TypeError('Invalid provider')
    return cls(config.get(name, {}))
