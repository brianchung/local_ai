import json
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode
cfg = json.loads((Path(__file__).resolve().parents[1]/'config/settings.json').read_text())
def check(label,url,key):
    try:
        with urlopen(url,timeout=15) as r: data=json.load(r)
        if key not in data: raise ValueError('Unexpected response')
        print(label,'OK')
        return data
    except Exception as exc:
        print(label,'unavailable:',exc)
        return {}
models=check('Ollama',cfg['ollama']['url'].rstrip('/')+'/api/tags','models')
check('SearXNG (optional)',cfg['search']['searxng']['url'].rstrip('/')+'/search?'+urlencode({'q':'Linux','format':'json'}),'results')
if not models.get('models'): raise SystemExit('No available Ollama models')
