from pathlib import Path
from importlib import import_module
import os
from observability.manager import event

def export(text,path):
    path=Path(path)
    name={'.docx':'docx','.md':'markdown','.pdf':'pdf'}.get(path.suffix.lower())
    if not name: raise ValueError('Unsupported output format')
    path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    try:
        with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'wb') as out:
            try: import_module('exporters.providers.'+name).write(text,out)
            except BaseException:
                path.unlink(missing_ok=True)
                raise
    except ImportError as exc: raise RuntimeError('Install document dependencies: bash install-documents.sh') from exc
    event('EXPORT','Generated',format=name,bytes=path.stat().st_size)
    return path
