def write(text,out):
    from docx import Document
    doc=Document()
    for line in text.splitlines():
        if line.startswith('# '): doc.add_heading(line[2:],0)
        elif line.startswith('## '): doc.add_heading(line[3:],1)
        elif line.startswith('### '): doc.add_heading(line[4:],2)
        elif line.startswith('- '): doc.add_paragraph(line[2:],style='List Bullet')
        elif line.strip(): doc.add_paragraph(line)
    doc.save(out)
