"""Authenticated single-file browser processing; temporary uploads are removed."""
import base64
import binascii
import tempfile
from pathlib import Path
from types import SimpleNamespace
from core.documents import process
from readers.manager import TYPES
from exporters.manager import export

MAX_FILE=25*1024*1024
MAX_BODY=36*1024*1024
def document(data):
    name=data['filename']
    if not isinstance(name,str) or len(name)>255: raise ValueError('Invalid filename')
    suffix=Path(name).suffix.lower()
    if suffix not in TYPES: raise ValueError('Unsupported file type')
    try: raw=base64.b64decode(data['file'],validate=True)
    except (binascii.Error,TypeError): raise ValueError('Invalid file encoding')
    if not 0<len(raw)<=MAX_FILE: raise ValueError('File must be 1 byte to 25 MiB')
    question=data.get('question','')
    if not isinstance(question,str) or len(question)>8000: raise ValueError('Invalid question')
    model=data['model']
    if not isinstance(model,str) or not model: raise ValueError('Select a model')
    vision=data.get('vision',False)
    if type(vision) is not bool: raise ValueError('Invalid vision option')
    output=data.get('output','none')
    if output not in ('none','docx','pdf','md'): raise ValueError('Invalid output format')
    with tempfile.TemporaryDirectory(prefix='local-ai-') as directory:
        path=Path(directory)/('input'+suffix)
        path.write_bytes(raw)
        args=SimpleNamespace(file=str(path),engine=data['engine'],model=model,rules=data['rules'],format=data['format'],question=question,vision=vision)
        result=process(args)
        response={'answer':result,'warning':'File analysis uses no web search.'}
        if output!='none':
            dest=export(result,Path(directory)/('summary.'+output))
            response.update(filename='summary.'+output,download=base64.b64encode(dest.read_bytes()).decode('ascii'))
        return response
