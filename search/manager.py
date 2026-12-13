import json
from observability.manager import event
from pathlib import Path
from search.registry import available, load
from search.processors.deduplicate import deduplicate
from search.processors.citations import context
from core.selector import choose
from search.archive import SearchArchive
class SearchManager:
    def __init__(self, provider, profile, archive=None):
        self.provider, self.profile, self.archive = provider, profile, archive
    @classmethod
    def select(cls, config):
        name = choose('Search provider', available())
        if name == 'disabled': return cls(load(name,config), {'max_results':0,'max_chars':0})
        root = Path(__file__).parent/'profiles'
        selected = choose('Search profile', sorted(p.stem for p in root.glob('*.json')))
        cfg = config.get('archive',{})
        directory = Path(cfg.get('directory','data/search_results')).expanduser()
        if not directory.is_absolute(): directory = root.parent.parent/directory
        return cls(load(name,config),json.loads((root/(selected+'.json')).read_text()),SearchArchive(directory) if cfg.get('enabled',True) else None)
    def execute(self, question):
        limit = self.profile['max_results']
        if not limit:
            event('SEARCH','Disabled')
            return [], ''
        event('SEARCH','Started',provider=type(self.provider).__module__.split('.')[-1],limit=limit)
        results = self.provider.search(question,limit*3)
        event('SEARCH','Retrieved',count=len(results))
        if self.profile.get('deduplicate',True): results = deduplicate(results)
        results = results[:limit]
        retrieved = context(results,self.profile['max_chars'])
        event('SEARCH','Context prepared',count=len(results),characters=len(retrieved))
        if self.archive:
            try: print('Search results saved:',self.archive.save(question,results,type(self.provider).__module__.split('.')[-1],retrieved))
            except OSError as exc: event('SEARCH','Archive failed','ERROR',error_type=type(exc).__name__); print('Archive failed')
        return results,retrieved
