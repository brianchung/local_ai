"""Experimental single-file analysis with bounded text chunks."""
import base64
from observability.manager import event
from pathlib import Path
from datetime import datetime
from readers.manager import read
from exporters.manager import export
from core.prompt_builder import build,global_rules
from core.profile_manager import ProfileManager
from core.selector import choose
from engines.manager import EngineManager
import json

ROOT=Path(__file__).resolve().parents[1]
def chunks(text,size=4000):
    return [text[i:i+size] for i in range(0,len(text),size)]
def process(args):
    path=Path(args.file).expanduser().resolve()
    config=json.loads((ROOT/'config/settings.json').read_text())
    engine=EngineManager.create(args.engine,config)
    models=engine.list_models()
    model=args.model or choose('Model',models)
    if model not in models: raise ValueError('Unknown model')
    library=ProfileManager(ROOT)
    rules=library.get('rules',args.rules) if args.rules else 'Summarize faithfully. Distinguish uncertainty. Do not invent facts.'
    fmt=library.get('formats',args.format) if args.format else 'Use Markdown headings and concise paragraphs.'
    common=global_rules(ROOT/'rules/global')
    question=args.question or 'Summarize the source, including key findings and limitations.'
    def generate(q,context=''):
        return engine.generate(model,build(common,rules,fmt,q,context))
    event('DOCUMENT','Processing',file_type=path.suffix.lower(),vision=args.vision,model=model)
    if args.vision:
        if args.engine!='ollama': raise ValueError('Vision currently supports Ollama only')
        if path.suffix.lower() not in ('.png','.jpg','.jpeg','.webp') or path.stat().st_size>10*1024*1024: raise ValueError('Vision requires an image up to 10 MiB')
        messages=build(common,rules,fmt,question)
        messages[-1]['images']=[base64.b64encode(path.read_bytes()).decode('ascii')]
        result=engine.generate(model,messages)
    else:
        parts=chunks(read(path))
        event('DOCUMENT','Text extracted',chunks=len(parts),characters=sum(map(len,parts)))
        if len(parts)==1: result=generate(question,parts[0])
        else:
            summaries=[generate('Extract source facts relevant to this task: '+question,p) for p in parts]
            while len(summaries)>1:
                merged=[]
                for i in range(0,len(summaries),2):
                    pair=summaries[i:i+2]
                    if len(pair)==1: merged.extend(pair)
                    else: merged.append(generate('Consolidate these partial summaries faithfully. Limit to 1200 characters.', '\n\n'.join(s[:1800] for s in pair)))
                summaries=merged
            result=generate(question,summaries[0][:4000])
    if not result.strip(): raise ValueError('Model returned no text')
    return result

def analyze(args):
    path=Path(args.file).expanduser().resolve()
    result=process(args)
    if args.command=='read':
        print(result)
    else:
        output=Path(args.destination).expanduser() if args.destination else ROOT/'data'/'exports'/(path.stem+'-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.'+args.output)
        if output.resolve()==path: raise ValueError('Cannot overwrite source')
        print('Saved:',export(result,output))
    return 0
