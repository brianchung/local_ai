from pathlib import Path
from importlib import import_module
from engines.base import BaseEngine
def available():
    return sorted(p.stem for p in (Path(__file__).parent/'providers').glob('*.py') if not p.name.startswith('_'))
def load(name,config):
    if name not in available(): raise ValueError('Unknown engine')
    cls=import_module('engines.providers.'+name).Provider
    if not issubclass(cls,BaseEngine): raise TypeError('Invalid engine provider')
    return cls(config)
