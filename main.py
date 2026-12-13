import json
from pathlib import Path
from core.selector import choose
from core.history import History
from core.profile_manager import ProfileManager
from core.prompt_builder import global_rules, build
from engines.manager import EngineManager
from search.manager import SearchManager
ROOT = Path(__file__).resolve().parent

def main():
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
    while True:
        question = input('Ask (/exit to quit): ').strip()
        if question.lower() in ('/exit', '/bye'): return
        if not question: continue
        results, context = [], ''
        try: results, context = search.execute(question)
        except Exception as exc: print(f'Search failed: {exc}. Continuing offline.')
        try:
            result=engine.generate(model, build(common, rules, fmt, question, context), stream=True, on_chunk=lambda chunk: print(chunk, end='', flush=True))
            print()
            try: history.add(question,result,engine=type(engine).__module__,model=model,rules=rn,format=fn,source='cli')
            except Exception: print('History could not be saved.')
        except Exception as exc: print(f'Generation failed: {exc}')

if __name__ == '__main__':
    try: main()
    except (KeyboardInterrupt, EOFError): print('Session ended.')
    except Exception as exc: raise SystemExit(f'Error: {exc}')
