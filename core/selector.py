def choose(title, options):
    if not options: raise ValueError(f'No options: {title}')
    print(title)
    for i, option in enumerate(options, 1): print(f'{i}. {option}')
    print('0. Exit')
    while True:
        value = input('Select: ').strip()
        if value == '0': raise SystemExit(0)
        if value.isdecimal() and 1 <= int(value) <= len(options):
            return options[int(value)-1]
        print('Invalid selection.')

def discover_profiles(root):
    files = {}
    for extension in ('.txt', '.md'):
        for path in sorted(root.glob('*' + extension)):
            if path.is_file(): files[path.stem] = path
    return files

def profile(root, title, exclude=()):
    categories = sorted(p.name for p in root.iterdir() if p.is_dir() and p.name not in exclude and discover_profiles(p))
    category = choose(title + ' category', categories)
    files = discover_profiles(root/category)
    name = choose(title + ' variation', sorted(files))
    return f'{category}/{name}', files[name].read_text(encoding='utf-8')
