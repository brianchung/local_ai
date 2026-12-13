import json
from pathlib import Path
from engines.registry import available,load
from core.selector import choose
from parameters.manager import resolve
ROOT=Path(__file__).parent/'profiles'
class EngineManager:
    @staticmethod
    def available():
        return [name for name in available() if (ROOT/(name+'.json')).is_file()]
    @staticmethod
    def create(name,config):
        if name not in EngineManager.available(): raise ValueError('Unknown engine profile')
        settings=json.loads((ROOT/(name+'.json')).read_text())
        if name=='ollama': settings.update(config.get('ollama',{}))
        settings.update(config.get('engines',{}).get(name,{}))
        settings.update(resolve(settings))
        return load(name,settings)
    @staticmethod
    def select(config):
        names=EngineManager.available()
        default=config.get('default_engine','ollama')
        if default in names: names.remove(default); names.insert(0,default)
        return EngineManager.create(choose('Inference engine',names),config)
