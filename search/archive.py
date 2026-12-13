import os
import re
from datetime import datetime
from pathlib import Path
class SearchArchive:
    def __init__(self, directory): self.directory = Path(directory)
    def save(self, query, results, provider, context):
        now = datetime.now().astimezone()
        folder = self.directory / now.strftime('%Y-%m-%d')
        folder.mkdir(parents=True, exist_ok=True, mode=0o700)
        slug = re.sub(r'[^\w-]+','_',query.lower()).strip('_-')
        slug = slug.encode()[:120].decode('utf-8', errors='ignore').rstrip('_-') or 'query'
        stem = f'{slug}_{now:%Y-%m-%d_%H-%M-%S}'
        lines = ['# Search results','',f'Timestamp: {now.isoformat()}',f'Query: {query}',f'Provider: {provider}',f'Results: {len(results)}','']
        for i,r in enumerate(results,1):
            lines.extend([f'## [{i}] {r.title}',f'URL: {r.url}',r.content,''])
        fence = chr(96)*max(3,1+max((len(m) for m in re.findall(chr(96)+'+',context)),default=0))
        lines.extend(['## Context passed to model','',fence,context,fence,''])
        counter = 0
        while True:
            suffix = f'_{counter}' if counter else ''
            path = folder / f'{stem}{suffix}.md'
            try:
                fd = os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
                break
            except FileExistsError: counter += 1
        with os.fdopen(fd,'w',encoding='utf-8') as file: file.write('\n'.join(lines))
        return path
