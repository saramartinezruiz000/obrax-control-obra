with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i, line in enumerate(lines):
    if 'mainView === "Config"' in line:
        print(f'{i}: {line.strip()}')
