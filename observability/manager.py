"""Request-scoped, metadata-only diagnostics."""
from contextvars import ContextVar
from contextlib import contextmanager
from time import perf_counter
import sys
import json
from pathlib import Path

LEVELS={'OFF':0,'ERROR':1,'INFO':2,'DEBUG':3}
DEFAULT=json.loads((Path(__file__).parent/'profiles/default.json').read_text())['level']
CURRENT=ContextVar('diagnostics',default=None)
class Trace:
    def __init__(self,level=DEFAULT,terminal=False):
        if level not in LEVELS: raise ValueError('Invalid diagnostic level')
        self.level=level
        self.terminal=terminal
        self.start=perf_counter()
        self.events=[]
    def emit(self,stage,message,level='INFO',**fields):
        if LEVELS[level]>LEVELS[self.level]: return
        event=dict(seconds=round(perf_counter()-self.start,3),stage=stage,message=message,level=level,fields=fields)
        if len(self.events)<500: self.events.append(event)
        if self.terminal: print(f"[{event['seconds']:8.3f}s] {stage}: {message} {json.dumps(fields,ensure_ascii=True) if fields else ''}",file=sys.stderr,flush=True)
@contextmanager
def request(level=DEFAULT,terminal=False):
    trace=Trace(level,terminal)
    token=CURRENT.set(trace)
    trace.emit('REQUEST','Started')
    try:
        yield trace
    except BaseException as exc:
        trace.emit('ERROR','Request failed','ERROR',error_type=type(exc).__name__)
        raise
    finally:
        trace.emit('REQUEST','Finished')
        CURRENT.reset(token)
def event(stage,message,level='INFO',**fields):
    trace=CURRENT.get()
    if trace: trace.emit(stage,message,level,**fields)
