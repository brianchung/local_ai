def extract(path):
    import pymupdf
    with pymupdf.open(path) as doc:
        return '\n\n'.join(f'[Page {i+1}]\n'+p.get_text() for i,p in enumerate(doc) if p.get_text().strip())
