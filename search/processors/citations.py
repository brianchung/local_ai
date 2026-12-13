def context(results, max_chars):
    blocks = []
    for i, r in enumerate(results, 1):
        header = f'[{i}] {r.title}\nURL: {r.url}\n'
        remaining = max_chars - sum(len(b)+2 for b in blocks)
        if remaining < len(header): break
        blocks.append(header + r.content[:remaining-len(header)])
    return '\n\n'.join(blocks)
