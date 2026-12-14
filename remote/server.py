"""Authenticated browser interface; use an SSH tunnel for remote access."""
import argparse
import errno
import sys
from threading import Lock, RLock
import hmac
import json
import os
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from core.profile_manager import ProfileManager
from core.prompt_builder import build, global_rules
from engines.manager import EngineManager
from search.registry import available, load
from search.manager import SearchManager
from search.archive import SearchArchive
from remote.documents import document, MAX_BODY
from core.history import History
from observability.manager import request,event,Trace,DEFAULT
from core.memory.manager import MemoryManager,new_id,validate_id

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT/'config/settings.json').read_text())
PAGE = (ROOT/'remote/index.html').read_bytes()
LIBRARY = ProfileManager(ROOT)
HISTORY = History(ROOT/'data/history.sqlite3')
MEMORY = MemoryManager(HISTORY)
STATE_LOCK = RLock()
INFERENCE_LOCK = Lock()
def profiles(kind):
    return LIBRARY.entries(kind)
def search_profiles():
    return {p.stem:p for p in (ROOT/'search/profiles').glob('*.json')}
def answer(data):
    event('CONFIG','Profiles selected',engine=data.get('engine','ollama'),model=data['model'],rules=data['rules'],format=data['format'])
    question = data['question']
    if not isinstance(question,str) or not question.strip() or len(question)>8000: raise ValueError('Invalid question')
    model = data['model']
    engine = EngineManager.create(data.get('engine','ollama'),CONFIG)
    if model not in engine.list_models(): raise ValueError('Unknown model')
    with STATE_LOCK:
        rules = LIBRARY.get('rules',data['rules'])
        fmt = LIBRARY.get('formats',data['format'])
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
        except Exception as exc: event('SEARCH','Offline fallback','ERROR',error_type=type(exc).__name__); warning = 'Search unavailable; answer generated without search.'
    if name=='disabled': event('SEARCH','Disabled')
    messages = build(global_rules(ROOT/'rules/global'),rules,fmt,question,context)
    with STATE_LOCK:
        if data.get('memory',True): messages=MEMORY.messages(data.get('conversation'),messages,engine)
    return {'answer':engine.generate(model,messages),'warning':warning}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def send_data(self,status,body,kind='application/json'):
        if getattr(self,'response_started',False): return
        self.response_started=True
        try:
            self.send_response(status)
            self.send_header('Content-Type',kind)
            self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            self.close_connection=True
            print('[WEB] Client disconnected before response completed.',file=sys.stderr,flush=True)
    def reply(self,status,data):
        self.send_data(status,json.dumps(data).encode())
    def authorized(self):
        if getattr(self.server,'local_mode',False):
            return self.client_address[0]=='127.0.0.1'
        supplied=self.headers.get('Authorization','').encode()
        return hmac.compare_digest(supplied,('Bearer '+self.server.token).encode())
    def valid_host(self):
        return self.headers.get('Host','') in {f'localhost:{self.server.server_port}',f'127.0.0.1:{self.server.server_port}'}
    def valid_origin(self):
        origin=self.headers.get('Origin')
        expected='http://'+self.headers.get('Host','')
        site=self.headers.get('Sec-Fetch-Site')
        return (origin is None or origin==expected) and site not in ('cross-site','same-site')
    def do_GET(self):
        self.response_started=False
        if not self.valid_host(): return self.reply(403,{'error':'Invalid host'})
        if self.path=='/':
            page=PAGE.replace(b'data-local-mode="false"',b'data-local-mode="true"') if getattr(self.server,'local_mode',False) else PAGE
            return self.send_data(200,page,'text/html; charset=utf-8')
        if not self.valid_origin(): return self.reply(403,{'error':'Invalid origin'})
        if not self.authorized(): return self.reply(401,{'error':'Authentication required'})
        if urlsplit(self.path).path not in ('/api/options','/api/models','/api/profiles','/api/history'): return self.reply(404,{'error':'Not found'})
        try:
            from urllib.parse import parse_qs
            query=parse_qs(urlsplit(self.path).query)
            path=urlsplit(self.path).path
            with STATE_LOCK:
                if path=='/api/history':
                    if 'id' in query: return self.reply(200,HISTORY.get(int(query['id'][0])))
                    return self.reply(200,{'entries':HISTORY.list(query.get('q',[''])[0][:500],int(query.get('offset',['0'])[0]))})
                if path=='/api/profiles':
                    kind=query['kind'][0]
                    if 'name' in query: return self.reply(200,{'content':LIBRARY.get(kind,query['name'][0])})
                    return self.reply(200,{'names':sorted(LIBRARY.entries(kind))})
            if path=='/api/models': return self.reply(200,{'models':EngineManager.create(query.get('engine',['ollama'])[0],CONFIG).list_models()})
            with STATE_LOCK:
                self.reply(200,{'engines':EngineManager.available(),'models':[],'rules':list(profiles('rules')),'formats':list(profiles('formats')),'providers':available(),'search_profiles':sorted(search_profiles())})
        except Exception: self.reply(503,{'error':'Unable to load options; check selected engine'})
    def do_POST(self):
        self.response_started=False
        if not self.valid_host() or not self.valid_origin() or not self.authorized(): return self.reply(403,{'error':'Access denied'})
        if self.path not in ('/api/ask','/api/profiles','/api/documents','/api/history'): return self.reply(404,{'error':'Not found'})
        if self.headers.get_content_type()!='application/json': return self.reply(415,{'error':'JSON required'})
        trace=None
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=(MAX_BODY if self.path=='/api/documents' else 65536): raise ValueError('Request too large or empty')
            data=json.loads(self.rfile.read(length))
            with STATE_LOCK:
                if self.path=='/api/profiles':
                    action=data['action']
                    if action=='delete': LIBRARY.delete(data['kind'],data['name'])
                    elif action in ('create','update'): LIBRARY.save(data['kind'],data['name'],data['content'],create=action=='create')
                    else: raise ValueError('Invalid action')
                    return self.reply(200,{'names':sorted(LIBRARY.entries(data['kind']))})
                if self.path=='/api/history':
                    if data['action']=='delete': HISTORY.delete(int(data['id']))
                    elif data['action']=='clear': HISTORY.clear()
                    else: raise ValueError('Invalid history action')
                    return self.reply(200,{'ok':True})
            if not INFERENCE_LOCK.acquire(blocking=False):
                return self.reply(409,{'error':'Another generation is running. Try again when it finishes.'})
            try:
                conversation=validate_id(data['conversation']) if data.get('conversation') else new_id()
                data['conversation']=conversation
                if type(data.get('memory',True)) is not bool: raise ValueError('Invalid memory setting')
                with request(data.get('log_level',DEFAULT)) as trace:
                    result=document(data) if self.path=='/api/documents' else answer(data)
                    result['conversation']=conversation
                    try:
                        with STATE_LOCK:
                            HISTORY.add(data.get('question') or 'Summarize attachment',result['answer'],engine=data.get('engine','ollama'),model=data['model'],rules=data['rules'],format=data['format'],attachment=Path(data.get('filename','')).name,conversation=conversation)
                    except Exception:
                        event('HISTORY','Save failed','ERROR')
                        result['warning']=(result.get('warning','')+' History could not be saved.').strip()
                    else: event('HISTORY','Saved')
                result['diagnostics']=trace.events
                self.reply(200,result)
            finally:
                INFERENCE_LOCK.release()
        except (ValueError,KeyError,TypeError) as exc: self.reply(400,{'error':str(exc) if isinstance(exc,ValueError) else 'Invalid request or selection','diagnostics':trace.events if trace else []})
        except RuntimeError as exc: self.reply(502,{'error':'Processing failed; check dependencies and services','diagnostics':trace.events if trace else []})
        except Exception: self.reply(502,{'error':'Processing failed; check file, dependencies and local services','diagnostics':trace.events if trace else []})

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8765)
    parser.add_argument('--local',action='store_true',help='Disable token authentication; trusted local use only')
    args=parser.parse_args()
    token='' if args.local else (os.environ.get('LOCAL_AI_REMOTE_TOKEN') or secrets.token_urlsafe(32))
    if not args.local and len(token)<24: parser.error('Token must contain at least 24 characters')
    try:
        server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    except OSError as exc:
        if exc.errno==errno.EADDRINUSE:
            print(f'Port {args.port} is already in use. Stop the existing server or choose --port {args.port+1 if args.port<65535 else 8766}.',file=sys.stderr)
            return 1
        raise
    with server:
        server.token=token
        server.local_mode=args.local
        print(f'Open http://127.0.0.1:{server.server_port}',flush=True)
        if args.local: print('Local mode: no token. Do not expose or tunnel this port.',flush=True)
        else: print('Access token:',token,flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
if __name__=='__main__': raise SystemExit(main())
