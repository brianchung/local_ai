"""Local file extraction; optional dependencies are imported on demand."""
from pathlib import Path
from importlib import import_module

TYPES={'.txt':'text','.md':'text','.csv':'text','.pdf':'pdf','.docx':'docx','.xlsx':'xlsx','.pptx':'pptx','.png':'image','.jpg':'image','.jpeg':'image','.webp':'image'}
def read(path):
    path=Path(path)
    if not path.is_file(): raise ValueError('Input must be a regular file')
    if path.stat().st_size>25*1024*1024: raise ValueError('File exceeds 25 MiB limit')
    name=TYPES.get(path.suffix.lower())
    if not name: raise ValueError('Unsupported file type')
    try: result=import_module('readers.providers.'+name).extract(path)
    except ImportError as exc: raise RuntimeError('Install document dependencies: bash install-documents.sh') from exc
    if not result.strip(): raise ValueError('No text extracted; scanned PDFs require OCR preprocessing')
    if len(result)>200000: raise ValueError('Extracted text exceeds 200000 characters')
    return result
