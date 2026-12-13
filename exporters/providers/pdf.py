def write(text,out):
    from reportlab.platypus import SimpleDocTemplate,Paragraph
    from reportlab.lib.styles import getSampleStyleSheet
    from xml.sax.saxutils import escape
    styles=getSampleStyleSheet()
    SimpleDocTemplate(out).build([Paragraph(escape(line),styles['BodyText']) for line in text.splitlines() if line.strip()])
