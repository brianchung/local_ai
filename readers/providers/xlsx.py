def extract(path):
    from openpyxl import load_workbook
    book=load_workbook(path,read_only=True,data_only=True)
    try:
        parts=[]
        for sheet in book:
            parts.append('[Sheet: '+sheet.title+']')
            for row in sheet.iter_rows(values_only=True):
                parts.append(' | '.join('' if v is None else str(v) for v in row))
                if len(parts)>10000: raise ValueError('Spreadsheet exceeds row limit')
        return '\n'.join(parts)
    finally: book.close()
