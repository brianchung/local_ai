import json
from urllib.request import Request, urlopen
from engines.base import BaseEngine
from parameters.manager import resolve, mapped, OLLAMA_MAP

class Provider(BaseEngine):
    def __init__(self, config): self.config={**config,**resolve(config)}
    def list_models(self):
        with urlopen(self.config['url'].rstrip('/')+'/api/tags',timeout=15) as r:
            return sorted(m['name'] for m in json.load(r).get('models',[]))
    def generate(self, model, messages, stream=False, on_chunk=None):
        c=self.config
        payload=dict(model=model,messages=messages,stream=stream,options=mapped(c,OLLAMA_MAP))
        req=Request(c['url'].rstrip('/')+'/api/chat',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
        with urlopen(req,timeout=c.get('timeout') or 300) as r:
            if not stream:
                data=json.load(r)
                if 'error' in data: raise RuntimeError(data['error'])
                return data['message']['content']
            parts=[]
            for line in r:
                if not line.strip(): continue
                data=json.loads(line)
                if 'error' in data: raise RuntimeError(data['error'])
                chunk=data.get('message',{}).get('content','')
                parts.append(chunk)
                if on_chunk: on_chunk(chunk)
                if data.get('done'): break
            return ''.join(parts)
