import json
from pathlib import Path
from core.selector import choose, profile
from core.prompt_builder import global_rules, build
from models.ollama import Ollama
from search.manager import SearchManager
ROOT = Path(__file__).resolve().parent

def main():
    config = json.loads((ROOT/'config/settings.json').read_text())
    engine = Ollama(config['ollama'])
    model = choose('Model', engine.list_models())
    rn, rules = profile(ROOT/'rules', 'Rules', ('global',))
    fn, fmt = profile(ROOT/'formats', 'Format')
    search = SearchManager.select(config['search'])
    common = global_rules(ROOT/'rules/global')
    print(f'Model: {model} | Rules: {rn} | Format: {fn}')
    while True:
        question = input('Ask (/exit to quit): ').strip()
        if question.lower() in ('/exit', '/bye'): return
        if not question: continue
        results, context = [], ''
        try: results, context = search.execute(question)
        except Exception as exc: print(f'Search failed: {exc}. Continuing offline.')
        try: engine.generate(model, build(common, rules, fmt, question, context))
        except Exception as exc: print(f'Generation failed: {exc}')

if __name__ == '__main__':
    try: main()
    except (KeyboardInterrupt, EOFError): print('Session ended.')
    except Exception as exc: raise SystemExit(f'Error: {exc}')
