"""Authenticated browser interface; use an SSH tunnel for remote access."""
import argparse
import hmac
import json
import os
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
from core.selector import discover_profiles
from core.prompt_builder import build, global_rules
from models.ollama import Ollama
from search.registry import available, load
from search.manager import SearchManager
from search.archive import SearchArchive

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT/'config/settings.json').read_text())
PAGE = (ROOT/'remote/index.html').read_bytes()
def profiles(kind):
    root = ROOT/kind
    return {f'{d.name}/{n}':p for d in sorted(root.iterdir()) if d.is_dir() and d.name != 'global' for n,p in discover_profiles(d).items()}
def search_profiles():
    return {p.stem:p for p in (ROOT/'search/profiles').glob('*.json')}
def answer(data):
    question = data['question']
    if not isinstance(question,str) or not question.strip() or len(question)>8000: raise ValueError('Invalid question')
    model = data['model']
    if model not in Ollama(CONFIG['ollama']).list_models(): raise ValueError('Unknown model')
    rules = profiles('rules')[data['rules']].read_text(encoding='utf-8')
    fmt = profiles('formats')[data['format']].read_text(encoding='utf-8')
    name = data['provider']
    cfg = CONFIG['search']
    context = ''
    warning = ''
    if name != 'disabled':
        profile = json.loads(search_profiles()[data['search_profile']].read_text())
        archive_cfg = cfg.get('archive',{})
        directory = Path(archive_cfg.get('directory','data/search_results')).expanduser()
        archive = SearchArchive(ROOT/directory) if archive_cfg.get('enabled',True) else None
        manager = SearchManager(load(name,cfg),profile,archive)
        try: _,context = manager.execute(question)
        except Exception: warning = 'Search unavailable; answer generated without search.'
    messages = build(global_rules(ROOT/'rules/global'),rules,fmt,question,context)
    c = CONFIG['ollama']
    payload = dict(model=model,messages=messages,stream=False,options=dict(temperature=c['temperature'],num_ctx=c['context_window']))
    req = Request(c['url'].rstrip('/')+'/api/chat',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    with urlopen(req,timeout=c['timeout']) as response: result=json.load(response)
    return {'answer':result['message']['content'],'warning':warning}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def send_data(self,status,body,kind='application/json'):
        self.send_response(status)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)
    def reply(self,status,data):
        self.send_data(status,json.dumps(data).encode())
    def authorized(self):
        supplied=self.headers.get('Authorization','').encode()
        return hmac.compare_digest(supplied,('Bearer '+self.server.token).encode())
    def valid_host(self):
        return self.headers.get('Host','') in {f'localhost:{self.server.server_port}',f'127.0.0.1:{self.server.server_port}'}
    def do_GET(self):
        if not self.valid_host(): return self.reply(403,{'error':'Invalid host'})
        if self.path=='/': return self.send_data(200,PAGE,'text/html; charset=utf-8')
        if not self.authorized(): return self.reply(401,{'error':'Authentication required'})
        if self.path!='/api/options': return self.reply(404,{'error':'Not found'})
        try: self.reply(200,{'models':Ollama(CONFIG['ollama']).list_models(),'rules':list(profiles('rules')),'formats':list(profiles('formats')),'providers':available(),'search_profiles':sorted(search_profiles())})
        except Exception: self.reply(503,{'error':'Unable to load options; check Ollama'})
    def do_POST(self):
        if not self.valid_host() or not self.authorized(): return self.reply(403,{'error':'Access denied'})
        if self.path!='/api/ask': return self.reply(404,{'error':'Not found'})
        if self.headers.get_content_type()!='application/json': return self.reply(415,{'error':'JSON required'})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=65536: raise ValueError()
            data=json.loads(self.rfile.read(length))
            self.reply(200,answer(data))
        except (ValueError,KeyError,TypeError): self.reply(400,{'error':'Invalid request or selection'})
        except Exception: self.reply(502,{'error':'Inference failed; check local services'})

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8765)
    args=parser.parse_args()
    token=os.environ.get('LOCAL_AI_REMOTE_TOKEN') or secrets.token_urlsafe(32)
    if len(token)<24: parser.error('Token must contain at least 24 characters')
    with HTTPServer(('127.0.0.1',args.port),Handler) as server:
        server.token=token
        print(f'Open http://127.0.0.1:{server.server_port}',flush=True)
        print('Access token:',token,flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
if __name__=='__main__': main()
