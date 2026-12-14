"""Unified ask-ai command line interface."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def parser():
    p=argparse.ArgumentParser(prog='ask-ai',description='Local AI command line interface')
    p.add_argument('--version',action='version',version=(ROOT/'VERSION').read_text().strip())
    levels=p.add_mutually_exclusive_group()
    levels.add_argument('--verbose',dest='log_level',action='store_const',const='INFO')
    levels.add_argument('--debug',dest='log_level',action='store_const',const='DEBUG')
    levels.add_argument('--quiet',dest='log_level',action='store_const',const='OFF')
    p.set_defaults(log_level='INFO')
    sub=p.add_subparsers(dest='command')
    sub.add_parser('chat',help='Start interactive AI session')
    web=sub.add_parser('web',help='Start local browser server')
    web.add_argument('--port',type=int,default=8765)
    web.add_argument('--local',action='store_true',help='Skip token authentication on trusted local machine only')
    sub.add_parser('status',help='Run system health checks')
    models=sub.add_parser('models',help='List models from selected engine')
    models.add_argument('--engine',default='ollama')
    config=sub.add_parser('config',help='Inspect configuration paths or validate settings')
    config.add_argument('action',nargs='?',choices=['paths','validate'],default='paths')
    sub.add_parser('update',help='Fast-forward update from GitHub and run tests')
    sub.add_parser('version',help='Show installed version')
    for command in ('read','summarize'):
        doc=sub.add_parser(command,help='Analyze a local file')
        doc.add_argument('file')
        doc.add_argument('--engine',default='ollama')
        doc.add_argument('--model')
        doc.add_argument('--rules')
        doc.add_argument('--format')
        doc.add_argument('--question')
        doc.add_argument('--vision',action='store_true')
        if command=='summarize':
            doc.add_argument('--output',choices=['docx','md','pdf'],default='docx')
            doc.add_argument('--destination')
    return p

def run(*args):
    return subprocess.run(args,cwd=ROOT,check=False).returncode

def update():
    status=subprocess.run(['git','status','--porcelain'],cwd=ROOT,check=True,capture_output=True,text=True)
    if status.stdout.strip():
        print('Update refused: working tree has local changes. Commit or back them up first.',file=sys.stderr)
        return 1
    branch=subprocess.run(['git','branch','--show-current'],cwd=ROOT,check=True,capture_output=True,text=True).stdout.strip()
    if branch!='main':
        print('Update refused: switch to main first.',file=sys.stderr)
        return 1
    result=run('git','pull','--ff-only')
    if result: return result
    result=run(sys.executable,'-m','unittest','discover','-s','tests')
    if result: print('Update downloaded but tests failed. Review before using; no automatic rollback.',file=sys.stderr)
    return result

def main(argv=None):
    args=parser().parse_args(argv)
    try:
        if args.command in (None,'chat'):
            return run(sys.executable,str(ROOT/'main.py'),'--log-level',args.log_level)
        if args.command=='web':
            return run(sys.executable,'-m','remote.server','--port',str(args.port),*(['--local'] if args.local else []))
        if args.command=='status':
            return run(sys.executable,'scripts/healthcheck.py')
        if args.command=='version':
            print((ROOT/'VERSION').read_text().strip())
            return 0
        if args.command=='update': return update()
        if args.command in ('read','summarize'):
            from core.documents import analyze
            from observability.manager import request
            with request(args.log_level,terminal=True): return analyze(args)
        if args.command=='config' and args.action=='paths':
            for name in ('config/settings.json','engines/profiles','parameters/profiles/default.json','rules','formats','data/profiles','search/profiles'):
                print(ROOT/name)
            return 0
        from engines.manager import EngineManager
        settings=json.loads((ROOT/'config/settings.json').read_text())
        if args.command=='models':
            for model in EngineManager.create(args.engine,settings).list_models(): print(model)
            return 0
        if args.command=='config':
            from parameters.manager import load_default
            load_default()
            for name in EngineManager.available(): EngineManager.create(name,settings)
            if not isinstance(settings['search'],dict): raise ValueError('Invalid search configuration')
            print('Engine and parameter configuration validated; service connectivity not checked.')
            return 0
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        print(f'Error: {exc}',file=sys.stderr)
        return 1

if __name__=='__main__':
    raise SystemExit(main())
