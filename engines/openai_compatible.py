import json
from observability.manager import event
from observability.metrics import compatible_metrics
import os
from urllib.request import Request, urlopen
from engines.base import BaseEngine
from parameters.manager import resolve, mapped, COMPATIBLE_MAP

class CompatibleEngine(BaseEngine):
    def __init__(self, config): self.config={**config,**resolve(config)}
    def request(self,path,payload=None):
        headers={'Content-Type':'application/json'}
        key=os.environ.get(self.config.get('api_key_env','LOCAL_AI_API_KEY'))
        if key: headers['Authorization']='Bearer '+key
        return urlopen(Request(self.config['url'].rstrip('/')+path,data=None if payload is None else json.dumps(payload).encode(),headers=headers),timeout=self.config.get('timeout') or 300)
    def list_models(self):
        with self.request('/models') as r:
            return sorted(m['id'] for m in json.load(r)['data'])
    def generate(self,model,messages,stream=False,on_chunk=None):
        payload=dict(model=model,messages=messages,stream=stream)
        payload.update(mapped(self.config,COMPATIBLE_MAP))
        event('INFER','Started',engine='openai-compatible',model=model,messages=len(messages),stream=stream)
        event('PARAM','Effective options','DEBUG',**{k:v for k,v in mapped(self.config,COMPATIBLE_MAP).items() if k!='stop'})
        with self.request('/chat/completions',payload) as r:
            if not stream:
                data=json.load(r)
                compatible_metrics(data)
                event('INFER','Completed')
                return data['choices'][0]['message']['content'] or ''
            parts=[]
            for line in r:
                line=line.decode().strip()
                if not line.startswith('data:'): continue
                value=line[5:].strip()
                if value=='[DONE]': break
                data=json.loads(value)
                if 'error' in data: raise RuntimeError(str(data['error']))
                compatible_metrics(data)
                choices=data.get('choices',[])
                if not choices: continue
                chunk=choices[0].get('delta',{}).get('content') or ''
                if chunk and not any(parts): event('INFER','First text chunk')
                parts.append(chunk)
                if on_chunk: on_chunk(chunk)
            event('INFER','Completed')
            return ''.join(parts)
