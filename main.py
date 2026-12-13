import json
import argparse
from observability.manager import request,event,DEFAULT
from pathlib import Path
from core.selector import choose
from core.history import History
from core.memory.manager import MemoryManager,new_id
from core.profile_manager import ProfileManager
from core.prompt_builder import global_rules, build
from engines.manager import EngineManager
from search.manager import SearchManager
ROOT = Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--log-level',choices=['OFF','ERROR','INFO','DEBUG'],default=DEFAULT)
    args=parser.parse_args()
    config = json.loads((ROOT/'config/settings.json').read_text())
    engine = EngineManager.select(config)
    model = choose('Model', engine.list_models())
    library = ProfileManager(ROOT)
    rn = choose('Rules', sorted(library.entries('rules')))
    rules = library.get('rules', rn)
    fn = choose('Format', sorted(library.entries('formats')))
    fmt = library.get('formats', fn)
    search = SearchManager.select(config['search'])
    common = global_rules(ROOT/'rules/global')
    print(f'Model: {model} | Rules: {rn} | Format: {fn} | Parameters: default (locked)')
    history=History(ROOT/'data/history.sqlite3')
    memory=MemoryManager(history)
    conversation=new_id()
    print('Conversation memory enabled. /new starts a fresh conversation.')
    while True:
        question = input('Ask (/exit to quit): ').strip()
        if question.lower() in ('/exit', '/bye'): return
        if question.lower()=='/new':
            conversation=new_id()
            print('New conversation started.')
            continue
        if not question: continue
        with request(args.log_level,terminal=True):
            event('CONFIG','Profiles selected',model=model,rules=rn,format=fn)
            results, context = [], ''
            try: results, context = search.execute(question)
            except Exception as exc: event('SEARCH','Search failed; offline fallback','ERROR',error_type=type(exc).__name__); print('Search failed. Continuing offline.')
            try:
                result=engine.generate(model, memory.messages(conversation,build(common, rules, fmt, question, context),engine), stream=True, on_chunk=lambda chunk: print(chunk, end='', flush=True))
                print()
                try: history.add(question,result,engine=type(engine).__module__,model=model,rules=rn,format=fn,source='cli',conversation=conversation)
                except Exception: event('HISTORY','Save failed','ERROR'); print('History could not be saved.')
                else: event('HISTORY','Saved')
            except Exception as exc: event('ERROR','Generation failed','ERROR',error_type=type(exc).__name__); print(f'Generation failed: {type(exc).__name__}')

if __name__ == '__main__':
    try: main()
    except (KeyboardInterrupt, EOFError): print('Session ended.')
    except Exception as exc: raise SystemExit(f'Error: {exc}')
