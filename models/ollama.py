import json
from urllib.request import Request, urlopen

class Ollama:
    def __init__(self, config):
        self.config = config
        self.url = config['url'].rstrip('/')
    def list_models(self):
        with urlopen(self.url+'/api/tags', timeout=15) as response:
            return sorted(m['name'] for m in json.load(response).get('models', []))
    def generate(self, model, messages):
        payload = dict(model=model, messages=messages, stream=True, options=dict(temperature=self.config['temperature'], num_ctx=self.config['context_window']))
        req = Request(self.url+'/api/chat', data=json.dumps(payload).encode(), headers={'Content-Type':'application/json'})
        with urlopen(req, timeout=self.config['timeout']) as response:
            for line in response:
                if not line.strip(): continue
                data = json.loads(line)
                if 'error' in data: raise RuntimeError(data['error'])
                print(data.get('message', {}).get('content',''), end='', flush=True)
                if data.get('done'): break
        print()
