def extract(path):
    from docx import Document
    doc=Document(path)
    parts=[p.text for p in doc.paragraphs]
    for table in doc.tables:
        parts.extend(' | '.join(c.text for c in row.cells) for row in table.rows)
    return '\n'.join(parts)
