import json
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from search.base import SearchProvider, SearchResult
class Provider(SearchProvider):
    def __init__(self, config): self.config = config
    def search(self, query, limit):
        url = self.config['url'].rstrip('/')+'/search?'+urlencode({'q':query,'format':'json'})
        with urlopen(Request(url, headers={'User-Agent':'LocalAI/0.5'}), timeout=self.config.get('timeout',15)) as response:
            data = json.load(response)
        return [SearchResult(x.get('title',''),x['url'],x.get('content',''),'searxng') for x in data.get('results',[]) if x.get('url')][:limit]
