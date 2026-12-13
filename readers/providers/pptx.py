def extract(path):
    from pptx import Presentation
    parts=[]
    for i,slide in enumerate(Presentation(path).slides,1):
        parts.append(f'[Slide {i}]')
        for shape in slide.shapes:
            if shape.has_text_frame: parts.append(shape.text)
            if shape.has_table:
                parts.extend(' | '.join(c.text for c in row.cells) for row in shape.table.rows)
    return '\n'.join(parts)
